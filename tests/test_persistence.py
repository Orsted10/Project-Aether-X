import os
import unittest
from aether_core.config import AetherConfig
from aether_core.network.network_sentinel import NetworkSentinel


class TestPersistence(unittest.TestCase):
    def test_block_persists_and_loads(self):
        cfg = AetherConfig()
        cfg.phase2.persist_local_blocks = True
        # Ensure fresh DB path is created inside repo's data/
        ns1 = NetworkSentinel(cfg)
        ip = "198.18.8.8"
        ns1.block_ip(ip)
        self.assertIn(ip, ns1.get_blocked_ips())
        # New instance should load persisted record
        ns2 = NetworkSentinel(cfg)
        ips = ns2.get_blocked_ips()
        self.assertIn(ip, ips)
        # Cleanup: unblock and verify persistence clears
        ns2.unblock_ip(ip)
        ns3 = NetworkSentinel(cfg)
        self.assertNotIn(ip, ns3.get_blocked_ips())


if __name__ == "__main__":
    unittest.main()
