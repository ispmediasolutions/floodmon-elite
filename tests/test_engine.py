import importlib.util
import tempfile
import unittest
from collections import defaultdict, deque
from pathlib import Path
from unittest.mock import patch

MODULE_PATH = Path(__file__).resolve().parents[1] / "core" / "floodmon.py"
spec = importlib.util.spec_from_file_location("floodmon", MODULE_PATH)
floodmon = importlib.util.module_from_spec(spec)
spec.loader.exec_module(floodmon)


class FloodmonTests(unittest.TestCase):
    def test_valid_ip_accepts_ipv4_and_rejects_invalid_or_loopback(self):
        self.assertEqual(floodmon.valid_ip("203.0.113.8"), "203.0.113.8")
        self.assertIsNone(floodmon.valid_ip("999.1.1.1"))
        self.assertIsNone(floodmon.valid_ip("127.0.0.1"))
        self.assertIsNone(floodmon.valid_ip("2001:db8::1"))

    def test_whitelist_ignores_address(self):
        hits = defaultdict(deque)
        with tempfile.TemporaryDirectory() as tmp:
            floodmon.EVENT_PATH = Path(tmp) / "events.jsonl"
            floodmon.THRESHOLD = 1
            floodmon.WINDOW = 30
            floodmon.ENFORCE = False
            floodmon.handle_line(
                "client 203.0.113.9 request",
                hits,
                {"203.0.113.9"},
            )
            self.assertFalse(floodmon.EVENT_PATH.exists())

    def test_threshold_emits_observation_without_firewall_action(self):
        hits = defaultdict(deque)
        with tempfile.TemporaryDirectory() as tmp:
            floodmon.EVENT_PATH = Path(tmp) / "events.jsonl"
            floodmon.THRESHOLD = 2
            floodmon.WINDOW = 30
            floodmon.ENFORCE = False
            with patch.object(floodmon, "add_to_ipset") as block:
                floodmon.handle_line("client 203.0.113.10 request", hits, set())
                floodmon.handle_line("client 203.0.113.10 request", hits, set())
                block.assert_not_called()
            event = floodmon.EVENT_PATH.read_text(encoding="utf-8")
            self.assertIn('"mode": "observe"', event)
            self.assertIn('"classification": "threshold_observed"', event)


if __name__ == "__main__":
    unittest.main()
