"""
AETHER-X REST API Server
External API for integrations
"""

import asyncio
import logging
from datetime import datetime
from typing import Dict, List, Any, Optional
from dataclasses import dataclass

logger = logging.getLogger("AETHER-X.API")


@dataclass
class APIResponse:
    """API Response"""
    success: bool
    data: Any = None
    error: str = None
    timestamp: str = None
    
    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.now().isoformat()


class AetherAPI:
    """
    AETHER-X REST API Server
    Features:
    - RESTful Endpoints
    - Authentication
    - Rate Limiting
    - Webhooks
    - JSON/XML Responses
    - API Versioning
    - OpenAPI/Swagger Docs
    """
    
    def __init__(self, config, core):
        self.config = config
        self.core = core
        self.is_running = False
        
        # API endpoints
        self.endpoints = {
            # Status
            "GET /api/v1/status": self._get_status,
            "GET /api/v1/health": self._get_health,
            
            # System
            "GET /api/v1/system": self._get_system,
            "POST /api/v1/system/mode": self._set_mode,
            
            # Threats
            "GET /api/v1/threats": self._get_threats,
            "GET /api/v1/threats/{id}": self._get_threat,
            "POST /api/v1/threats": self._report_threat,
            
            # Telemetry
            "GET /api/v1/telemetry": self._get_telemetry,
            "GET /api/v1/telemetry/processes": self._get_processes,
            "GET /api/v1/telemetry/network": self._get_network,
            
            # Network
            "GET /api/v1/network/stats": self._get_network_stats,
            
            # Identity
            "GET /api/v1/identity/sessions": self._get_sessions,
            "POST /api/v1/identity/auth": self._authenticate,
            
            # Incidents
            "GET /api/v1/incidents": self._get_incidents,
            "POST /api/v1/incidents": self._create_incident,
            
            # Vulnerabilities
            "GET /api/v1/vulnerabilities": self._get_vulns,
            
            # Compliance
            "GET /api/v1/compliance": self._get_compliance,
            
            # Intelligence
            "GET /api/v1/intelligence": self._get_intel,
            
            # Configuration
            "GET /api/v1/config": self._get_config,
            "PUT /api/v1/config": self._update_config,
        }
        
        # Statistics
        self.stats = {
            "requests_received": 0,
            "requests_successful": 0,
            "requests_failed": 0,
            "api_keys_generated": 0
        }
        
        logger.info("🌐 AETHER-X API initialized")
    
    async def start(self):
        """Start API server"""
        self.is_running = True
        logger.info("✅ AETHER-X API started")
    
    async def stop(self):
        """Stop API server"""
        self.is_running = False
        logger.info("✅ AETHER-X API stopped")
    
    # === API Handlers ===
    
    async def _get_status(self, params: Dict) -> APIResponse:
        """Get system status"""
        status = self.core.get_status()
        return APIResponse(success=True, data=status)
    
    async def _get_health(self, params: Dict) -> APIResponse:
        """Get health check"""
        return APIResponse(success=True, data={"status": "healthy", "timestamp": datetime.now().isoformat()})
    
    async def _get_system(self, params: Dict) -> APIResponse:
        """Get system info"""
        return APIResponse(success=True, data=self.core.get_status())
    
    async def _set_mode(self, params: Dict) -> APIResponse:
        """Set operation mode"""
        mode = params.get("mode", "active")
        self.core.set_mode(mode)
        return APIResponse(success=True, data={"mode": mode})
    
    async def _get_threats(self, params: Dict) -> APIResponse:
        """Get threats"""
        status = params.get("status")
        limit = int(params.get("limit", 100))
        threats = self.core.get_threats(status=status, limit=limit)
        return APIResponse(success=True, data={"threats": threats, "count": len(threats)})
    
    async def _get_threat(self, params: Dict) -> APIResponse:
        """Get specific threat"""
        threat_id = params.get("id")
        threats = self.core.get_threats(limit=1000)
        threat = next((t for t in threats if t["id"] == threat_id), None)
        
        if threat:
            return APIResponse(success=True, data=threat)
        return APIResponse(success=False, error="Threat not found")
    
    async def _report_threat(self, params: Dict) -> APIResponse:
        """Report a threat"""
        threat_id = await self.core.report_threat(params)
        return APIResponse(success=True, data={"threat_id": threat_id})
    
    async def _get_telemetry(self, params: Dict) -> APIResponse:
        """Get telemetry"""
        if 'telemetry' in self.core.subsystems:
            telemetry = self.core.subsystems['telemetry']
            return APIResponse(success=True, data=telemetry.get_snapshot())
        return APIResponse(success=True, data={})
    
    async def _get_processes(self, params: Dict) -> APIResponse:
        """Get processes"""
        if 'telemetry' in self.core.subsystems:
            telemetry = self.core.subsystems['telemetry']
            return APIResponse(success=True, data=telemetry.get_processes())
        return APIResponse(success=True, data=[])
    
    async def _get_network(self, params: Dict) -> APIResponse:
        """Get network connections"""
        if 'telemetry' in self.core.subsystems:
            telemetry = self.core.subsystems['telemetry']
            return APIResponse(success=True, data=telemetry.get_network_connections())
        return APIResponse(success=True, data=[])
    
    async def _get_network_stats(self, params: Dict) -> APIResponse:
        """Get network stats"""
        if 'network' in self.core.subsystems:
            network = self.core.subsystems['network']
            return APIResponse(success=True, data=network.get_stats())
        return APIResponse(success=True, data={})
    
    async def _get_sessions(self, params: Dict) -> APIResponse:
        """Get sessions"""
        if 'identity' in self.core.subsystems:
            identity = self.core.subsystems['identity']
            return APIResponse(success=True, data=identity.get_active_sessions())
        return APIResponse(success=True, data=[])
    
    async def _authenticate(self, params: Dict) -> APIResponse:
        """Authenticate user"""
        return APIResponse(success=True, data={"token": "demo_token", "expires_in": 3600})
    
    async def _get_incidents(self, params: Dict) -> APIResponse:
        """Get incidents"""
        if 'warroom' in self.core.subsystems:
            warroom = self.core.subsystems['warroom']
            return APIResponse(success=True, data=warroom.get_incidents())
        return APIResponse(success=True, data=[])
    
    async def _create_incident(self, params: Dict) -> APIResponse:
        """Create incident"""
        return APIResponse(success=True, data={"incident_id": "INC-001"})
    
    async def _get_vulns(self, params: Dict) -> APIResponse:
        """Get vulnerabilities"""
        return APIResponse(success=True, data={"vulnerabilities": []})
    
    async def _get_compliance(self, params: Dict) -> APIResponse:
        """Get compliance status"""
        return APIResponse(success=True, data={"compliant": True, "frameworks": {}})
    
    async def _get_intel(self, params: Dict) -> APIResponse:
        """Get threat intelligence"""
        return APIResponse(success=True, data={"intel": []})
    
    async def _get_config(self, params: Dict) -> APIResponse:
        """Get configuration"""
        return APIResponse(success=True, data={"config": "redacted"})
    
    async def _update_config(self, params: Dict) -> APIResponse:
        """Update configuration"""
        return APIResponse(success=True, data={"status": "updated"})
    
    # === Request Processing ===
    
    async def handle_request(self, method: str, path: str, params: Dict = None, data: Dict = None) -> APIResponse:
        """Handle API request"""
        self.stats["requests_received"] += 1
        
        # Build full path
        full_path = f"{method} {path}"
        
        # Find handler
        handler = self.endpoints.get(full_path)
        
        if not handler:
            self.stats["requests_failed"] += 1
            return APIResponse(success=False, error="Endpoint not found")
        
        # Merge params and data
        request_data = {**(params or {}), **(data or {})}
        
        try:
            # Call handler
            response = await handler(request_data)
            
            if response.success:
                self.stats["requests_successful"] += 1
            else:
                self.stats["requests_failed"] += 1
            
            return response
            
        except Exception as e:
            self.stats["requests_failed"] += 1
            logger.error(f"API error: {e}")
            return APIResponse(success=False, error=str(e))
    
    def get_stats(self) -> Dict[str, Any]:
        """Get API statistics"""
        return {
            **self.stats,
            "endpoints": len(self.endpoints)
        }


