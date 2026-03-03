"""
AETHER-X Application Shield
Code-level security and WAF
Part of Phase 5: Application Shield
"""

import re
import time
import asyncio
import logging
from datetime import datetime
from typing import Dict, List, Any, Optional, Set
from dataclasses import dataclass, field
from collections import defaultdict

logger = logging.getLogger("AETHER-X.ApplicationShield")


@dataclass
class RequestInfo:
    """HTTP Request information"""
    method: str
    path: str
    headers: Dict[str, str]
    body: str
    client_ip: str
    timestamp: datetime


@dataclass
class SecurityEvent:
    """Security event"""
    id: str
    timestamp: datetime
    event_type: str
    severity: str  # low, medium, high, critical
    description: str
    details: Dict[str, Any]
    blocked: bool = False


class ApplicationShield:
    """
    Application Shield - WAF and RASP
    Part of Phase 5: Application Shield
    """
    
    def __init__(self, config):
        self.config = config
        self.is_running = False
        
        # Attack patterns
        self.attack_patterns = self._load_attack_patterns()
        
        # Request tracking
        self.requests: List[RequestInfo] = []
        self.blocked_requests: List[Dict[str, Any]] = []
        
        # Statistics
        self.stats = {
            "total_requests": 0,
            "blocked_requests": 0,
            "sqli_attempts": 0,
            "xss_attempts": 0,
            "cmd_injection_attempts": 0,
            "path_traversal_attempts": 0
        }
        
        # Rate limiting
        self.rate_limits: Dict[str, List[float]] = defaultdict(list)
        self.rate_limit_requests = config.phase5.api_rate_limit
        self.rate_limit_window = 60  # seconds
        
        # API endpoints
        self.endpoints: Dict[str, Dict[str, Any]] = {}
        
        logger.info("🛡️ Application Shield initialized")
    
    def _load_attack_patterns(self) -> Dict[str, List[re.Pattern]]:
        """Load attack detection patterns"""
        patterns = {
            "sqli": [
                re.compile(r"(\b(SELECT|INSERT|UPDATE|DELETE|DROP|UNION|ALTER|CREATE|TRUNCATE)\b)", re.I),
                re.compile(r"(--|\#|\/\*|\*\/)"),
                re.compile(r"(\bOR\b.*=.*\bOR\b)", re.I),
                re.compile(r"(\bAND\b.*=.*\bAND\b)", re.I),
                re.compile(r"('|(\\'))"),
                re.compile(r"(EXEC(\s|\+)+(S|X)P\w+)", re.I),
            ],
            "xss": [
                re.compile(r"(<script[^>]*>.*?</script>)", re.I | re.S),
                re.compile(r"(javascript:)", re.I),
                re.compile(r"(<img[^>]+onerror=)", re.I),
                re.compile(r"(<iframe[^>]*>)", re.I),
                re.compile(r"(on\w+\s*=)", re.I),
                re.compile(r"(<svg[^>]*onload=)", re.I),
            ],
            "cmd_injection": [
                re.compile(r"(\||\;|\`|\$|\&|\n|\r)"),
                re.compile(r"(cat\s+/etc/passwd)", re.I),
                re.compile(r"(ls\s+-la)", re.I),
                re.compile(r"(wget|curl)\s+", re.I),
                re.compile(r"(nc\s+-e|/dev/tcp)", re.I),
            ],
            "path_traversal": [
                re.compile(r"(\.\.[\/\\])+"),
                re.compile(r"(%2e%2e)", re.I),
                re.compile(r"(\/etc\/passwd)", re.I),
                re.compile(r"(\/etc\/shadow)", re.I),
                re.compile(r"(c:\\windows)", re.I),
            ],
            "ldap": [
                re.compile(r"(\*\))", re.I),
                re.compile(r"\(\|", re.I),
                re.compile(r"(\(\w+=)", re.I),
            ],
            "xml": [
                re.compile(r"(<!DOCTYPE)", re.I),
                re.compile(r"(<!ENTITY)", re.I),
                re.compile(r"(SYSTEM\s+[\"'])", re.I),
            ]
        }
        return patterns
    
    async def start(self):
        """Start the application shield"""
        self.is_running = True
        logger.info("✅ Application Shield started")
    
    async def stop(self):
        """Stop the application shield"""
        self.is_running = False
        logger.info("✅ Application Shield stopped")
    
    async def inspect_request(self, request: RequestInfo) -> Dict[str, Any]:
        """Inspect an HTTP request for attacks"""
        self.stats["total_requests"] += 1
        
        result = {
            "allowed": True,
            "threats": [],
            "severity": "none",
            "blocked": False
        }
        
        # Check rate limit
        if not self._check_rate_limit(request.client_ip):
            result["allowed"] = False
            result["threats"].append("Rate limit exceeded")
            result["severity"] = "high"
            result["blocked"] = True
            self.stats["blocked_requests"] += 1
            return result
        
        # Check each attack category
        combined_input = f"{request.path} {request.body}"
        
        for attack_type, patterns in self.attack_patterns.items():
            for pattern in patterns:
                if pattern.search(combined_input):
                    result["threats"].append(attack_type)
                    
                    if attack_type == "sqli":
                        self.stats["sqli_attempts"] += 1
                    elif attack_type == "xss":
                        self.stats["xss_attempts"] += 1
                    elif attack_type == "cmd_injection":
                        self.stats["cmd_injection_attempts"] += 1
                    elif attack_type == "path_traversal":
                        self.stats["path_traversal_attempts"] += 1
        
        # Determine severity
        if result["threats"]:
            threat_count = len(result["threats"])
            if "cmd_injection" in result["threats"]:
                result["severity"] = "critical"
            elif "sqli" in result["threats"]:
                result["severity"] = "high"
            elif "xss" in result["threats"]:
                result["severity"] = "high"
            elif "path_traversal" in result["threats"]:
                result["severity"] = "medium"
            else:
                result["severity"] = "medium"
            
            # Block if configured
            if self.config.phase5.waf_mode == "BLOCK":
                result["allowed"] = False
                result["blocked"] = True
                self.stats["blocked_requests"] += 1
                
                self.blocked_requests.append({
                    "timestamp": datetime.now().isoformat(),
                    "client_ip": request.client_ip,
                    "path": request.path,
                    "method": request.method,
                    "threats": result["threats"],
                    "severity": result["severity"]
                })
        
        return result
    
    def _check_rate_limit(self, client_ip: str) -> bool:
        """Check if client is within rate limit"""
        now = time.time()
        
        # Clean old entries
        self.rate_limits[client_ip] = [
            t for t in self.rate_limits[client_ip]
            if now - t < self.rate_limit_window
        ]
        
        # Check limit
        if len(self.rate_limits[client_ip]) >= self.rate_limit_requests:
            return False
        
        # Add current request
        self.rate_limits[client_ip].append(now)
        return True
    
    def register_endpoint(self, path: str, methods: List[str], rate_limit: int = None):
        """Register an API endpoint"""
        self.endpoints[path] = {
            "methods": methods,
            "rate_limit": rate_limit or self.rate_limit_requests,
            "registered_at": datetime.now().isoformat()
        }
    
    def scan_file(self, filepath: str) -> Dict[str, Any]:
        """Scan a file for suspicious content"""
        result = {
            "suspicious": False,
            "findings": []
        }
        
        try:
            with open(filepath, 'r', errors='ignore') as f:
                content = f.read()
                
                # Check for secrets
                secret_patterns = [
                    (r"(api[_-]?key['\"]?\s*[:=]\s*['\"]?[\w-]{20,})", "API Key"),
                    (r"(password['\"]?\s*[:=]\s*['\"]?[\w!@#$%^&*]{8,})", "Password"),
                    (r"(secret['\"]?\s*[:=]\s*['\"]?[\w-]{20,})", "Secret"),
                    (r"(private[_-]?key['\"]?\s*[:=]\s*['\"]?-----BEGIN)", "Private Key"),
                    (r"(token['\"]?\s*[:=]\s*['\"]?[\w-]{20,})", "Token"),
                ]
                
                for pattern, name in secret_patterns:
                    if re.search(pattern, content, re.I):
                        result["suspicious"] = True
                        result["findings"].append(f"Potential {name} detected")
                        
        except Exception as e:
            logger.error(f"Error scanning file {filepath}: {e}")
        
        return result
    
    def get_stats(self) -> Dict[str, Any]:
        """Get application shield statistics"""
        return {
            "total_requests": self.stats["total_requests"],
            "blocked_requests": self.stats["blocked_requests"],
            "sqli_attempts": self.stats["sqli_attempts"],
            "xss_attempts": self.stats["xss_attempts"],
            "cmd_injection_attempts": self.stats["cmd_injection_attempts"],
            "path_traversal_attempts": self.stats["path_traversal_attempts"],
            "blocked_recent": self.blocked_requests[-10:]
        }
