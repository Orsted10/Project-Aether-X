"""
AETHER-X War Room Server
Human Command & Control Interface
Part of Phase 16: War Room
"""

import os
import asyncio
import logging
import json
import time
import uuid
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional, Set
from flask import Flask, jsonify, request, render_template, Response
from flask_socketio import SocketIO, emit, join_room, leave_room
from threading import Thread, Lock
from functools import wraps
import hashlib
from collections import defaultdict, deque
from dataclasses import dataclass, asdict
from enum import Enum

logger = logging.getLogger("AETHER-X.WarRoom")

class AlertSeverity(Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

@dataclass
class SecurityEvent:
    id: str
    timestamp: float
    event_type: str
    severity: AlertSeverity
    source_ip: str
    target: str
    description: str
    metadata: Dict[str, Any]

@dataclass
class UserSession:
    session_id: str
    user_id: str
    ip_address: str
    user_agent: str
    start_time: float
    last_activity: float
    page_views: int
    events_triggered: int

class RealTimeAnalytics:
    def __init__(self, window_size: int = 300):  # 5 minutes
        self.window_size = window_size
        self.events = deque()
        self.metrics = defaultdict(lambda: defaultdict(int))
        self.alerts = deque()
        self._lock = Lock()
        
    def add_event(self, event: SecurityEvent):
        with self._lock:
            now = time.time()
            event.timestamp = now
            self.events.append(event)
            
            # Update metrics
            self.metrics[event.event_type][event.severity.value] += 1
            self.metrics['total']['all'] += 1
            
            # Clean old events
            cutoff = now - self.window_size
            while self.events and self.events[0].timestamp < cutoff:
                old_event = self.events.popleft()
                self.metrics[old_event.event_type][old_event.severity.value] -= 1
                self.metrics['total']['all'] -= 1
            
            # Check for alert conditions
            self._check_alert_conditions(event)
    
    def _check_alert_conditions(self, event: SecurityEvent):
        """Check if event should trigger alerts"""
        # High rate of same event type
        recent_count = sum(1 for e in self.events 
                         if e.event_type == event.event_type 
                         and e.timestamp > time.time() - 60)  # Last minute
        
        if recent_count > 10:  # More than 10 similar events in 1 minute
            self._create_alert(f"High rate of {event.event_type}", AlertSeverity.HIGH)
        
        # Critical severity events
        if event.severity == AlertSeverity.CRITICAL:
            self._create_alert(f"Critical security event: {event.description}", AlertSeverity.CRITICAL)
    
    def _create_alert(self, message: str, severity: AlertSeverity):
        alert = {
            'id': str(uuid.uuid4()),
            'timestamp': time.time(),
            'message': message,
            'severity': severity.value,
            'acknowledged': False
        }
        self.alerts.append(alert)
        
        # Keep only last 100 alerts
        if len(self.alerts) > 100:
            self.alerts.popleft()
    
    def get_metrics(self) -> Dict[str, Any]:
        with self._lock:
            return {
                'current_window_events': len(self.events),
                'total_events': self.metrics['total']['all'],
                'event_types': dict(self.metrics),
                'recent_alerts': len([a for a in self.alerts if not a['acknowledged']]),
                'active_alerts': [asdict(a) for a in self.alerts if not a['acknowledged']][-10:]  # Last 10
            }

class AdvancedRateLimiter:
    def __init__(self):
        self.limits = {
            'global': {'requests': 1000, 'window': 3600},  # 1000 requests per hour globally
            'per_ip': {'requests': 100, 'window': 60},     # 100 requests per minute per IP
            'per_user': {'requests': 200, 'window': 300}   # 200 requests per 5 minutes per user
        }
        self.trackers = {
            'global': deque(),
            'per_ip': defaultdict(deque),
            'per_user': defaultdict(deque)
        }
    
    def is_allowed(self, ip: str, user_id: str = None) -> tuple[bool, str]:
        now = time.time()
        
        # Check global limit
        if not self._check_limit('global', None, now):
            return False, "Global rate limit exceeded"
        
        # Check per-IP limit
        if not self._check_limit('per_ip', ip, now):
            return False, "IP rate limit exceeded"
        
        # Check per-user limit
        if user_id and not self._check_limit('per_user', user_id, now):
            return False, "User rate limit exceeded"
        
        return True, "Allowed"
    
    def _check_limit(self, limit_type: str, key: str, now: float) -> bool:
        limit_config = self.limits[limit_type]
        tracker = self.trackers[limit_type]
        
        if key is None:
            key = 'global'
        
        # Handle global tracker (deque) vs per-ip/per-user trackers (defaultdict)
        if limit_type == 'global':
            # Global tracker is a deque directly
            # Clean old entries
            cutoff = now - limit_config['window']
            while tracker and tracker[0] < cutoff:
                tracker.popleft()
            
            # Check current count
            current_count = len(tracker)
            return current_count < limit_config['requests']
        else:
            # Per-IP and per-user trackers are defaultdicts
            # Ensure key exists in tracker
            if key not in tracker:
                tracker[key] = deque()
            
            # Clean old entries
            cutoff = now - limit_config['window']
            while tracker[key] and tracker[key][0] < cutoff:
                tracker[key].popleft()
            
            # Check current count
            current_count = len(tracker[key])
            return current_count < limit_config['requests']
    
    def record_request(self, ip: str, user_id: str = None):
        now = time.time()
        self.trackers['global'].append(now)
        self.trackers['per_ip'][ip].append(now)
        if user_id:
            self.trackers['per_user'][user_id].append(now)


class WarRoomServer:
    """
    War Room - Command & Control Dashboard
    Part of Phase 16: War Room
    """
    
    def __init__(self, config, core):
        self.config = config
        self.core = core
        
        # Configuration
        self._enable_cors = os.getenv("AETHER_WARROOM_CORS", "true").lower() == "true"
        self._enable_realtime = os.getenv("AETHER_WARROOM_REALTIME", "true").lower() == "true"
        self._enable_analytics = os.getenv("AETHER_WARROOM_ANALYTICS", "true").lower() == "true"
        self._enable_sessions = os.getenv("AETHER_WARROOM_SESSIONS", "true").lower() == "true"
        self._session_timeout = int(os.getenv("AETHER_WARROOM_SESSION_TIMEOUT", "3600"))  # seconds
        
        # Advanced components
        if self._enable_analytics:
            self._analytics = RealTimeAnalytics(window_size=300)  # 5 minutes
        
        self._rate_limiter = AdvancedRateLimiter()
        self._user_sessions = {}  # session_id -> UserSession
        self._connected_clients = set()  # Connected WebSocket clients
        self._security_events = deque(maxlen=1000)  # Last 1000 security events
        
        self.app = Flask(__name__, 
                        template_folder='templates',
                        static_folder='static')
        self.app.config['SECRET_KEY'] = os.getenv('FLASK_SECRET_KEY', 'aether-default-secret')
        self.app.config['JSON_SORT_KEYS'] = False
        self.app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(seconds=self._session_timeout)
        
        self.socketio = SocketIO(self.app, cors_allowed_origins="*", 
                               async_mode='threading')
        self._api_token = os.getenv("AETHER_API_TOKEN", "")
        
        self.is_running = False
        self._setup_middleware()
        self._setup_routes()
        self._setup_websocket_handlers()
        
        logger.info("🎖️ War Room initialized with advanced analytics and real-time features")
    
    def _setup_middleware(self):
        """Setup Flask middleware"""
        
        @self.app.before_request
        def before_request():
            """Apply rate limiting and CORS"""
            if self._enable_cors:
                # Add CORS headers
                if request.method == 'OPTIONS':
                    response = Response()
                    response.headers['Access-Control-Allow-Origin'] = '*'
                    response.headers['Access-Control-Allow-Methods'] = 'GET, POST, PUT, DELETE, OPTIONS'
                    response.headers['Access-Control-Allow-Headers'] = 'Content-Type, Authorization, X-API-Token'
                    return response
            
            # Advanced rate limiting
            client_ip = request.environ.get('HTTP_X_FORWARDED_FOR', request.remote_addr)
            user_id = getattr(request, 'sid', None)
            
            is_allowed, reason = self._rate_limiter.is_allowed(client_ip, user_id)
            if not is_allowed:
                logger.warning(f"Rate limit exceeded for {client_ip}: {reason}")
                return jsonify({
                    "error": "rate_limit_exceeded",
                    "message": reason,
                    "retry_after": 60
                }), 429
            
            # Record request
            self._rate_limiter.record_request(client_ip, user_id)
        
        @self.app.after_request
        def after_request(response):
            """Add security headers"""
            response.headers['X-Content-Type-Options'] = 'nosniff'
            response.headers['X-Frame-Options'] = 'DENY'
            response.headers['X-XSS-Protection'] = '1; mode=block'
            if self._enable_cors:
                response.headers['Access-Control-Allow-Origin'] = '*'
            return response

    def _setup_websocket_handlers(self):
        """Setup WebSocket event handlers"""
        
        @self.socketio.on('connect')
        def handle_connect():
            client_id = str(uuid.uuid4())
            self._connected_clients.add(client_id)
            
            # Create session
            session_data = UserSession(
                session_id=client_id,
                user_id=request.remote_addr,
                ip_address=request.remote_addr,
                user_agent=request.headers.get('User-Agent', 'Unknown'),
                start_time=time.time(),
                last_activity=time.time(),
                page_views=0,
                events_triggered=0
            )
            self._user_sessions[client_id] = session_data
            
            emit('connected', {
                'session_id': client_id,
                'timestamp': time.time()
            })
            
            # Send real-time analytics
            if self._enable_analytics:
                emit('analytics_update', self._analytics.get_metrics())
            
            logger.info(f"WebSocket client connected: {client_id}")
        
        @self.socketio.on('disconnect')
        def handle_disconnect():
            # Remove from connected clients
            client_id = getattr(request, 'sid', None)
            if client_id in self._connected_clients:
                self._connected_clients.remove(client_id)
            
            # Clean up session
            if client_id in self._user_sessions:
                del self._user_sessions[client_id]
            
            logger.info(f"WebSocket client disconnected: {client_id}")
        
        @self.socketio.on('subscribe_events')
        def handle_subscribe_events(data):
            """Subscribe to real-time security events"""
            client_id = getattr(request, 'sid', None)
            if client_id:
                join_room(f"events_{client_id}")
                emit('subscribed', {'room': f'events_{client_id}'})
        
        @self.socketio.on('acknowledge_alert')
        def handle_acknowledge_alert(data):
            """Acknowledge security alert"""
            alert_id = data.get('alert_id')
            if alert_id and self._enable_analytics:
                # Mark alert as acknowledged
                for alert in self._analytics.alerts:
                    if alert['id'] == alert_id:
                        alert['acknowledged'] = True
                        break
                
                emit('alert_acknowledged', {'alert_id': alert_id})
                logger.info(f"Alert acknowledged: {alert_id}")

    def _add_security_event(self, event_type: str, severity: AlertSeverity, 
                          source_ip: str, target: str, description: str, 
                          metadata: Dict[str, Any] = None):
        """Add security event to tracking"""
        event = SecurityEvent(
            id=str(uuid.uuid4()),
            timestamp=time.time(),
            event_type=event_type,
            severity=severity,
            source_ip=source_ip,
            target=target,
            description=description,
            metadata=metadata or {}
        )
        
        self._security_events.append(event)
        
        # Add to analytics
        if self._enable_analytics:
            self._analytics.add_event(event)
        
        # Broadcast to connected clients
        if self._enable_realtime and self._connected_clients:
            self.socketio.emit('security_event', asdict(event))
        
        logger.warning(f"Security event: {event_type} - {description}")

    def _get_client_session(self) -> Optional[UserSession]:
        """Get current client session"""
        client_id = getattr(request, 'sid', None)
        return self._user_sessions.get(client_id)

    def _update_session_activity(self):
        """Update current session activity"""
        session = self._get_client_session()
        if session:
            session.last_activity = time.time()
            session.page_views += 1

    def _setup_routes(self):
        """Setup Flask routes"""
        
        @self.app.route('/')
        def index():
            """Main dashboard"""
            self._update_session_activity()
            return render_template('index.html')
        
        @self.app.route('/api/analytics')
        def api_analytics():
            """Get real-time analytics"""
            if not self._enable_analytics:
                return jsonify({
                    "success": False,
                    "error": "analytics_disabled",
                    "message": "Analytics are disabled"
                }), 404
            
            try:
                analytics_data = self._analytics.get_metrics()
                return jsonify({
                    "success": True,
                    "data": analytics_data,
                    "timestamp": datetime.now().isoformat()
                })
            except Exception as e:
                logger.error(f"Error getting analytics: {e}")
                return jsonify({
                    "success": False,
                    "error": "internal_error",
                    "message": "Failed to retrieve analytics"
                }), 500
        
        @self.app.route('/api/security-events')
        def api_security_events():
            """Get recent security events"""
            try:
                limit = min(int(request.args.get('limit', 100)), 1000)  # Max 1000 events
                severity = request.args.get('severity')
                event_type = request.args.get('type')
                
                events = list(self._security_events)
                
                # Filter events
                if severity:
                    events = [e for e in events if e.severity.value == severity]
                if event_type:
                    events = [e for e in events if e.event_type == event_type]
                
                # Sort by timestamp (newest first) and limit
                events.sort(key=lambda x: x.timestamp, reverse=True)
                events = events[:limit]
                
                return jsonify({
                    "success": True,
                    "data": [asdict(e) for e in events],
                    "count": len(events),
                    "timestamp": datetime.now().isoformat()
                })
            except Exception as e:
                logger.error(f"Error getting security events: {e}")
                return jsonify({
                    "success": False,
                    "error": "internal_error",
                    "message": "Failed to retrieve security events"
                }), 500
        
        @self.app.route('/api/sessions')
        def api_sessions():
            """Get active user sessions"""
            if not self._enable_sessions:
                return jsonify({
                    "success": False,
                    "error": "sessions_disabled",
                    "message": "Session tracking is disabled"
                }), 404
            
            try:
                sessions_data = []
                now = time.time()
                
                for session_id, session in self._user_sessions.items():
                    session_info = asdict(session)
                    session_info['duration'] = now - session.start_time
                    session_info['idle_time'] = now - session.last_activity
                    session_info['is_active'] = session_info['idle_time'] < 300  # Active if less than 5 minutes idle
                    sessions_data.append(session_info)
                
                return jsonify({
                    "success": True,
                    "data": sessions_data,
                    "count": len(sessions_data),
                    "timestamp": datetime.now().isoformat()
                })
            except Exception as e:
                logger.error(f"Error getting sessions: {e}")
                return jsonify({
                    "success": False,
                    "error": "internal_error",
                    "message": "Failed to retrieve sessions"
                }), 500
        
        @self.app.route('/api/alerts', methods=['GET', 'POST'])
        def api_alerts():
            """Get or acknowledge alerts"""
            if not self._enable_analytics:
                return jsonify({
                    "success": False,
                    "error": "analytics_disabled",
                    "message": "Analytics are disabled"
                }), 404
            
            if request.method == 'GET':
                try:
                    limit = min(int(request.args.get('limit', 50)), 100)
                    acknowledged = request.args.get('acknowledged', 'false').lower() == 'true'
                    
                    alerts = list(self._analytics.alerts)
                    if not acknowledged:
                        alerts = [a for a in alerts if not a['acknowledged']]
                    
                    alerts.sort(key=lambda x: x['timestamp'], reverse=True)
                    alerts = alerts[:limit]
                    
                    return jsonify({
                        "success": True,
                        "data": alerts,
                        "count": len(alerts),
                        "timestamp": datetime.now().isoformat()
                    })
                except Exception as e:
                    logger.error(f"Error getting alerts: {e}")
                    return jsonify({
                        "success": False,
                        "error": "internal_error",
                        "message": "Failed to retrieve alerts"
                    }), 500
            
            elif request.method == 'POST':
                try:
                    data = request.json or {}
                    alert_id = data.get('alert_id')
                    
                    if not alert_id:
                        return jsonify({
                            "success": False,
                            "error": "missing_alert_id",
                            "message": "Alert ID is required"
                        }), 400
                    
                    # Acknowledge alert
                    for alert in self._analytics.alerts:
                        if alert['id'] == alert_id:
                            alert['acknowledged'] = True
                            break
                    
                    # Broadcast to connected clients
                    if self._enable_realtime:
                        self.socketio.emit('alert_acknowledged', {'alert_id': alert_id})
                    
                    return jsonify({
                        "success": True,
                        "message": f"Alert {alert_id} acknowledged"
                    })
                except Exception as e:
                    logger.error(f"Error acknowledging alert: {e}")
                    return jsonify({
                        "success": False,
                        "error": "internal_error",
                        "message": "Failed to acknowledge alert"
                    }), 500
        
        @self.app.route('/api/system/health')
        def api_system_health():
            """Get comprehensive system health"""
            try:
                health_data = {
                    'status': 'healthy',
                    'timestamp': datetime.now().isoformat(),
                    'uptime': time.time() - getattr(self, '_start_time', time.time()),
                    'components': {
                        'warroom': {
                            'status': 'healthy',
                            'connected_clients': len(self._connected_clients),
                            'active_sessions': len(self._user_sessions),
                            'features': {
                                'cors_enabled': self._enable_cors,
                                'realtime_enabled': self._enable_realtime,
                                'analytics_enabled': self._enable_analytics,
                                'sessions_enabled': self._enable_sessions
                            }
                        },
                        'analytics': {
                            'status': 'healthy' if self._enable_analytics else 'disabled',
                            'events_tracked': len(self._security_events),
                            'alerts_active': len([a for a in self._analytics.alerts if not a['acknowledged']]) if self._enable_analytics else 0
                        } if self._enable_analytics else None
                    },
                    'metrics': {
                        'total_requests': getattr(self, '_total_requests', 0),
                        'security_events': len(self._security_events),
                        'connected_clients': len(self._connected_clients)
                    }
                }
                
                # Determine overall status
                critical_issues = []
                if len(self._connected_clients) > 1000:
                    critical_issues.append("High number of connected clients")
                
                if critical_issues:
                    health_data['status'] = 'degraded'
                    health_data['issues'] = critical_issues
                
                return jsonify({
                    "success": True,
                    "data": health_data
                })
            except Exception as e:
                logger.error(f"Error getting system health: {e}")
                return jsonify({
                    "success": False,
                    "error": "internal_error",
                    "message": "Failed to retrieve system health"
                }), 500
        
        @self.app.route('/api/status')
        def api_status():
            """Get system status"""
            try:
                status = self.core.get_status()
                return jsonify({
                    "success": True,
                    "data": status,
                    "timestamp": datetime.now().isoformat()
                })
            except Exception as e:
                logger.error(f"Error getting status: {e}")
                return jsonify({
                    "success": False,
                    "error": "internal_error",
                    "message": "Failed to retrieve system status"
                }), 500
        
        @self.app.route('/api/metrics')
        def api_metrics():
            """Get system metrics"""
            try:
                if not self._enable_metrics:
                    return jsonify({
                        "success": False,
                        "error": "metrics_disabled",
                        "message": "Metrics collection is disabled"
                    }), 404
                
                metrics = self._get_metrics()
                return jsonify({
                    "success": True,
                    "data": metrics,
                    "timestamp": datetime.now().isoformat()
                })
            except Exception as e:
                logger.error(f"Error getting metrics: {e}")
                return jsonify({
                    "success": False,
                    "error": "internal_error",
                    "message": "Failed to retrieve metrics"
                }), 500
        
        @self.app.route('/api/threats')
        def api_threats():
            """Get threats with validation"""
            try:
                status = request.args.get('status')
                limit = request.args.get('limit', '100')
                
                # Validate limit
                try:
                    limit = int(limit)
                    if limit < 1 or limit > 1000:
                        return jsonify({
                            "success": False,
                            "error": "invalid_limit",
                            "message": "Limit must be between 1 and 1000"
                        }), 400
                except ValueError:
                    return jsonify({
                        "success": False,
                        "error": "invalid_limit",
                        "message": "Limit must be a valid integer"
                    }), 400
                
                # Validate status
                valid_statuses = ['active', 'resolved', 'investigating', 'all']
                if status and status not in valid_statuses:
                    return jsonify({
                        "success": False,
                        "error": "invalid_status",
                        "message": f"Status must be one of: {', '.join(valid_statuses)}"
                    }), 400
                
                threats = self.core.get_threats(status, limit)
                return jsonify({
                    "success": True,
                    "data": threats,
                    "count": len(threats),
                    "timestamp": datetime.now().isoformat()
                })
            except Exception as e:
                logger.error(f"Error getting threats: {e}")
                return jsonify({
                    "success": False,
                    "error": "internal_error",
                    "message": "Failed to retrieve threats"
                }), 500
        
        @self.app.route('/api/telemetry')
        def api_telemetry():
            """Get telemetry data"""
            if 'telemetry' in self.core.subsystems:
                return jsonify(self.core.subsystems['telemetry'].get_snapshot())
            return jsonify({})
        
        @self.app.route('/api/network')
        def api_network():
            """Get network stats"""
            if 'network' in self.core.subsystems:
                return jsonify(self.core.subsystems['network'].get_stats())
            return jsonify({})
        
        @self.app.route('/api/network/alerts/summary')
        def api_network_alerts_summary():
            if 'network' in self.core.subsystems:
                return jsonify(self.core.subsystems['network'].get_recent_summaries(10))
            return jsonify([])
        
        @self.app.route('/api/network/policies')
        def api_network_policies():
            if 'network' in self.core.subsystems:
                return jsonify(self.core.subsystems['network'].get_policy_stats())
            return jsonify({"hits": {}})
        
        @self.app.route('/api/network/blocks/expiring')
        def api_network_blocks_expiring():
            if 'network' in self.core.subsystems:
                return jsonify(self.core.subsystems['network'].get_expiring_blocks(50))
            return jsonify([])

        @self.app.route('/api/network/iocs')
        def api_network_iocs():
            if 'network' in self.core.subsystems:
                return jsonify(self.core.subsystems['network'].get_ioc_overview(200))
            return jsonify({"count": 0, "sample": []})

        @self.app.route('/api/network/policies/dynamic')
        def api_network_dynamic_policies():
            """Get dynamic IOC policies"""
            if 'network' in self.core.subsystems:
                return jsonify(self.core.subsystems['network'].get_dynamic_policies())
            return jsonify([])

        @self.app.route('/api/network/ioc-block-toggle', methods=['POST'])
        def api_network_ioc_block_toggle():
            """Toggle IOC block enabled status"""
            if not self._authorize(request):
                return jsonify({"success": False, "error": "unauthorized"}), 401
            if 'network' in self.core.subsystems:
                data = request.json or {}
                enabled = data.get('enabled')
                if enabled is not None:
                    result = self.core.subsystems['network'].set_ioc_block_enabled(enabled)
                    return jsonify({"success": True, "ioc_block_enabled": result})
                return jsonify({"success": False, "error": "missing enabled parameter"})
            return jsonify({"success": False, "error": "network subsystem not available"})

        @self.app.route('/api/jwks')
        def api_jwks():
            try:
                from aether_core.security import rbac
                return jsonify(rbac.jwks())
            except Exception:
                return jsonify({"keys": []})

        @self.app.route('/metrics')
        def metrics():
            if 'network' in self.core.subsystems:
                text = self.core.subsystems['network'].get_prom_stats()
                return self.app.response_class(text, mimetype="text/plain")
            return self.app.response_class("", mimetype="text/plain")
        
        @self.app.route('/api/hosts')
        def api_hosts():
            """Get host guardian data"""
            if 'host' in self.core.subsystems:
                return jsonify({
                    "status": self.core.subsystems['host'].get_status(),
                    "suspicious": self.core.subsystems['host'].get_suspicious_processes()
                })
            return jsonify({})
        
        @self.app.route('/api/identity')
        def api_identity():
            """Get identity data"""
            if 'identity' in self.core.subsystems:
                return jsonify(self.core.subsystems['identity'].get_stats())
            return jsonify({})
        
        @self.app.route('/api/ai')
        def api_ai():
            """Get AI stats"""
            if 'ai' in self.core.subsystems:
                return jsonify(self.core.subsystems['ai'].get_stats())
            return jsonify({})
        
        @self.app.route('/api/prophecy')
        def api_prophecy():
            """Get prophecy engine data"""
            if 'prophecy' in self.core.subsystems:
                return jsonify(self.core.subsystems['prophecy'].get_threat_intel())
            return jsonify({})
        
        @self.app.route('/api/singularity')
        def api_singularity():
            """Get singularity stats"""
            if 'singularity' in self.core.subsystems:
                return jsonify({
                    "agents": self.core.subsystems['singularity'].get_agent_status(),
                    "consciousness": self.core.subsystems['singularity'].get_consciousness(),
                    "decisions": self.core.subsystems['singularity'].get_decisions(10)
                })
            return jsonify({})
        
        @self.app.route('/api/redteam')
        def api_redteam():
            """Get red team stats"""
            if 'redteam' in self.core.subsystems:
                return jsonify(self.core.subsystems['redteam'].get_stats())
            return jsonify({})
        
        @self.app.route('/api/vanguard')
        def api_vanguard():
            """Get vanguard stats"""
            if 'vanguard' in self.core.subsystems:
                return jsonify({
                    "stats": self.core.subsystems['vanguard'].get_stats(),
                    "blocked_ips": self.core.subsystems['vanguard'].get_blocked_ips(),
                    "actions": self.core.subsystems['vanguard'].get_actions(10)
                })
            return jsonify({})
        
        @self.app.route('/api/honeypot')
        def api_honeypot():
            """Get honeypot stats"""
            if 'honeypot' in self.core.subsystems:
                return jsonify(self.core.subsystems['honeypot'].get_stats())
            return jsonify({})
        
        @self.app.route('/api/mode', methods=['POST'])
        def api_set_mode():
            """Set operation mode"""
            if not self._authorize(request):
                return jsonify({"success": False, "error": "unauthorized"}), 401
            data = request.json or {}
            mode = data.get('mode', 'active')
            self.core.set_mode(mode)
            return jsonify({"success": True, "mode": mode})
        
        @self.app.route('/api/lockdown', methods=['POST'])
        def api_lockdown():
            """Initiate lockdown"""
            if not self._authorize(request):
                return jsonify({"success": False, "error": "unauthorized"}), 401
            self.core.set_mode('lockdown')
            return jsonify({"success": True, "message": "Lockdown initiated"})
        
        @self.app.route('/api/attack-map')
        def api_attack_map():
            """Get attack map data for visualization"""
            return jsonify(self._get_attack_map())
        
        @self.app.route('/api/globe-data')
        def api_globe_data():
            """Get globe visualization data"""
            return jsonify(self._get_globe_data())
        
        # SocketIO events
        @self.socketio.on('connect')
        def handle_connect():
            logger.info("Client connected to War Room")
            emit('status', self.core.get_status())
        
        @self.socketio.on('disconnect')
        def handle_disconnect():
            logger.info("Client disconnected from War Room")
        
        @self.socketio.on('request_update')
        def handle_update():
            emit('status', self.core.get_status())
    
    def _get_metrics(self) -> Dict[str, Any]:
        """Get all metrics"""
        metrics = {
            "timestamp": datetime.now().isoformat(),
            "system": self.core.metrics,
            "subsystems": {}
        }
        
        # Gather all subsystem stats
        for name, subsystem in self.core.subsystems.items():
            if hasattr(subsystem, 'get_stats'):
                try:
                    metrics["subsystems"][name] = subsystem.get_stats()
                except:
                    pass
        
        return metrics
    
    def _get_attack_map(self) -> Dict[str, Any]:
        """Get attack map data for visualization"""
        # Generate simulated attack data
        attacks = []
        
        # Get recent threats
        threats = self.core.get_threats(limit=20)
        
        for threat in threats:
            attacks.append({
                "id": threat["id"],
                "timestamp": threat["timestamp"],
                "source": threat.get("source", "unknown"),
                "type": threat.get("description", "attack")[:30],
                "severity": threat.get("level", "LOW"),
                "coords": self._get_random_coords()
            })
        
        return {
            "attacks": attacks,
            "total_attacks": len(attacks)
        }
    
    def _get_globe_data(self) -> Dict[str, Any]:
        """Get globe visualization data"""
        # Simulated geo data
        locations = [
            {"name": "USA", "lat": 37.0902, "lon": -95.7129, "attacks": 150},
            {"name": "China", "lat": 35.8617, "lon": 104.1954, "attacks": 89},
            {"name": "Russia", "lat": 61.5240, "lon": 105.3188, "attacks": 67},
            {"name": "Germany", "lat": 51.1657, "lon": 10.4515, "attacks": 34},
            {"name": "Japan", "lat": 36.2048, "lon": 138.2529, "attacks": 28},
            {"name": "UK", "lat": 55.3781, "lon": -3.4360, "attacks": 22},
            {"name": "Brazil", "lat": -14.2350, "lon": -51.9253, "attacks": 18},
            {"name": "India", "lat": 20.5937, "lon": 78.9629, "attacks": 45}
        ]
        
        return {
            "locations": locations,
            "defense_nodes": [
                {"name": "Primary HQ", "lat": 37.7749, "lon": -122.4194},
                {"name": "Backup 1", "lat": 51.5074, "lon": -0.1278},
                {"name": "Backup 2", "lat": 35.6762, "lon": 139.6503}
            ]
        }
    
    def _get_random_coords(self) -> Dict[str, float]:
        """Get random coordinates"""
        import random
        return {
            "lat": random.uniform(-90, 90),
            "lon": random.uniform(-180, 180)
        }
    
    def _authorize(self, req) -> bool:
        xtok = req.headers.get("X-API-Token") or ""
        if self._api_token:
            if xtok == self._api_token:
                return True
        strong = os.getenv("AETHER_RBAC_STRONG","").lower() in ("1","true","yes")
        if strong:
            try:
                from aether_core.security import rbac
                auth = req.headers.get("Authorization","")
                if auth.lower().startswith("bearer "):
                    tok = auth.split(" ",1)[1].strip()
                    return rbac.verify_token(tok, required_scope="admin")
            except Exception:
                return False
        return not self._api_token
    
    async def start(self):
        """Start the war room server"""
        self.is_running = True
        
        # Run Flask in background thread
        thread = Thread(target=self._run_server, daemon=True)
        thread.start()
        
        # Start broadcast loop
        asyncio.create_task(self._broadcast_loop())
        
        logger.info("✅ War Room started")
        logger.info(f"   🌐 Dashboard available at http://localhost:{self.config.phase16.port}")
    
    def _run_server(self):
        """Run Flask server"""
        ssl_ctx = None
        try:
            if getattr(self.config.phase16, "ssl", False):
                cert = getattr(self.config.phase16, "cert", "")
                key = getattr(self.config.phase16, "key", "")
                if cert and key and os.path.exists(cert) and os.path.exists(key):
                    ssl_ctx = (cert, key)
        except Exception:
            ssl_ctx = None
        self.socketio.run(self.app, host=self.config.phase16.host, port=self.config.phase16.port, debug=False, allow_unsafe_werkzeug=True, ssl_context=ssl_ctx)
    
    async def _broadcast_loop(self):
        """Broadcast updates to connected clients"""
        while self.is_running:
            try:
                # Broadcast status updates
                status = self.core.get_status()
                self.socketio.emit('status_update', status)
                
                # Broadcast metrics
                metrics = self._get_metrics()
                self.socketio.emit('metrics_update', metrics)
                
                await asyncio.sleep(2)
                
            except Exception as e:
                logger.error(f"Error in broadcast loop: {e}")
                await asyncio.sleep(5)
    
    async def stop(self):
        """Stop the war room"""
        self.is_running = False
        logger.info("✅ War Room stopped")