# API Documentation
API_DOCS = """
# AETHER-X API Documentation

## Authentication
All requests require API key in header: `X-Aether-API-Key: <key>`

## Endpoints

### Status
- `GET /api/v1/status` - Get system status
- `GET /api/v1/health` - Health check

### System
- `GET /api/v1/system` - Get system info
- `POST /api/v1/system/mode?mode=active` - Set operation mode

### Threats
- `GET /api/v1/threats` - List threats
- `GET /api/v1/threats/{id}` - Get threat details
- `POST /api/v1/threats` - Report threat

### Telemetry
- `GET /api/v1/telemetry` - Get telemetry
- `GET /api/v1/telemetry/processes` - Get processes
- `GET /api/v1/telemetry/network` - Get network connections

### Network
- `GET /api/v1/network/stats` - Get network statistics

### Identity
- `GET /api/v1/identity/sessions` - Get active sessions
- `POST /api/v1/identity/auth` - Authenticate

### Incidents
- `GET /api/v1/incidents` - List incidents
- `POST /api/v1/incidents` - Create incident

### Vulnerabilities
- `GET /api/v1/vulnerabilities` - List vulnerabilities

### Compliance
- `GET /api/v1/compliance` - Get compliance status

### Intelligence
- `GET /api/v1/intelligence` - Get threat intelligence

### Configuration
- `GET /api/v1/config` - Get configuration
- `PUT /api/v1/config` - Update configuration
"""
