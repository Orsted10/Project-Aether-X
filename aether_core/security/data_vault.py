"""
AETHER-X Data Vault
AI-Secured Data Protection Engine
Part of Phase 17: Data Vault
"""

import os
import time
import asyncio
import logging
import hashlib
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
from collections import defaultdict

logger = logger = logging.getLogger("AETHER-X.DataVault")


@dataclass
class DataClassification:
    """Data classification level"""
    level: str  # public, internal, confidential, top_secret
    sensitivity: int  # 0-100
    encryption_required: bool
    retention_days: int


@dataclass
class DataAccessEvent:
    """Data access event"""
    id: str
    timestamp: datetime
    user: str
    resource: str
    action: str  # read, write, delete, copy
    classification: str
    approved: bool


class DataVault:
    """
    Data Vault - AI-Secured Data Protection
    Part of Phase 17: Data Vault
    """
    
    def __init__(self, config):
        self.config = config
        self.is_running = False
        
        # Classification levels
        self.classifications = {
            "public": DataClassification("public", 0, False, 365),
            "internal": DataClassification("internal", 25, True, 730),
            "confidential": DataClassification("confidential", 75, True, 1825),
            "top_secret": DataClassification("top_secret", 100, True, 3650)
        }
        
        # Data inventory
        self.data_inventory: Dict[str, Dict[str, Any]] = {}
        
        # Access events
        self.access_events: List[DataAccessEvent] = []
        
        # Canary files
        self.canary_files: Dict[str, Dict[str, Any]] = {}
        
        # DLP alerts
        self.dlp_alerts: List[Dict[str, Any]] = []
        
        # Statistics
        self.stats = {
            "total_files": 0,
            "classified_files": 0,
            "encrypted_files": 0,
            "access_events": 0,
            "dlp_alerts": 0,
            "canary_triggers": 0
        }
        
        logger.info("🔒 Data Vault initialized")
    
    async def start(self):
        """Start the data vault"""
        self.is_running = True
        
        # Initialize canary files
        await self._initialize_canary_files()
        
        # Start monitoring
        asyncio.create_task(self._monitor_data_access())
        
        logger.info("✅ Data Vault started")
    
    async def stop(self):
        """Stop the data vault"""
        self.is_running = False
        logger.info("✅ Data Vault stopped")
    
    async def _initialize_canary_files(self):
        """Initialize canary files for ransomware detection"""
        # In production, would create actual decoy files
        # For demo, track virtual canaries
        for i in range(100):
            canary_id = f"canary_{i}"
            self.canary_files[canary_id] = {
                "path": f"/var/spool/important_{i}.txt",
                "created_at": datetime.now().isoformat(),
                "touched": False,
                "hash": hashlib.sha256(f"important_{i}_data".encode()).hexdigest()
            }
        
        logger.info(f"🔔 Initialized {len(self.canary_files)} canary files")
    
    async def _monitor_data_access(self):
        """Monitor data access for policy violations"""
        while self.is_running:
            await asyncio.sleep(1)
            # In production, would use filesystem hooks
    
    async def classify_data(self, filepath: str, content: str = None) -> Dict[str, Any]:
        """Classify a file or data"""
        result = {
            "filepath": filepath,
            "classification": "public",
            "confidence": 0.0,
            "reason": []
        }
        
        # Simple keyword-based classification
        sensitive_keywords = {
            "confidential": ["confidential", "internal", "proprietary", "private"],
            "top_secret": ["secret", "classified", "top secret", "classified"],
        }
        
        content_lower = content.lower() if content else ""
        
        # Check for sensitive keywords
        for level, keywords in sensitive_keywords.items():
            for keyword in keywords:
                if keyword in content_lower:
                    result["classification"] = level
                    result["confidence"] = min(result["confidence"] + 0.3, 1.0)
                    result["reason"].append(f"Contains sensitive keyword: {keyword}")
        
        # Check file extension
        if filepath.endswith(('.p12', '.key', '.pem', '.der', '.pfx')):
            result["classification"] = "top_secret"
            result["confidence"] = 0.95
            result["reason"].append("Contains cryptographic key")
        
        # Check for PII patterns
        import re
        pii_patterns = [
            (r'\b\d{3}-\d{2}-\d{4}\b', "SSN"),
            (r'\b\d{4}[\s-]?\d{4}[\s-]?\d{4}[\s-]?\d{4}\b', "Credit Card"),
            (r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', "Email"),
        ]
        
        for pattern, pii_type in pii_patterns:
            if re.search(pattern, content_lower):
                result["classification"] = "confidential"
                result["confidence"] = max(result["confidence"], 0.8)
                result["reason"].append(f"Contains {pii_type}")
        
        # Add to inventory
        self.data_inventory[filepath] = {
            "classification": result["classification"],
            "confidence": result["confidence"],
            "classified_at": datetime.now().isoformat(),
            "encrypted": self.classifications[result["classification"]].encryption_required
        }
        
        self.stats["classified_files"] += 1
        
        return result
    
    async def check_access(self, user: str, resource: str, action: str) -> Dict[str, Any]:
        """Check if access should be allowed"""
        # Get resource classification
        classification = self.data_inventory.get(resource, {}).get("classification", "public")
        required_level = self.classifications[classification].sensitivity
        
        # Check user clearance (simplified)
        user_clearance = self._get_user_clearance(user)
        
        result = {
            "approved": user_clearance >= required_level,
            "classification": classification,
            "user_clearance": user_clearance,
            "required_level": required_level,
            "reason": ""
        }
        
        if not result["approved"]:
            result["reason"] = f"User {user} has clearance {user_clearance} but requires {required_level}"
        
        # Log access event
        self.access_events.append(DataAccessEvent(
            id=str(int(time.time() * 1000)),
            timestamp=datetime.now(),
            user=user,
            resource=resource,
            action=action,
            classification=classification,
            approved=result["approved"]
        ))
        
        self.stats["access_events"] += 1
        
        return result
    
    def _get_user_clearance(self, user: str) -> int:
        """Get user clearance level (simplified)"""
        clearance_map = {
            "admin": 100,
            "root": 100,
            "security": 75,
            "manager": 50,
            "user": 25,
            "guest": 0
        }
        
        user_lower = user.lower()
        for key, level in clearance_map.items():
            if key in user_lower:
                return level
        
        return 10  # Default low clearance
    
    async def encrypt_data(self, data: str) -> str:
        """Encrypt data (simplified)"""
        # In production, use proper encryption
        import base64
        return base64.b64encode(data.encode()).decode()
    
    async def decrypt_data(self, encrypted_data: str) -> str:
        """Decrypt data (simplified)"""
        import base64
        return base64.b64decode(encrypted_data.encode()).decode()
    
    def check_canary(self, filepath: str) -> bool:
        """Check if a canary file was touched (ransomware detection)"""
        for canary_id, canary in self.canary_files.items():
            if filepath == canary["path"] and not canary["touched"]:
                canary["touched"] = True
                canary["touched_at"] = datetime.now().isoformat()
                self.stats["canary_triggers"] += 1
                
                logger.warning(f"🚨 RANSOMWARE ALERT: Canary file {filepath} touched!")
                
                self.dlp_alerts.append({
                    "timestamp": datetime.now().isoformat(),
                    "type": "ransomware_detected",
                    "file": filepath,
                    "severity": "critical"
                })
                self.stats["dlp_alerts"] += 1
                
                return True
        
        return False
    
    def create_backup(self, filepath: str) -> bool:
        """Create immutable backup of file"""
        # In production, would use proper backup system
        logger.info(f"💾 Backup created for {filepath}")
        return True
    
    def get_inventory(self) -> List[Dict[str, Any]]:
        """Get data inventory"""
        return [
            {
                "filepath": filepath,
                "classification": data["classification"],
                "confidence": data["confidence"],
                "encrypted": data["encrypted"],
                "classified_at": data["classified_at"]
            }
            for filepath, data in self.data_inventory.items()
        ]
    
    def get_access_log(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Get access log"""
        events = self.access_events[-limit:]
        return [
            {
                "id": e.id,
                "timestamp": e.timestamp.isoformat(),
                "user": e.user,
                "resource": e.resource,
                "action": e.action,
                "classification": e.classification,
                "approved": e.approved
            }
            for e in events
        ]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get data vault statistics"""
        return {
            "total_files": self.stats["total_files"],
            "classified_files": self.stats["classified_files"],
            "encrypted_files": self.stats["encrypted_files"],
            "access_events": self.stats["access_events"],
            "dlp_alerts": self.stats["dlp_alerts"],
            "canary_triggers": self.stats["canary_triggers"],
            "canary_count": len(self.canary_files)
        }
