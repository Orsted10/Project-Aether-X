"""
AETHER-X Comprehensive Test Suite
Tests for all core modules
"""

import asyncio
import unittest
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from aether_core.config import AetherConfig
from aether_core.core_singularity import AetherCore, ThreatLevel, SystemMode


class TestAetherConfig(unittest.TestCase):
    """Test configuration management"""
    
    def test_config_loading(self):
        """Test config loads from TOML"""
        config = AetherConfig()
        self.assertEqual(config.core.name, "AETHER-X")
        self.assertEqual(config.core.version, "1.0.0-SINGULARITY")
    
    def test_config_defaults(self):
        """Test default values"""
        config = AetherConfig()
        self.assertTrue(config.core.operation_mode in ["ACTIVE", "PASSTHROUGH", "READONLY", "LOCKDOWN"])
    
    def test_phase_enabled(self):
        """Test phase enablement"""
        config = AetherConfig()
        # Should have phase configs
        self.assertTrue(hasattr(config, 'phase1'))
        self.assertTrue(hasattr(config, 'phase2'))
    
    def test_config_get(self):
        """Test config get method"""
        config = AetherConfig()
        self.assertEqual(config.get('core.name'), "AETHER-X")


class TestAetherCore(unittest.TestCase):
    """Test core singularity"""
    
    def setUp(self):
        """Set up test"""
        self.core = AetherCore()
    
    def test_core_initialization(self):
        """Test core initializes"""
        self.assertEqual(self.core.config.core.name, "AETHER-X")
        self.assertFalse(self.core.is_running)
        self.assertEqual(self.core.mode, SystemMode.ACTIVE)
    
    def test_threat_level(self):
        """Test threat levels"""
        self.assertEqual(ThreatLevel.INFO.value, 0)
        self.assertEqual(ThreatLevel.CRITICAL.value, 4)
        self.assertEqual(ThreatLevel.EMERGENCY.value, 5)
    
    def test_set_mode(self):
        """Test mode setting"""
        self.core.set_mode("lockdown")
        self.assertEqual(self.core.mode, SystemMode.LOCKDOWN)
        
        self.core.set_mode("passthrough")
        self.assertEqual(self.core.mode, SystemMode.PASSTHROUGH)
    
    def test_get_status(self):
        """Test status retrieval"""
        status = self.core.get_status()
        self.assertIn('name', status)
        self.assertIn('version', status)
        self.assertIn('mode', status)
        self.assertIn('normalcy_score', status)
    
    def test_get_threats(self):
        """Test threat retrieval"""
        threats = self.core.get_threats()
        self.assertIsInstance(threats, list)
        
        threats = self.core.get_threats(status="detected")
        self.assertIsInstance(threats, list)
    
    def test_on_threat_handler(self):
        """Test threat handler registration"""
        handler_called = False
        
        async def handler(threat):
            nonlocal handler_called
            handler_called = True
        
        self.core.on_threat(handler)
        self.assertEqual(len(self.core.threat_handlers), 1)


class TestTelemetry(unittest.TestCase):
    """Test system telemetry"""
    
    def test_telemetry_import(self):
        """Test telemetry module imports"""
        from aether_core.telemetry.system_monitor import SystemMonitor
        self.assertTrue(hasattr(SystemMonitor, 'start'))
        self.assertTrue(hasattr(SystemMonitor, 'stop'))
    
    def test_telemetry_initialization(self):
        """Test monitor initialization"""
        from aether_core.telemetry.system_monitor import SystemMonitor
        config = AetherConfig()
        monitor = SystemMonitor(config)
        self.assertFalse(monitor.is_running)
        self.assertTrue(monitor.is_learning)


class TestNetworkSentinel(unittest.TestCase):
    """Test network sentinel"""
    
    def test_network_import(self):
        """Test network module imports"""
        from aether_core.network.network_sentinel import NetworkSentinel
        self.assertTrue(hasattr(NetworkSentinel, 'start'))
    
    def test_network_initialization(self):
        """Test network sentinel initialization"""
        from aether_core.network.network_sentinel import NetworkSentinel
        config = AetherConfig()
        sentinel = NetworkSentinel(config)
        self.assertFalse(sentinel.is_running)


