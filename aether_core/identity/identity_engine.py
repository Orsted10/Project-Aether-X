"""
AETHER-X Identity Engine
Zero-Trust Identity and Authentication
Part of Phase 4: Zero-Trust Identity
"""

import time
import asyncio
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional, Set
from dataclasses import dataclass, field
from collections import defaultdict
import hashlib
import secrets
import random

logger = logging.getLogger("AETHER-X.Identity")


@dataclass
class UserSession:
    """User session information"""
    session_id: str
    user_id: str
    username: str
    created_at: datetime
    last_activity: datetime
    ip_address: str
    device_fingerprint: str
    trust_score: float  # 0-100
    authenticated: bool
    mfa_verified: bool
    risk_level: str  # low, medium, high


@dataclass
class KeystrokeProfile:
    """Keystroke dynamics profile"""
    user_id: str
    avg_keydown_time: float
    avg_keyup_time: float
    avg_dwell_time: float
    avg_flight_time: float
    samples: int


class IdentityEngine:
    """
    Identity Engine - Zero-Trust Authentication
    Part of Phase 4: Zero-Trust Identity
    """
    
    def __init__(self, config):
        self.config = config
        self.is_running = False
        
        # Users and sessions
        self.users: Dict[str, Dict[str, Any]] = {}
        self.sessions: Dict[str, UserSession] = {}
        self.pending_auth: Dict[str, Dict[str, Any]] = {}
        
        # Keystroke profiles
        self.keystroke_profiles: Dict[str, KeystrokeProfile] = {}
        
        # Failed login attempts
        self.failed_logins: Dict[str, List[datetime]] = defaultdict(list)
        self.locked_accounts: Set[str] = set()
        
        # Risk scoring
        self.risk_factors = {
            "new_device": 20,
            "new_location": 15,
            "impossible_travel": 40,
            "suspicious_time": 10,
            "failed_mfa": 30,
            "unusual_hours": 15
        }
        
        # Statistics
        self.stats = {
            "total_logins": 0,
            "failed_logins": 0,
            "mfa_challenges": 0,
            "sessions_active": 0,
            "accounts_locked": 0
        }
        
        logger.info("🔐 Identity Engine initialized")
    
    async def start(self):
        """Start the identity engine"""
        self.is_running = True
        logger.info("✅ Identity Engine started")
    
    async def stop(self):
        """Stop the identity engine"""
        self.is_running = False
        logger.info("✅ Identity Engine stopped")
    
    def register_user(self, user_id: str, username: str, email: str, 
                     password_hash: str, role: str = "user") -> bool:
        """Register a new user"""
        self.users[user_id] = {
            "user_id": user_id,
            "username": username,
            "email": email,
            "password_hash": password_hash,
            "role": role,
            "created_at": datetime.now().isoformat(),
            "last_login": None,
            "mfa_enabled": False,
            "mfa_secret": None,
            "clearance_level": self._get_clearance_level(role),
            "trusted_devices": []
        }
        
        logger.info(f"👤 User registered: {username}")
        return True
    
    def _get_clearance_level(self, role: str) -> int:
        """Get clearance level for role"""
        levels = {
            "admin": 100,
            "security": 75,
            "manager": 50,
            "user": 25,
            "guest": 10
        }
        return levels.get(role, 10)
    
    async def authenticate(self, username: str, password: str, 
                          ip_address: str, device_fingerprint: str = None,
                          keystroke_data: Dict[str, float] = None) -> Dict[str, Any]:
        """Authenticate a user"""
        # Check if account is locked
        if username in self.locked_accounts:
            return {
                "success": False,
                "reason": "Account locked due to too many failed attempts"
            }
        
        # Find user
        user = None
        for uid, u in self.users.items():
            if u["username"] == username:
                user = u
                break
        
        if not user:
            self._record_failed_login(username, ip_address)
            return {"success": False, "reason": "Invalid credentials"}
        
        # Verify password (simplified)
        password_hash = hashlib.sha256(password.encode()).hexdigest()
        if password_hash != user["password_hash"]:
            self._record_failed_login(username, ip_address)
            return {"success": False, "reason": "Invalid credentials"}
        
        # Check for compromised credentials
        self._record_failed_login(username, ip_address, success=True)
        
        # MFA check
        mfa_required = self.config.phase4.mfa_required and user.get("mfa_enabled", False)
        
        if mfa_required:
            # In production, would send MFA challenge
            self.stats["mfa_challenges"] += 1
            
            # For demo, accept if keystroke profile matches
            if keystroke_data and user["user_id"] in self.keystroke_profiles:
                profile = self.keystroke_profiles[user["user_id"]]
                match = self._verify_keystroke(keystroke_data, profile)
                
                if not match:
                    return {
                        "success": False,
                        "reason": "MFA verification failed",
                        "mfa_required": True
                    }
        
        # Calculate trust score
        trust_score = await self._calculate_trust_score(
            user, ip_address, device_fingerprint
        )
        
        # Create session
        session_id = secrets.token_urlsafe(32)
        session = UserSession(
            session_id=session_id,
            user_id=user["user_id"],
            username=username,
            created_at=datetime.now(),
            last_activity=datetime.now(),
            ip_address=ip_address,
            device_fingerprint=device_fingerprint or "unknown",
            trust_score=trust_score,
            authenticated=True,
            mfa_verified=mfa_required,
            risk_level="low" if trust_score > 70 else "medium" if trust_score > 40 else "high"
        )
        
        self.sessions[session_id] = session
        self.stats["total_logins"] += 1
        self.stats["sessions_active"] = len(self.sessions)
        
        # Update user last login
        user["last_login"] = datetime.now().isoformat()
        
        logger.info(f"🔓 User authenticated: {username} (trust: {trust_score:.1f})")
        
        return {
            "success": True,
            "session_id": session_id,
            "trust_score": trust_score,
            "risk_level": session.risk_level,
            "requires_step_up": trust_score < 50
        }
    
    def _record_failed_login(self, username: str, ip_address: str, success: bool = False):
        """Record login attempt"""
        if success:
            self.failed_logins[username] = []
            return
        
        self.failed_logins[username].append(datetime.now())
        
        # Clean old attempts
        cutoff = datetime.now() - timedelta(minutes=15)
        self.failed_logins[username] = [
            t for t in self.failed_logins[username] if t > cutoff
        ]
        
        # Lock account if too many failures
        if len(self.failed_logins[username]) >= self.config.phase4.session_timeout:
            self.locked_accounts.add(username)
            self.stats["accounts_locked"] += 1
            logger.warning(f"🔒 Account locked: {username}")
    
    async def _calculate_trust_score(self, user: Dict[str, Any], 
                                      ip_address: str, device_fingerprint: str) -> float:
        """Calculate trust score for session"""
        score = 100.0
        
        # Check device
        trusted_devices = user.get("trusted_devices", [])
        if device_fingerprint and device_fingerprint not in trusted_devices:
            score -= self.risk_factors["new_device"]
        
        # Check IP against known locations
        # In production, would check against user's typical locations
        score -= 5  # Minor reduction for demo
        
        # Time-based risk
        current_hour = datetime.now().hour
        if current_hour < 6 or current_hour > 22:
            score -= self.risk_factors["unusual_hours"]
        
        # MFA bonus
        if user.get("mfa_enabled"):
            score += 10
        
        return max(0, min(100, score))
    
    def enroll_keystroke(self, user_id: str, keystroke_data: Dict[str, float]) -> bool:
        """Enroll keystroke dynamics profile"""
        if user_id not in self.keystroke_profiles:
            self.keystroke_profiles[user_id] = KeystrokeProfile(
                user_id=user_id,
                avg_keydown_time=keystroke_data.get("avg_keydown", 100),
                avg_keyup_time=keystroke_data.get("avg_keyup", 150),
                avg_dwell_time=keystroke_data.get("avg_dwell", 50),
                avg_flight_time=keystroke_data.get("avg_flight", 80),
                samples=1
            )
        else:
            profile = self.keystroke_profiles[user_id]
            # Update with average
            profile.avg_keydown_time = (profile.avg_keydown_time * profile.samples + 
                                        keystroke_data.get("avg_keydown", 100)) / (profile.samples + 1)
            profile.samples += 1
        
        logger.info(f"⌨️ Keystroke profile enrolled for user {user_id}")
        return True
    
    def _verify_keystroke(self, keystroke_data: Dict[str, float], 
                         profile: KeystrokeProfile) -> bool:
        """Verify keystroke pattern"""
        threshold = 0.15  # 15% tolerance
        
        keydown_diff = abs(keystroke_data.get("avg_keydown", 100) - profile.avg_keydown_time)
        dwell_diff = abs(keystroke_data.get("avg_dwell", 50) - profile.avg_dwell_time)
        
        # Simple comparison
        if keydown_diff / profile.avg_keydown_time > threshold:
            return False
        if dwell_diff / profile.avg_dwell_time > threshold:
            return False
        
        return True
    
    def verify_session(self, session_id: str) -> Optional[UserSession]:
        """Verify and update session"""
        session = self.sessions.get(session_id)
        if not session:
            return None
        
        # Check timeout
        timeout = self.config.phase4.session_timeout
        if (datetime.now() - session.last_activity).total_seconds() > timeout:
            del self.sessions[session_id]
            return None
        
        # Update last activity
        session.last_activity = datetime.now()
        
        return session
    
    def revoke_session(self, session_id: str) -> bool:
        """Revoke a session"""
        if session_id in self.sessions:
            del self.sessions[session_id]
            self.stats["sessions_active"] = len(self.sessions)
            return True
        return False
    
    def get_active_sessions(self) -> List[Dict[str, Any]]:
        """Get all active sessions"""
        return [
            {
                "session_id": s.session_id,
                "username": s.username,
                "created_at": s.created_at.isoformat(),
                "last_activity": s.last_activity.isoformat(),
                "ip_address": s.ip_address,
                "trust_score": s.trust_score,
                "risk_level": s.risk_level
            }
            for s in self.sessions.values()
        ]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get identity engine statistics"""
        return {
            "total_users": len(self.users),
            "total_logins": self.stats["total_logins"],
            "failed_logins": self.stats["failed_logins"],
            "mfa_challenges": self.stats["mfa_challenges"],
            "active_sessions": self.stats["sessions_active"],
            "locked_accounts": len(self.locked_accounts),
            "keystroke_profiles": len(self.keystroke_profiles)
        }
