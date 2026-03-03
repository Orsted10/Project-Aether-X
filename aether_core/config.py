"""
AETHER-X Configuration Management
Handles loading and accessing configuration from config.toml
"""

import os
import toml
from pathlib import Path
from typing import Any, Dict, Optional
from dataclasses import dataclass, field
from datetime import timedelta


@dataclass
class CoreConfig:
    """Core system configuration"""
    name: str = "AETHER-X"
    version: str = "1.0.0-SINGULARITY"
    operation_mode: str = "ACTIVE"  # ACTIVE, PASSTHROUGH, READONLY, LOCKDOWN
    log_level: str = "INFO"
    log_format: str = "json"


@dataclass
class DatabaseConfig:
    """Database configuration"""
    type: str = "sqlite"
    path: str = "data/aether.db"
    pool_size: int = 10
    max_overflow: int = 20


@dataclass
class APIConfig:
    """API server configuration"""
    host: str = "0.0.0.0"
    port: int = 8443
    ssl_enabled: bool = True
    ssl_cert: str = "certs/server.crt"
    ssl_key: str = "certs/server.key"


@dataclass
class RedisConfig:
    """Redis cache configuration"""
    host: str = "localhost"
    port: int = 6379
    db: int = 0
    password: str = ""


@dataclass
class Phase1Config:
    """Phase 1: The Awakening configuration"""
    enabled: bool = True
    learning_period_hours: int = 72
    normalcy_threshold: float = 15.0
    cpu_interval: float = 1.0
    memory_interval: float = 1.0
    disk_interval: float = 5.0
    network_interval: float = 1.0
    process_interval: float = 2.0


@dataclass
class Phase2Config:
    """Phase 2: Network Sentinel configuration"""
    enabled: bool = True
    capture_interface: str = "all"
    promiscuous_mode: bool = True
    geoip_enabled: bool = True
    threat_countries: list = field(default_factory=lambda: ["CN", "RU", "IR", "KP", "SY"])
    rate_limit: int = 1000
    rate_window: int = 1
    suricata_eve_path: str = ""
    redis_blocklist_enabled: bool = False
    reputation_file: str = ""
    alert_severity_threshold: int = 2
    block_dest_on_alert: bool = False
    signature_policies: list = field(default_factory=list)
    block_ttl_seconds: int = 0
    alert_dedupe_window_seconds: int = 0
    alert_summary_window_seconds: int = 0
    redis_persist_blocks: bool = False
    redis_persist_summaries: bool = False
    allowlist: list = field(default_factory=list)
    denylist: list = field(default_factory=list)
    persist_local_blocks: bool = False
    threat_feeds_enabled: bool = False
    threat_feeds_interval_seconds: int = 3600
    threat_feeds_limit: int = 20000
    ioc_block_enabled: bool = False
    ioc_block_ttl_seconds: int = 86400


@dataclass
class Phase3Config:
    """Phase 3: Host Guardian configuration"""
    enabled: bool = True
    rootkit_scan_interval: int = 3600
    process_monitor_enabled: bool = True
    memory_scan_interval: int = 300


@dataclass
class Phase4Config:
    """Phase 4: Zero-Trust Identity configuration"""
    enabled: bool = True
    mfa_required: bool = True
    session_timeout: int = 3600
    keystroke_enabled: bool = True
    jit_enabled: bool = True


@dataclass
class Phase5Config:
    """Phase 5: Application Shield configuration"""
    enabled: bool = True
    waf_mode: str = "BLOCK"
    rasp_enabled: bool = True
    api_rate_limit: int = 1000


@dataclass
class Phase6Config:
    """Phase 6: Mirror Realm configuration"""
    enabled: bool = True
    timeout: int = 300
    max_file_size: int = 104857600


@dataclass
class Phase7Config:
    """Phase 7: Phantom Grid configuration"""
    enabled: bool = True
    honeypot_services: list = field(default_factory=lambda: ["ssh", "http", "https"])
    auto_scale: bool = True


@dataclass
class Phase8Config:
    """Phase 8: Adaptive Immune System configuration"""
    enabled: bool = True
    online_learning: bool = True
    retrain_interval_hours: int = 6
    adversarial_test_frequency: int = 86400