class TestSecurityModules(unittest.TestCase):
    """Test security modules"""
    
    def test_host_guardian(self):
        """Test host guardian"""
        from aether_core.security.host_guardian import HostGuardian
        config = AetherConfig()
        guardian = HostGuardian(config)
        self.assertFalse(guardian.is_running)
    
    def test_application_shield(self):
        """Test application shield"""
        from aether_core.security.application_shield import ApplicationShield
        config = AetherConfig()
        shield = ApplicationShield(config)
        self.assertFalse(shield.is_running)
    
    def test_mirror_realm(self):
        """Test mirror realm"""
        from aether_core.security.mirror_realm import MirrorRealm
        config = AetherConfig()
        realm = MirrorRealm(config)
        self.assertFalse(realm.is_running)
    
    def test_phantom_grid(self):
        """Test phantom grid"""
        from aether_core.security.phantom_grid import PhantomGrid
        config = AetherConfig()
        grid = PhantomGrid(config)
        self.assertFalse(grid.is_running)
    
    def test_data_vault(self):
        """Test data vault"""
        from aether_core.security.data_vault import DataVault
        config = AetherConfig()
        vault = DataVault(config)
        self.assertFalse(vault.is_running)


class TestAIModules(unittest.TestCase):
    """Test AI modules"""
    
    def test_adaptive_immune(self):
        """Test adaptive immune"""
        from aether_core.ai.adaptive_immune import AdaptiveImmune
        config = AetherConfig()
        ai = AdaptiveImmune(config)
        self.assertFalse(ai.is_running)
    
    def test_prophecy_engine(self):
        """Test prophecy engine"""
        from aether_core.ai.prophecy_engine import ProphecyEngine
        config = AetherConfig()
        engine = ProphecyEngine(config)
        self.assertFalse(engine.is_running)
    
    def test_singularity_ascension(self):
        """Test singularity"""
        from aether_core.ai.singularity_ascension import SingularityAscension
        config = AetherConfig()
        singularity = SingularityAscension(config)
        self.assertFalse(singularity.is_running)


class TestIdentity(unittest.TestCase):
    """Test identity module"""
    
    def test_identity_engine(self):
        """Test identity engine"""
        from aether_core.identity.identity_engine import IdentityEngine
        config = AetherConfig()
        engine = IdentityEngine(config)
        self.assertFalse(engine.is_running)


class TestAgents(unittest.TestCase):
    """Test agent modules"""
    
    def test_obsidian_agent(self):
        """Test obsidian agent"""
        from aether_core.agents.obsidian_agent import ObsidianAgent
        config = AetherConfig()
        agent = ObsidianAgent(config)
        self.assertFalse(agent.is_running)
    
    def test_vanguard_off(self):
        """Test vanguard"""
        from aether_core.agents.vanguard_off import VanguardOFF
        config = AetherConfig()
        vanguard = VanguardOFF(config)
        self.assertFalse(vanguard.is_running)


class TestGovernance(unittest.TestCase):
    """Test governance module"""
    
    def test_ethics_engine(self):
        """Test ethics engine"""
        from aether_core.governance.ethics_engine import EthicsEngine
        config = AetherConfig()
        engine = EthicsEngine(config)
        self.assertFalse(engine.is_running)


class TestWarRoom(unittest.TestCase):
    """Test war room"""
    
    def test_war_room_server(self):
        """Test war room server"""
        from aether_core.warroom.war_room_server import WarRoomServer
        config = AetherConfig()
        core = AetherCore()
        server = WarRoomServer(config, core)
        self.assertFalse(server.is_running)


class TestIntel(unittest.TestCase):
    """Test intel modules"""
    
    def test_threat_intel(self):
        """Test threat intel"""
        from aether_core.intel.threat_intel import ThreatIntelCenter
        config = AetherConfig()
        intel = ThreatIntelCenter(config)
        self.assertFalse(intel.is_running)


class TestSecurityExtended(unittest.TestCase):
    """Test extended security modules"""
    
    def test_endpoint_guardian(self):
        """Test endpoint guardian"""
        from aether_core.security.endpoint_guardian import EndpointGuardian
        config = AetherConfig()
        guardian = EndpointGuardian(config)
        self.assertFalse(guardian.is_running)
    
    def test_email_security(self):
        """Test email security"""
        from aether_core.security.email_security import EmailSecurityGateway
        config = AetherConfig()
        gateway = EmailSecurityGateway(config)
        self.assertFalse(gateway.is_running)
    
    def test_cloud_security(self):
        """Test cloud security"""
        from aether_core.security.cloud_security import CloudSecurityMonitor
        config = AetherConfig()
        monitor = CloudSecurityMonitor(config)
        self.assertFalse(monitor.is_running)
    
    def test_forensics(self):
        """Test forensics"""
        from aether_core.security.forensics import DigitalForensics
        config = AetherConfig()
        forensics = DigitalForensics(config)
        self.assertFalse(forensics.is_running)
    
    def test_vuln_scanner(self):
        """Test vulnerability scanner"""
        from aether_core.security.vuln_scanner import VulnerabilityScanner
        config = AetherConfig()
        scanner = VulnerabilityScanner(config)
        self.assertFalse(scanner.is_running)
    
    def test_siem(self):
        """Test SIEM"""
        from aether_core.security.vuln_scanner import SIEM
        config = AetherConfig()
        siem = SIEM(config)
        self.assertFalse(siem.is_running)
    
    def test_ueba(self):
        """Test UEBA"""
        from aether_core.security.vuln_scanner import UEBA
        config = AetherConfig()
        ueba = UEBA(config)
        self.assertFalse(ueba.is_running)


