# Detection engine

The historical prototype is a Bash process that tails an Xtream/Nginx error log, counts occurrences per IP in a rolling window, and adds an address to `floodset4` after a threshold is reached.

The original complete source is not currently available for exact recovery. Reimplement and test the parser against the target server's real log format before releasing an engine file. Avoid treating every log line containing an IPv4 address as an attack.


## Current implementation: `floodmon.py`

The first Python engine is an observe-first implementation:

- Follows a log file and detects inode changes during rotation.
- Extracts IPv4 candidates from each line and counts occurrences per address in a rolling time window.
- Skips addresses listed in the configured whitelist.
- Writes JSON Lines events to the configured event log.
- Keeps firewall enforcement disabled unless `FLOODMON_ENFORCE_BLOCKS=true` is explicitly set.
- Uses an existing ipset only; it does not create iptables rules or alter SSH/streaming firewall policy.

### Important parser limitation

The current parser extracts all IPv4-looking tokens from a log line. It does not yet understand Xtream-specific source-address fields or distinguish client IPs from upstream/proxy/server addresses. Therefore, treat this version as a development baseline only. Do not enable enforcement until the parser is adapted to a sanitized sample of the actual log format and tested against legitimate restream traffic.

### Unit tests

From the repository root:

```bash
python3 -m unittest discover -s tests -v
```

These tests cover basic IPv4 validation, whitelist exclusion, and the observe-only threshold path. They do not validate real log formats, log rotation under load, ipset behavior, or production firewall safety.
