import json
import os
import tempfile
import unittest
from unittest.mock import Mock, MagicMock

from aether_core.config import AetherConfig
from aether_core.network.network_sentinel import NetworkSentinel


class TestEveIngestion(unittest.TestCase):
    def setUp(self):
        self.cfg = AetherConfig()

    def test_process_eve_line_parses_and_blocks(self):
        ns = NetworkSentinel(self.cfg)
        line = json.dumps({
            "event_type": "alert",
            "src_ip": "198.51.100.99",
            "dest_ip": "203.0.113.77",
            "alert": {"severity": 3, "signature": "Test Malicious Signature"}
        })
        ns._process_eve_line(line)
        self.assertIn("198.51.100.99", ns.get_blocked_ips())
        threats = ns.get_threats()
        self.assertTrue(any(t.get("reason") == "suricata_alert" for t in threats))

    def test_process_eve_line_blocks_dest_ip_on_alert(self):
        ns = NetworkSentinel(self.cfg)
        line = json.dumps({
            "event_type": "alert",
            "src_ip": "192.0.2.1",
            "dest_ip": "198.51.100.50",
            "alert": {"severity": 2, "signature": "ET SCAN Potential SSH Scan"}
        })
        ns._process_eve_line(line)
        blocked = ns.get_blocked_ips()
        self.assertIn("192.0.2.1", blocked)
        self.assertNotIn("198.51.100.50", blocked)

    def test_process_eve_line_ignores_non_alert_events(self):
        ns = NetworkSentinel(self.cfg)
        line = json.dumps({
            "event_type": "flow",
            "src_ip": "10.0.0.1",
            "dest_ip": "10.0.0.2",
            "flow": {"state": "established"}
        })
        ns._process_eve_line(line)
        self.assertEqual(len(ns.get_blocked_ips()), 0)

    def test_process_eve_line_handles_invalid_json(self):
        ns = NetworkSentinel(self.cfg)
        ns._process_eve_line("not valid json {{{")
        self.assertEqual(len(ns.get_blocked_ips()), 0)

    def test_process_eve_line_handles_missing_fields(self):
        ns = NetworkSentinel(self.cfg)
        line = json.dumps({"event_type": "alert"})
        ns._process_eve_line(line)
        self.assertEqual(len(ns.get_blocked_ips()), 0)

    def test_process_eve_line_high_severity_blocks(self):
        ns = NetworkSentinel(self.cfg)
        line = json.dumps({
            "event_type": "alert",
            "src_ip": "203.0.113.1",
            "alert": {"severity": 3, "signature": "High severity"}
        })
        ns._process_eve_line(line)
        self.assertIn("203.0.113.1", ns.get_blocked_ips())

    def test_process_eve_file_ingests_from_file(self):
        with tempfile.NamedTemporaryFile(mode='w', suffix='.jsonl', delete=False) as f:
            f.write(json.dumps({"event_type": "alert", "src_ip": "192.0.2.10", "alert": {"severity": 3}}) + "\n")
            f.write(json.dumps({"event_type": "alert", "src_ip": "192.0.2.20", "alert": {"severity": 3}}) + "\n")
            temp_path = f.name

        try:
            ns = NetworkSentinel(self.cfg)
            ns.process_eve_file(temp_path)
            blocked = ns.get_blocked_ips()
            self.assertIn("192.0.2.10", blocked)
            self.assertIn("192.0.2.20", blocked)
        finally:
            os.unlink(temp_path)


class TestAuthGate(unittest.TestCase):
    def test_authorize_returns_true_without_token(self):
        from aether_core.warroom.war_room_server import WarRoomServer
        cfg = AetherConfig()
        os.environ["AETHER_API_TOKEN"] = ""
        wrs = WarRoomServer(cfg, MagicMock())
        mock_request = Mock()
        mock_request.headers = {}
        result = wrs._authorize(mock_request)
        self.assertTrue(result)

    def test_authorize_returns_true_with_valid_token(self):
        from aether_core.warroom.war_room_server import WarRoomServer
        cfg = AetherConfig()
        os.environ["AETHER_API_TOKEN"] = "secret_token_123"
        wrs = WarRoomServer(cfg, MagicMock())
        mock_request = Mock()
        mock_request.headers = {"X-API-Token": "secret_token_123"}
        result = wrs._authorize(mock_request)
        self.assertTrue(result)

    def test_authorize_returns_false_with_invalid_token(self):
        from aether_core.warroom.war_room_server import WarRoomServer
        cfg = AetherConfig()
        os.environ["AETHER_API_TOKEN"] = "secret_token_123"
        wrs = WarRoomServer(cfg, MagicMock())
        mock_request = Mock()
        mock_request.headers = {"X-API-Token": "wrong_token"}
        result = wrs._authorize(mock_request)
        self.assertFalse(result)

    def test_authorize_returns_false_with_missing_header(self):
        from aether_core.warroom.war_room_server import WarRoomServer
        cfg = AetherConfig()
        os.environ["AETHER_API_TOKEN"] = "secret_token_123"
        wrs = WarRoomServer(cfg, MagicMock())
        mock_request = Mock()
        mock_request.headers = {}
        result = wrs._authorize(mock_request)
        self.assertFalse(result)

    def test_rest_api_authentication(self):
        import asyncio
        from aether_core.api.rest_api import AetherAPI
        cfg = AetherConfig()
        api = AetherAPI(cfg, MagicMock())
        response = asyncio.run(api._authenticate({}))
        self.assertTrue(response.success)
        self.assertIn("token", response.data)


if __name__ == "__main__":
    unittest.main()