class TestSOC(unittest.TestCase):
    """Test SOC module"""
    
    def test_security_ops_center(self):
        """Test SOC"""
        from aether_core.soc.security_ops_center import SecurityOperationsCenter
        config = AetherConfig()
        soc = SecurityOperationsCenter(config)
        self.assertFalse(soc.is_running)


class TestThreatPlatform(unittest.TestCase):
    """Test threat platform"""
    
    def test_tip(self):
        """Test TIP"""
        from aether_core.security.threat_platform import ThreatIntelligencePlatform
        config = AetherConfig()
        tip = ThreatIntelligencePlatform(config)
        self.assertFalse(tip.is_running)
    
    def test_soar(self):
        """Test SOAR"""
        from aether_core.security.threat_platform import SecurityOrchestration
        config = AetherConfig()
        soar = SecurityOrchestration(config)
        self.assertFalse(soar.is_running)
    
    def test_dlp(self):
        """Test DLP"""
        from aether_core.security.threat_platform import DataLossPrevention
        config = AetherConfig()
        dlp = DataLossPrevention(config)
        self.assertFalse(dlp.is_running)
    
    def test_waf(self):
        """Test WAF"""
        from aether_core.security.threat_platform import WebApplicationFirewall
        config = AetherConfig()
        waf = WebApplicationFirewall(config)
        self.assertFalse(waf.is_running)
    
    def test_zero_trust(self):
        """Test Zero Trust"""
        from aether_core.security.threat_platform import ZeroTrustArchitecture
        config = AetherConfig()
        zt = ZeroTrustArchitecture(config)
        self.assertFalse(zt.is_running)


class TestModuleCount(unittest.TestCase):
    """Test module count"""
    
    def test_total_modules(self):
        """Test we have many modules"""
        modules = [
            "aether_core.config",
            "aether_core.core_singularity",
            "aether_core.telemetry.system_monitor",
            "aether_core.network.network_sentinel",
            "aether_core.security.host_guardian",
            "aether_core.security.application_shield",
            "aether_core.security.mirror_realm",
            "aether_core.security.phantom_grid",
            "aether_core.security.data_vault",
            "aether_core.ai.adaptive_immune",
            "aether_core.ai.prophecy_engine",
            "aether_core.ai.singularity_ascension",
            "aether_core.identity.identity_engine",
            "aether_core.agents.obsidian_agent",
            "aether_core.agents.vanguard_off",
            "aether_core.governance.ethics_engine",
            "aether_core.warroom.war_room_server",
            "aether_core.intel.threat_intel",
            "aether_core.security.endpoint_guardian",
            "aether_core.security.email_security",
            "aether_core.security.cloud_security",
            "aether_core.security.forensics",
            "aether_core.security.vuln_scanner",
            "aether_core.security.threat_platform",
            "aether_core.soc.security_ops_center"
        ]
        
        # All modules should be importable
        for module in modules:
            try:
                __import__(module)
            except ImportError as e:
                self.fail(f"Failed to import {module}: {e}")
        
        self.assertGreaterEqual(len(modules), 20)


def run_tests():
    """Run all tests"""
    print("=" * 60)
    print("AETHER-X COMPREHENSIVE TEST SUITE")
    print("=" * 60)
    
    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Add all test classes
    test_classes = [
        TestAetherConfig,
        TestAetherCore,
        TestTelemetry,
        TestNetworkSentinel,
        TestSecurityModules,
        TestAIModules,
        TestIdentity,
        TestAgents,
        TestGovernance,
        TestWarRoom,
        TestIntel,
        TestSecurityExtended,
        TestSOC,
        TestThreatPlatform,
        TestModuleCount
    ]
    
    for test_class in test_classes:
        suite.addTests(loader.loadTestsFromTestCase(test_class))
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Print summary
    print("\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)
    print(f"Tests Run: {result.testsRun}")
    print(f"Successes: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    print("=" * 60)
    
    return result.wasSuccessful()


if __name__ == "__main__":
    success = run_tests()
    sys.exit(0 if success else 1)
