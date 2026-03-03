import json
import unittest
from unittest.mock import MagicMock
from aether_core.config import AetherConfig
from aether_core.network.network_sentinel import NetworkSentinel
from aether_core.warroom.war_room_server import WarRoomServer


class TestWarRoomNetworkEndpoints(unittest.TestCase):
    def setUp(self):
        cfg = AetherConfig()
        self.ns = NetworkSentinel(cfg)
        core = MagicMock()
        core.subsystems = {"network": self.ns}
        self.server = WarRoomServer(cfg, core)
        self.client = self.server.app.test_client()

    def test_summary_endpoint(self):
        # Seed a summary by calling internal append
        self.ns.threats.append({"reason": "suricata_alert_summary", "count": 3})
        resp = self.client.get("/api/network/alerts/summary")
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertIsInstance(data, list)

    def test_policies_endpoint(self):
        # Seed a policy hit
        self.ns._policy_hits["x"] = 2
        resp = self.client.get("/api/network/policies")
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertIn("hits", data)

    def test_blocks_expiring_endpoint(self):
        # Seed an expiring block
        self.ns._block_expirations["198.51.100.10"] = 9999999999
        resp = self.client.get("/api/network/blocks/expiring")
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertIsInstance(data, list)


if __name__ == "__main__":
    unittest.main()
