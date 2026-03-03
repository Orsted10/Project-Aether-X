"""
AETHER-X Phantom Grid
AI Honeypot and Deception Network
Part of Phase 7: Phantom Grid
"""

import asyncio
import logging
from datetime import datetime
from typing import Dict, List, Any, Optional, Set
from dataclasses import dataclass, field
import random
import uuid

logger = logging.getLogger("AETHER-X.PhantomGrid")


@dataclass
class HoneypotEvent:
    """Event captured in honeypot"""
    id: str
    timestamp: datetime
    honeypot_type: str
    source_ip: str
    username: str = ""
    password: str = ""
    command: str = ""
    session_data: Dict[str, Any] = field(default_factory=dict)


@dataclass
class AttackerProfile:
    """Profile of an attacker"""
    id: str
    first_seen: datetime
    last_seen: datetime
    total_interactions: int
    ip_addresses: Set[str]
    techniques: List[str]
    tools: List[str]
    sessions: int


class PhantomGrid:
    """
    Phantom Grid - AI Honeypot and Deception Network
    Part of Phase 7: Phantom Grid
    """
    
    def __init__(self, config):
        self.config = config
        self.is_running = False
        
        # Honeypot management
        self.active_honeypots: Dict[str, Dict[str, Any]] = {}
        self.honeypot_events: List[HoneypotEvent] = []
        
        # Attacker profiles
        self.attacker_profiles: Dict[str, AttackerProfile] = {}
        
        # Canary tokens
        self.canary_tokens: Dict[str, Dict[str, Any]] = {}
        
        # Honeytokens
        self.honeytokens: Dict[str, Dict[str, Any]] = {}
        
        # Statistics
        self.stats = {
            "total_interactions": 0,
            "unique_attackers": 0,
            "tokens_triggered": 0,
            "tools_detected": set()
        }
        
        logger.info("🍯 Phantom Grid initialized")
    
    async def start(self):
        """Start the phantom grid"""
        self.is_running = True
        
        # Initialize honeypots
        await self._initialize_honeypots()
        
        # Start canary token monitor
        asyncio.create_task(self._monitor_canary_tokens())
        
        logger.info("✅ Phantom Grid started")
    
    async def stop(self):
        """Stop the phantom grid"""
        self.is_running = False
        logger.info("✅ Phantom Grid stopped")
    
    async def _initialize_honeypots(self):
        """Initialize honeypot services"""
        services = self.config.phase7.honeypot_services
        
        for service in services:
            self.active_honeypots[service] = {
                "type": service,
                "status": "active",
                "created_at": datetime.now().isoformat(),
                "interactions": 0,
                "fake_data": self._generate_fake_service_data(service)
            }
        
        logger.info(f"🍯 Initialized {len(self.active_honeypots)} honeypots")
    
    def _generate_fake_service_data(self, service_type: str) -> Dict[str, Any]:
        """Generate realistic-looking fake service data"""
        fake_data = {
            "ssh": {
                "users": ["admin", "root", "user", "backup", "ftp"],
                "files": ["/etc/passwd", "/home/admin/.ssh/authorized_keys"],
                "banner": "SSH-2.0-OpenSSH_8.2p1 Ubuntu-4ubuntu0.1"
            },
            "http": {
                "server": "Apache/2.4.41 (Ubuntu)",
                "paths": ["/admin", "/backup", "/config", "/db", "/upload"],
                "title": "Corporate Portal - Login"
            },
            "https": {
                "server": "nginx/1.18.0",
                "cert_cn": "internal.corporate.local"
            },
            "smtp": {
                "banner": "220 mail.corporate.local ESMTP Postfix",
                "users": ["admin@corporate.local", "support@corporate.local"]
            },
            "rdp": {
                "banner": "RDP",
                "desktop": "Corporate Workstation"
            }
        }
        
        return fake_data.get(service_type, {})
    
    async def _monitor_canary_tokens(self):
        """Monitor for triggered canary tokens"""
        while self.is_running:
            await asyncio.sleep(1)
            
            # In production, would monitor DNS, files, etc.
            # For demo, simulate random triggers
            if random.random() < 0.001:  # Rare for demo
                await self._trigger_canary_token()
    
    async def _trigger_canary_token(self):
        """Simulate canary token being triggered"""
        token_id = random.choice(list(self.canary_tokens.keys())) if self.canary_tokens else None
        
        if token_id:
            token = self.canary_tokens[token_id]
            logger.warning(f"🚨 Canary token triggered: {token['type']}")
            
            self.stats["tokens_triggered"] += 1
            
            # Create alert
            alert = {
                "timestamp": datetime.now().isoformat(),
                "type": "canary_triggered",
                "token_id": token_id,
                "token_type": token['type']
            }
            self.honeypot_events.append(HoneypotEvent(
                id=str(uuid.uuid4()),
                timestamp=datetime.now(),
                honeypot_type="canary",
                source_ip=token.get('source_ip', 'unknown'),
                session_data=alert
            ))
    
    async def capture_event(self, honeypot_type: str, source_ip: str, 
                           event_data: Dict[str, Any]) -> str:
        """Capture an event from a honeypot"""
        event = HoneypotEvent(
            id=str(uuid.uuid4()),
            timestamp=datetime.now(),
            honeypot_type=honeypot_type,
            source_ip=source_ip,
            username=event_data.get('username', ''),
            password=event_data.get('password', ''),
            command=event_data.get('command', ''),
            session_data=event_data
        )
        
        self.honeypot_events.append(event)
        self.stats["total_interactions"] += 1
        
        # Update attacker profile
        await self._update_attacker_profile(source_ip, event_data)
        
        # Update honeypot stats
        if honeypot_type in self.active_honeypots:
            self.active_honeypots[honeypot_type]["interactions"] += 1
        
        return event.id
    
    async def _update_attacker_profile(self, source_ip: str, event_data: Dict[str, Any]):
        """Update profile of attacker"""
        if source_ip not in self.attacker_profiles:
            self.attacker_profiles[source_ip] = AttackerProfile(
                id=str(uuid.uuid4()),
                first_seen=datetime.now(),
                last_seen=datetime.now(),
                total_interactions=0,
                ip_addresses={source_ip},
                techniques=[],
                tools=[],
                sessions=1
            )
            self.stats["unique_attackers"] += 1
        
        profile = self.attacker_profiles[source_ip]
        profile.last_seen = datetime.now()
        profile.total_interactions += 1
        
        # Track techniques
        if 'command' in event_data:
            cmd = event_data['command'].lower()
            if 'nmap' in cmd:
                profile.techniques.append("port_scan")
                profile.tools.append("nmap")
                self.stats["tools_detected"].add("nmap")
            if 'sqlmap' in cmd:
                profile.techniques.append("sql_injection")
                profile.tools.append("sqlmap")
                self.stats["tools_detected"].add("sqlmap")
            if 'wpscan' in cmd:
                profile.techniques.append("web_scan")
                profile.tools.append("wpscan")
                self.stats["tools_detected"].add("wpscan")
    
    def generate_canary_token(self, token_type: str = "file") -> str:
        """Generate a new canary token"""
        token_id = str(uuid.uuid4())
        
        self.canary_tokens[token_id] = {
            "type": token_type,
            "created_at": datetime.now().isoformat(),
            "triggered": False,
            "description": f"Fake {token_type} token"
        }
        
        return token_id
    
    def generate_honeytoken(self, token_type: str = "aws") -> Dict[str, str]:
        """Generate a fake credential for detection"""
        token_id = str(uuid.uuid4())
        
        honeytokens = {
            "aws": {
                "access_key": "AKIA" + "".join(random.choices("ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789", k=16)),
                "secret_key": "".join(random.choices("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789", k=40))
            },
            "github": {
                "token": "ghp_" + "".join(random.choices("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789", k=36))
            },
            "api": {
                "key": "sk-" + "".join(random.choices("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789", k=48))
            }
        }
        
        token_data = honeytokens.get(token_type, {})
        self.honeytokens[token_id] = {
            "type": token_type,
            "created_at": datetime.now().isoformat(),
            "triggered": False,
            **token_data
        }
        
        return {"token_id": token_id, **token_data}
    
    def get_honeypot_events(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Get honeypot events"""
        events = self.honeypot_events[-limit:]
        return [
            {
                "id": e.id,
                "timestamp": e.timestamp.isoformat(),
                "type": e.honeypot_type,
                "source_ip": e.source_ip,
                "username": e.username,
                "command": e.command
            }
            for e in events
        ]
    
    def get_attacker_profiles(self) -> List[Dict[str, Any]]:
        """Get attacker profiles"""
        return [
            {
                "id": p.id,
                "first_seen": p.first_seen.isoformat(),
                "last_seen": p.last_seen.isoformat(),
                "total_interactions": p.total_interactions,
                "ip_count": len(p.ip_addresses),
                "techniques": list(set(p.techniques)),
                "tools": list(set(p.tools)),
                "sessions": p.sessions
            }
            for p in self.attacker_profiles.values()
        ]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get phantom grid statistics"""
        return {
            "active_honeypots": len(self.active_honeypots),
            "total_interactions": self.stats["total_interactions"],
            "unique_attackers": self.stats["unique_attackers"],
            "tokens_triggered": self.stats["tokens_triggered"],
            "tools_detected": list(self.stats["tools_detected"]),
            "canary_tokens": len(self.canary_tokens),
            "honeytokens": len(self.honeytokens)
        }