@dataclass
class Phase9Config:
    """Phase 9: Ghost Protocol configuration"""
    enabled: bool = False  # Requires Linux
    ip_rotation_interval: int = 300
    port_hopping: bool = True
    fake_ports: int = 100


@dataclass
class Phase10Config:
    """Phase 10: Obsidian Agent configuration"""
    enabled: bool = True
    auto_exploit: bool = True
    stealth_mode: bool = True
    nuclei_enabled: bool = True


@dataclass
class Phase11Config:
    """Phase 11: Vanguard-OFF configuration"""
    enabled: bool = True
    auto_block: bool = True
    auto_abuse_report: bool = True
    tarpit: bool = True


@dataclass
class Phase12Config:
    """Phase 12: Prophecy Engine configuration"""
    enabled: bool = True
    cve_threshold: float = 7.0
    forecast_horizon_hours: int = 72


@dataclass
class Phase13Config:
    """Phase 13: Quantum Wall configuration"""
    enabled: bool = False  # Requires liboqs
    algorithm: str = "hybrid"


@dataclass
class Phase14Config:
    """Phase 14: Neural Hardening configuration"""
    enabled: bool = True
    ensemble_models: int = 5
    robustness_threshold: float = 0.85


@dataclass
class Phase15Config:
    """Phase 15: AETHER-Mesh configuration"""
    enabled: bool = False  # Requires multiple nodes
    protocol: str = "libp2p"


@dataclass
class Phase16Config:
    """Phase 16: War Room configuration"""
    enabled: bool = True
    host: str = "0.0.0.0"
    port: int = 3000
    ssl: bool = False
    globe_enabled: bool = True
    notifications_enabled: bool = True


@dataclass
class Phase17Config:
    """Phase 17: Data Vault configuration"""
    enabled: bool = True
    auto_classify: bool = True
    backup_interval: int = 3600
    canary_enabled: bool = True


@dataclass
class Phase18Config:
    """Phase 18: Self-Sovereign AI configuration"""
    enabled: bool = True
    human_oversight: bool = True
    offensive_requires_approval: bool = True
    dead_man_switch: bool = True
    switch_timeout: int = 43200


@dataclass
class Phase19Config:
    """Phase 19: Ghost Kernel configuration"""
    enabled: bool = False  # Requires Linux
    snapshot_interval: int = 3600
    overlay_enabled: bool = True


@dataclass
class Phase20Config:
    """Phase 20: Singularity configuration"""
    enabled: bool = True
    auto_deploy: bool = True
    self_improve: bool = True
    max_agents: int = 50


@dataclass
class SecurityConfig:
    """Security settings"""
    encryption_at_rest: bool = True
    encryption_in_transit: bool = True
    audit_logging: bool = True


