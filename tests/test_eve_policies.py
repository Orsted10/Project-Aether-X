import json
import os
import time
import unittest
from aether_core.config import AetherConfig
from aether_core.network.network_sentinel import NetworkSentinel


class TestEvePolicies(unittest.TestCase):
    def test_signature_policy_raise_severity_blocks(self):
        cfg = AetherConfig()
        cfg.phase2.alert_severity_threshold = 2
        cfg.phase2.signature_policies = [
            {"pattern": "Special Sig", "action": "raise_severity", "min_severity": 3}
        ]
        ns = NetworkSentinel(cfg)
        line = json.dumps({
            "event_type": "alert",
            "src_ip": "198.18.0.1",
            "alert": {"severity": 1, "signature": "Special Sig"}
        })
        ns._process_eve_line(line)
        self.assertIn("198.18.0.1", ns.get_blocked_ips())

    def test_signature_policy_block_dest(self):
        cfg = AetherConfig()
        cfg.phase2.block_dest_on_alert = False
        cfg.phase2.signature_policies = [
            {"pattern": "BlockDest", "action": "block_dest", "min_severity": 2}
        ]
        ns = NetworkSentinel(cfg)
        line = json.dumps({
            "event_type": "alert",
            "src_ip": "198.18.0.2",
            "dest_ip": "198.51.100.200",
            "alert": {"severity": 3, "signature": "BlockDest v1"}
        })
        ns._process_eve_line(line)
        blocked = ns.get_blocked_ips()
        self.assertIn("198.18.0.2", blocked)
        self.assertIn("198.51.100.200", blocked)

    def test_block_ttl_expires(self):
        cfg = AetherConfig()
        cfg.phase2.block_ttl_seconds = 1
        ns = NetworkSentinel(cfg)
        line = json.dumps({
            "event_type": "alert",
            "src_ip": "198.18.0.3",
            "alert": {"severity": 3, "signature": "TTL Test"}
        })
        ns._process_eve_line(line)
        self.assertIn("198.18.0.3", ns.get_blocked_ips())
        time.sleep(1.2)
        ips = ns.get_blocked_ips()
        self.assertNotIn("198.18.0.3", ips)

    def test_alert_dedupe_suppresses_duplicates_and_summarizes(self):
        cfg = AetherConfig()
        cfg.phase2.alert_dedupe_window_seconds = 60
        ns = NetworkSentinel(cfg)
        line = json.dumps({
            "event_type": "alert",
            "src_ip": "198.18.0.4",
            "dest_ip": "203.0.113.77",
            "alert": {"severity": 3, "signature": "Duplicate Sig"}
        })
        ns._process_eve_line(line)
        ns._process_eve_line(line)
        threats = ns.get_threats()
        suri = [t for t in threats if t.get("reason") == "suricata_alert"]
        self.assertEqual(len(suri), 1)
        summary = [t for t in threats if t.get("reason") == "suricata_alert_summary"]
        self.assertTrue(len(summary) >= 1)

    def test_reputation_loaded_in_stats(self):
        cfg = AetherConfig()
        try:
            path = os.path.join(os.getcwd(), "tmp_reputation.txt")
            with open(path, "w", encoding="utf-8") as f:
                f.write("198.51.100.250\n")
            cfg.phase2.reputation_file = path
            ns = NetworkSentinel(cfg)
            stats = ns.get_stats()
            self.assertGreaterEqual(stats.get("reputation_size", 0), 1)
        finally:
            try:
                os.remove(path)
            except Exception:
                pass

    def test_regex_policy_threshold_override(self):
        cfg = AetherConfig()
        cfg.phase2.alert_severity_threshold = 2
        cfg.phase2.signature_policies = [
            {"pattern": r"Malicious-\d+", "regex": True, "threshold": 4}
        ]
        ns = NetworkSentinel(cfg)
        # Below override threshold -> no block
        line = json.dumps({
            "event_type": "alert",
            "src_ip": "198.18.0.5",
            "alert": {"severity": 3, "signature": "Malicious-42"}
        })
        ns._process_eve_line(line)
        self.assertNotIn("198.18.0.5", ns.get_blocked_ips())
        # At/above override threshold -> block
        line2 = json.dumps({
            "event_type": "alert",
            "src_ip": "198.18.0.5",
            "alert": {"severity": 4, "signature": "Malicious-99"}
        })
        ns._process_eve_line(line2)
        self.assertIn("198.18.0.5", ns.get_blocked_ips())

    def test_window_bucket_summary(self):
        cfg = AetherConfig()
        cfg.phase2.alert_summary_window_seconds = 1
        ns = NetworkSentinel(cfg)
        for i in range(5):
            line = json.dumps({
                "event_type": "alert",
                "src_ip": f"198.18.1.{i}",
                "alert": {"severity": 3, "signature": "BucketSig"}
            })
            ns._process_eve_line(line)
        time.sleep(1.1)
        # Trigger window roll by sending one more
        line2 = json.dumps({
            "event_type": "alert",
            "src_ip": "198.18.1.200",
            "alert": {"severity": 3, "signature": "BucketSig2"}
        })
        ns._process_eve_line(line2)
        summaries = [t for t in ns.get_threats() if t.get("reason") == "suricata_window_summary"]
        self.assertTrue(len(summaries) >= 1)

    def test_allowlist_skips_blocking(self):
        cfg = AetherConfig()
        cfg.phase2.allowlist = ["198.18.2.0/24"]
        cfg.phase2.alert_severity_threshold = 2
        ns = NetworkSentinel(cfg)
        line = json.dumps({
            "event_type": "alert",
            "src_ip": "198.18.2.42",
            "alert": {"severity": 4, "signature": "TestSig"}
        })
        ns._process_eve_line(line)
        self.assertNotIn("198.18.2.42", ns.get_blocked_ips())

    def test_denylist_forces_block(self):
        cfg = AetherConfig()
        cfg.phase2.denylist = ["198.18.3.0/24"]
        cfg.phase2.alert_severity_threshold = 4
        ns = NetworkSentinel(cfg)
        line = json.dumps({
            "event_type": "alert",
            "src_ip": "198.18.3.10",
            "alert": {"severity": 1, "signature": "LowSig"}
        })
        ns._process_eve_line(line)
        self.assertIn("198.18.3.10", ns.get_blocked_ips())

    def test_tag_only_policy(self):
        cfg = AetherConfig()
        cfg.phase2.signature_policies = [
            {"pattern": "TagOnly", "action": "tag_only"}
        ]
        ns = NetworkSentinel(cfg)
        line = json.dumps({
            "event_type": "alert",
            "src_ip": "198.18.4.10",
            "alert": {"severity": 4, "signature": "TagOnly Event"}
        })
        ns._process_eve_line(line)
        self.assertNotIn("198.18.4.10", ns.get_blocked_ips())

    def test_rate_limit_override_policy(self):
        cfg = AetherConfig()
        cfg.phase2.signature_policies = [
            {"pattern": "RL-Override", "regex": False, "threshold": 4, "rate_limit": 5, "rate_window": 2}
        ]
        ns = NetworkSentinel(cfg)
        line = json.dumps({
            "event_type": "alert",
            "src_ip": "198.18.5.10",
            "alert": {"severity": 4, "signature": "RL-Override"}
        })
        ns._process_eve_line(line)
        self.assertIn("198.18.5.10", ns._ip_rate_limit_overrides)

    def test_ttl_refresh_on_dedupe(self):
        cfg = AetherConfig()
        cfg.phase2.block_ttl_seconds = 1
        cfg.phase2.alert_dedupe_window_seconds = 60
        ns = NetworkSentinel(cfg)
        line = json.dumps({
            "event_type": "alert",
            "src_ip": "198.18.6.10",
            "alert": {"severity": 4, "signature": "RefreshMe"}
        })
        ns._process_eve_line(line)
        self.assertIn("198.18.6.10", ns.get_blocked_ips())
        time.sleep(0.6)
        # Duplicate within dedupe window to refresh TTL
        ns._process_eve_line(line)
        time.sleep(0.6)
        # Should still be blocked due to refresh
        self.assertIn("198.18.6.10", ns.get_blocked_ips())


if __name__ == "__main__":
    unittest.main()
