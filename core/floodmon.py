#!/usr/bin/env python3
"""FLOODMON ELITE log monitor. Observe-only unless explicitly enabled.

This module deliberately does not install firewall rules. It only adds an IP
to an already-created ipset when enforcement is enabled and the threshold is
reached. Validate the parser and whitelist in a lab before production use.
"""
from __future__ import annotations

import ipaddress
import json
import os
import re
import signal
import subprocess
import sys
import time
from collections import defaultdict, deque
from pathlib import Path

LOG_PATH = Path(os.getenv("FLOODMON_LOG", "/var/log/nginx/error.log"))
WHITELIST_PATH = Path(os.getenv("FLOODMON_WHITELIST_FILE", "/etc/floodmon/whitelist.txt"))
EVENT_PATH = Path(os.getenv("FLOODMON_DETECTED_LOG", "/var/log/floodmon/events.jsonl"))
IPSET_NAME = os.getenv("FLOODMON_IPSET", "floodset4")
THRESHOLD = int(os.getenv("FLOODMON_THRESHOLD", "15"))
WINDOW = int(os.getenv("FLOODMON_WINDOW_SECONDS", "30"))
ENFORCE = os.getenv("FLOODMON_ENFORCE_BLOCKS", "false").lower() == "true"
POLL_SECONDS = float(os.getenv("FLOODMON_POLL_SECONDS", "0.25"))

# Only accept IPv4 tokens. The parser is intentionally generic and must be
# validated against the actual application log format before enforcement.
IP_RE = re.compile(r"(?<![\w.])(?:\d{1,3}\.){3}\d{1,3}(?![\w.])")
STOP = False


def valid_ip(value: str) -> str | None:
    try:
        address = ipaddress.ip_address(value)
        return str(address) if address.version == 4 and not address.is_loopback else None
    except ValueError:
        return None


def load_whitelist() -> set[str]:
    result: set[str] = set()
    try:
        for raw in WHITELIST_PATH.read_text(encoding="utf-8").splitlines():
            item = raw.split("#", 1)[0].strip()
            if not item:
                continue
            try:
                result.add(str(ipaddress.IPv4Address(item)))
            except ipaddress.AddressValueError:
                print(f"WARNING: ignored invalid whitelist entry: {item}", file=sys.stderr)
    except FileNotFoundError:
        pass
    return result


def emit(event: dict) -> None:
    EVENT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with EVENT_PATH.open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(event, sort_keys=True) + "\n")


def add_to_ipset(ip: str) -> tuple[bool, str]:
    try:
        result = subprocess.run(
            ["ipset", "add", IPSET_NAME, ip, "-exist"],
            check=False, capture_output=True, text=True, timeout=5,
        )
        return result.returncode == 0, (result.stderr or result.stdout).strip()
    except (FileNotFoundError, subprocess.TimeoutExpired) as exc:
        return False, str(exc)


def handle_line(line: str, hits: dict[str, deque[float]], whitelist: set[str]) -> None:
    # A line may contain several addresses. Record each distinct IPv4 once.
    candidates = {ip for token in IP_RE.findall(line) if (ip := valid_ip(token))}
    now = time.monotonic()
    for ip in candidates:
        if ip in whitelist:
            continue
        bucket = hits[ip]
        bucket.append(now)
        while bucket and now - bucket[0] > WINDOW:
            bucket.popleft()
        if len(bucket) < THRESHOLD:
            continue

        event = {
            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "ip": ip,
            "hits": len(bucket),
            "window_seconds": WINDOW,
            "classification": "threshold_observed",
            "mode": "enforce" if ENFORCE else "observe",
        }
        if ENFORCE:
            ok, detail = add_to_ipset(ip)
            event["block_result"] = "added" if ok else "failed"
            if detail:
                event["detail"] = detail[:300]
        emit(event)
        print(json.dumps(event), flush=True)
        bucket.clear()


def follow(path: Path):
    """Follow a log across rename/create rotation without external tail."""
    handle = None
    inode = None
    while not STOP:
        try:
            stat = path.stat()
            if handle is None or inode != (stat.st_dev, stat.st_ino):
                if handle:
                    handle.close()
                handle = path.open("r", encoding="utf-8", errors="replace")
                handle.seek(0, os.SEEK_END)
                inode = (stat.st_dev, stat.st_ino)
            line = handle.readline()
            if line:
                yield line
            else:
                time.sleep(POLL_SECONDS)
        except FileNotFoundError:
            time.sleep(1)
        except OSError as exc:
            print(f"WARNING: log read error: {exc}", file=sys.stderr)
            time.sleep(1)
    if handle:
        handle.close()


def stop_handler(_signum, _frame):
    global STOP
    STOP = True


def main() -> int:
    if THRESHOLD < 1 or WINDOW < 1:
        print("ERROR: threshold and window must be positive integers", file=sys.stderr)
        return 2
    signal.signal(signal.SIGTERM, stop_handler)
    signal.signal(signal.SIGINT, stop_handler)
    print(
        f"FLOODMON ELITE starting: log={LOG_PATH} threshold={THRESHOLD}/"
        f"{WINDOW}s mode={'ENFORCE' if ENFORCE else 'OBSERVE'}",
        flush=True,
    )
    hits: dict[str, deque[float]] = defaultdict(deque)
    whitelist = load_whitelist()
    for line in follow(LOG_PATH):
        handle_line(line, hits, whitelist)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