class AetherConfig:
    """
    AETHER-X Configuration Manager
    Loads and provides access to all system configuration
    """
    
    def __init__(self, config_path: Optional[str] = None):
        self._config_path = config_path or self._find_config()
        self._config: Dict[str, Any] = {}
        self._load_config()
        
        # Initialize sub-configs
        self.core = CoreConfig()
        self.database = DatabaseConfig()
        self.api = APIConfig()
        self.redis = RedisConfig()
        self.phase1 = Phase1Config()
        self.phase2 = Phase2Config()
        self.phase3 = Phase3Config()
        self.phase4 = Phase4Config()
        self.phase5 = Phase5Config()
        self.phase6 = Phase6Config()
        self.phase7 = Phase7Config()
        self.phase8 = Phase8Config()
        self.phase9 = Phase9Config()
        self.phase10 = Phase10Config()
        self.phase11 = Phase11Config()
        self.phase12 = Phase12Config()
        self.phase13 = Phase13Config()
        self.phase14 = Phase14Config()
        self.phase15 = Phase15Config()
        self.phase16 = Phase16Config()
        self.phase17 = Phase17Config()
        self.phase18 = Phase18Config()
        self.phase19 = Phase19Config()
        self.phase20 = Phase20Config()
        self.security = SecurityConfig()
        
        self._apply_config()
    
    def _find_config(self) -> str:
        """Find config.toml in standard locations"""
        search_paths = [
            "config.toml",
            os.path.join(os.path.dirname(__file__), "..", "config.toml"),
            os.path.join(os.getcwd(), "config.toml"),
        ]
        
        for path in search_paths:
            if os.path.exists(path):
                return path
        
        return "config.toml"
    
    def _load_config(self):
        """Load configuration from TOML file"""
        if os.path.exists(self._config_path):
            try:
                with open(self._config_path, 'r') as f:
                    self._config = toml.load(f)
            except Exception as e:
                print(f"Warning: Failed to load config from {self._config_path}: {e}")
                self._config = {}
        else:
            print(f"Warning: Config file not found at {self._config_path}, using defaults")
    
    def _apply_config(self):
        """Apply loaded configuration to dataclasses"""
        # Core
        if 'core' in self._config:
            core = self._config['core']
            self.core.name = core.get('name', self.core.name)
            self.core.version = core.get('version', self.core.version)
            self.core.operation_mode = core.get('operation_mode', self.core.operation_mode)
            self.core.log_level = core.get('log_level', self.core.log_level)
            self.core.log_format = core.get('log_format', self.core.log_format)
        
        # Database
        if 'core' in self._config and 'database' in self._config['core']:
            db = self._config['core']['database']
            self.database.type = db.get('type', self.database.type)
            self.database.path = db.get('path', self.database.path)
            self.database.pool_size = db.get('pool_size', self.database.pool_size)
        
        # API
        if 'core' in self._config and 'api' in self._config['core']:
            api = self._config['core']['api']
            self.api.host = api.get('host', self.api.host)
            self.api.port = api.get('port', self.api.port)
            self.api.ssl_enabled = api.get('ssl_enabled', self.api.ssl_enabled)
        
        # Phase configs
        self._apply_phase_config('phase1', self.phase1)
        self._apply_phase_config('phase2', self.phase2)
        self._apply_phase_config('phase3', self.phase3)
        self._apply_phase_config('phase4', self.phase4)
        self._apply_phase_config('phase5', self.phase5)
        self._apply_phase_config('phase6', self.phase6)
        self._apply_phase_config('phase7', self.phase7)
        self._apply_phase_config('phase8', self.phase8)
        self._apply_phase_config('phase9', self.phase9)
        self._apply_phase_config('phase10', self.phase10)
        self._apply_phase_config('phase11', self.phase11)
        self._apply_phase_config('phase12', self.phase12)
        self._apply_phase_config('phase13', self.phase13)
        self._apply_phase_config('phase14', self.phase14)
        self._apply_phase_config('phase15', self.phase15)
        self._apply_phase_config('phase16', self.phase16)
        self._apply_phase_config('phase17', self.phase17)
        self._apply_phase_config('phase18', self.phase18)
        self._apply_phase_config('phase19', self.phase19)
        self._apply_phase_config('phase20', self.phase20)
        
        # Security
        if 'security' in self._config:
            sec = self._config['security']
            self.security.encryption_at_rest = sec.get('encryption_at_rest', True)
            self.security.encryption_in_transit = sec.get('encryption_in_transit', True)
            self.security.audit_logging = sec.get('audit_logging', True)
    
    def _apply_phase_config(self, phase_key: str, config_obj):
        """Apply configuration to a phase config object"""
        if phase_key in self._config:
            phase = self._config[phase_key]
            for key, value in phase.items():
                if hasattr(config_obj, key):
                    setattr(config_obj, key, value)
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get a configuration value by dot-notation key"""
        keys = key.split('.')
        value = self._config
        for k in keys:
            if isinstance(value, dict):
                value = value.get(k)
                if value is None:
                    return default
            else:
                return default
        return value
    
    def is_enabled(self, phase: int) -> bool:
        """Check if a phase is enabled"""
        phase_config = getattr(self, f'phase{phase}', None)
        if phase_config:
            return getattr(phase_config, 'enabled', False)
        return False
    
    def reload(self):
        """Reload configuration from file"""
        self._load_config()
        self._apply_config()
    
    def __repr__(self) -> str:
        return f"<AetherConfig: {self.core.name} v{self.core.version} mode={self.core.operation_mode}>"


# Global config instance
_config_instance: Optional[AetherConfig] = None


def get_config() -> AetherConfig:
    """Get global configuration instance"""
    global _config_instance
    if _config_instance is None:
        _config_instance = AetherConfig()
    return _config_instance


def init_config(config_path: str = None) -> AetherConfig:
    """Initialize global configuration"""
    global _config_instance
    _config_instance = AetherConfig(config_path)
    return _config_instance
