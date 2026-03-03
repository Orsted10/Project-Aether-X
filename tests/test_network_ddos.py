import time
import unittest

from aether_core.config import AetherConfig
from aether_core.network.network_sentinel import NetworkSentinel
from aether_core.network.firewall import FirewallManager


class TestFirewallManager(unittest.TestCase):
    def test_block_unblock(self):
        fw = FirewallManager()
        ip = "203.0.113.5"
        ok = fw.block_ip(ip)
        self.assertTrue(ok)
        self.assertTrue(fw.is_blocked(ip))
        ok2 = fw.unblock_ip(ip)
        self.assertTrue(ok2)
        self.assertFalse(fw.is_blocked(ip))


class TestDDoSRateLimiter(unittest.TestCase):
    def test_rate_limit_blocks_ip(self):
        cfg = AetherConfig()
        ns = NetworkSentinel(cfg)
        ns.rate_limit = 10
        ns.rate_window = 1
        ip = "198.51.100.10"
        for _ in range(12):
            ns._track_ip_activity(ip)
        self.assertTrue(ns._is_ip_rate_limited(ip))
        ns.block_ip(ip)
        self.assertIn(ip, ns.get_blocked_ips())


if __name__ == "__main__":
    unittest.main()
