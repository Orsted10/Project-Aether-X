"""
AETHER-X System Monitor
Collects and analyzes system telemetry for anomaly detection
"""

import os
import time
import asyncio
import psutil
import logging
from datetime import datetime
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
from collections import deque
import threading

logger = logging.getLogger("AETHER-X.Telemetry")


@dataclass
class TelemetrySnapshot:
    """A single telemetry snapshot"""
    timestamp: datetime
    cpu_percent: float
    memory_percent: float
    disk_percent: float
    network_bytes_sent: int
    network_bytes_recv: int
    process_count: int
    open_files: int
    open_connections: int
    active_threads: int


@dataclass
class ProcessInfo:
    """Process information"""
    pid: int
    name: str
    username: str
    cpu_percent: float
    memory_percent: float
    status: str
    num_threads: int
    create_time: float
    cmdline: List[str]
    connections: List[Dict[str, Any]]


class SystemMonitor:
    """
    System Monitor - Collects system telemetry for baseline profiling
    Part of Phase 1: The Awakening
    """
    
    def __init__(self, config):
        self.config = config
        self.is_running = False
        self.is_learning = True  # Start in learning mode
        self.learning_start_time = datetime.now()
        
        # Telemetry storage
        self.snapshots: deque = deque(maxlen=1000)
        self.baseline: Dict[str, Any] = {}
        self.anomaly_score = 0.0
        
        # Thresholds
        self.cpu_threshold = 80.0
        self.memory_threshold = 85.0
        self.disk_threshold = 90.0
        
        # Process tracking
        self.known_processes: Dict[int, ProcessInfo] = {}
        self.suspicious_processes: List[int] = []
        
        # Network tracking
        self.known_connections: Dict[str, Any] = {}
        self.suspicious_connections: List[str] = []
        
        # File integrity
        self.file_hashes: Dict[str, str] = {}
        
        # Background threads
        self._monitor_thread: Optional[threading.Thread] = None
        self._stop_event = threading.Event()
        
        logger.info("📊 System Monitor initialized")
    
    async def start(self):
        """Start the system monitor"""
        self.is_running = True
        self._stop_event.clear()
        
        # Start monitoring thread
        self._monitor_thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self._monitor_thread.start()
        
        logger.info("✅ System Monitor started")
    
    async def stop(self):
        """Stop the system monitor"""
        self.is_running = False
        self._stop_event.set()
        
        if self._monitor_thread:
            self._monitor_thread.join(timeout=5)
        
        logger.info("✅ System Monitor stopped")
    
    def _monitor_loop(self):
        """Main monitoring loop"""
        while not self._stop_event.is_set():
            try:
                snapshot = self._collect_snapshot()
                self.snapshots.append(snapshot)
                
                # Check for anomalies
                if not self.is_learning:
                    self._check_anomalies(snapshot)
                
                # Update baseline periodically
                if self.is_learning:
                    self._update_baseline()
                    
                    # Check if learning period is over
                    learning_duration = (datetime.now() - self.learning_start_time).total_seconds()
                    learning_hours = learning_duration / 3600
                    
                    if learning_hours >= self.config.phase1.learning_period_hours:
                        self.is_learning = False
                        self._finalize_baseline()
                        logger.info(f"🎓 Learning complete! Baseline established after {learning_hours:.1f} hours")
                
                time.sleep(self.config.phase1.cpu_interval)
                
            except Exception as e:
                logger.error(f"Error in monitor loop: {e}")
                time.sleep(1)
    
    def _collect_snapshot(self) -> TelemetrySnapshot:
        """Collect current system telemetry"""
        # CPU
        cpu_percent = psutil.cpu_percent(interval=0.1)
        
        # Memory
        memory = psutil.virtual_memory()
        memory_percent = memory.percent
        
        # Disk
        disk = psutil.disk_usage('/')
        disk_percent = disk.percent
        
        # Network
        net_io = psutil.net_io_counters()
        
        # Processes
        process_count = len(psutil.pids())
        
        # Open files
        try:
            open_files = len(psutil.Process().open_files())
        except:
            open_files = 0
        
        # Open connections
        open_connections = len(psutil.net_connections())
        
        # Threads
        try:
            active_threads = threading.active_count()
        except:
            active_threads = 0
        
        return TelemetrySnapshot(
            timestamp=datetime.now(),
            cpu_percent=cpu_percent,
            memory_percent=memory_percent,
            disk_percent=disk_percent,
            network_bytes_sent=net_io.bytes_sent,
            network_bytes_recv=net_io.bytes_recv,
            process_count=process_count,
            open_files=open_files,
            open_connections=open_connections,
            active_threads=active_threads
        )
    
    def _update_baseline(self):
        """Update baseline statistics during learning period"""
        if len(self.snapshots) < 10:
            return
        
        # Calculate average values
        cpu_values = [s.cpu_percent for s in self.snapshots]
        memory_values = [s.memory_percent for s in self.snapshots]
        disk_values = [s.disk_percent for s in self.snapshots]
        
        self.baseline = {
            "cpu_avg": sum(cpu_values) / len(cpu_values),
            "cpu_max": max(cpu_values),
            "memory_avg": sum(memory_values) / len(memory_values),
            "memory_max": max(memory_values),
            "disk_avg": sum(disk_values) / len(disk_values),
            "disk_max": max(disk_values),
            "process_count_avg": sum(s.process_count for s in self.snapshots) / len(self.snapshots),
            "connections_avg": sum(s.open_connections for s in self.snapshots) / len(self.snapshots),
        }
    
    def _finalize_baseline(self):
        """Finalize baseline after learning period"""
        if not self.baseline:
            return
        
        # Set thresholds based on baseline
        self.cpu_threshold = min(self.baseline["cpu_max"] * 1.5, 95)
        self.memory_threshold = min(self.baseline["memory_max"] * 1.3, 95)
        
        logger.info(f"📊 Baseline finalized: CPU avg={self.baseline['cpu_avg']:.1f}%, "
                   f"Memory avg={self.baseline['memory_avg']:.1f}%")
    
    def _check_anomalies(self, snapshot: TelemetrySnapshot):
        """Check for anomalies against baseline"""
        anomaly_points = 0
        
        # CPU anomaly
        if snapshot.cpu_percent > self.cpu_threshold:
            anomaly_points += (snapshot.cpu_percent - self.cpu_threshold) / 10
        
        # Memory anomaly
        if snapshot.memory_percent > self.memory_threshold:
            anomaly_points += (snapshot.memory_percent - self.memory_threshold) / 5
        
        # Disk anomaly
        if snapshot.disk_percent > self.disk_threshold:
            anomaly_points += 10
        
        # Process count anomaly
        if "process_count_avg" in self.baseline:
            expected = self.baseline["process_count_avg"]
            if snapshot.process_count > expected * 1.5:
                anomaly_points += 5
        
        # Connection anomaly
        if "connections_avg" in self.baseline:
            expected = self.baseline["connections_avg"]
            if snapshot.open_connections > expected * 2:
                anomaly_points += 10
        
        # Calculate anomaly score (0-100)
        self.anomaly_score = min(anomaly_points * 10, 100)
        
        if self.anomaly_score > self.config.phase1.normalcy_threshold:
            logger.warning(f"⚠️ Anomaly detected! Score: {self.anomaly_score:.1f}")
    
    def get_anomaly_score(self) -> float:
        """Get current anomaly score"""
        return self.anomaly_score
    
    def get_snapshot(self) -> Dict[str, Any]:
        """Get current system snapshot"""
        if not self.snapshots:
            return {}
        
        latest = self.snapshots[-1]
        
        return {
            "timestamp": latest.timestamp.isoformat(),
            "cpu_percent": latest.cpu_percent,
            "memory_percent": latest.memory_percent,
            "disk_percent": latest.disk_percent,
            "network_sent": latest.network_bytes_sent,
            "network_recv": latest.network_bytes_recv,
            "process_count": latest.process_count,
            "open_connections": latest.open_connections,
            "anomaly_score": self.anomaly_score,
            "is_learning": self.is_learning,
            "baseline": self.baseline
        }
    
    def get_processes(self) -> List[Dict[str, Any]]:
        """Get list of running processes"""
        processes = []
        
        for proc in psutil.process_iter(['pid', 'name', 'username', 'cpu_percent', 
                                         'memory_percent', 'status', 'num_threads', 
                                         'create_time', 'cmdline']):
            try:
                processes.append({
                    "pid": proc.info['pid'],
                    "name": proc.info['name'],
                    "username": proc.info['username'],
                    "cpu": proc.info['cpu_percent'],
                    "memory": proc.info['memory_percent'],
                    "status": proc.info['status'],
                    "threads": proc.info['num_threads'],
                    "cmdline": proc.info['cmdline']
                })
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        
        return processes
    
    def get_network_connections(self) -> List[Dict[str, Any]]:
        """Get network connections"""
        connections = []
        
        for conn in psutil.net_connections(kind='inet'):
            try:
                connections.append({
                    "family": "IPv4" if conn.family == socket.AF_INET else "IPv6",
                    "type": "TCP" if conn.type == socket.SOCK_STREAM else "UDP",
                    "local_addr": f"{conn.laddr.ip}:{conn.laddr.port}" if conn.laddr else None,
                    "remote_addr": f"{conn.raddr.ip}:{conn.raddr.port}" if conn.raddr else None,
                    "status": conn.status
                })
            except:
                continue
        
        return connections
    
    def check_file_integrity(self, paths: List[str] = None) -> Dict[str, Any]:
        """Check file integrity"""
        import hashlib
        
        if paths is None:
            paths = [
                "/bin", "/usr/bin", "/sbin", "/usr/sbin",
                "/etc", "/root"
            ]
        
        changes = {}
        
        for base_path in paths:
            if not os.path.exists(base_path):
                continue
                
            for root, dirs, files in os.walk(base_path):
                for file in files:
                    filepath = os.path.join(root, file)
                    try:
                        # Skip if not a regular file
                        if not os.path.isfile(filepath):
                            continue
                            
                        # Calculate hash
                        with open(filepath, 'rb') as f:
                            file_hash = hashlib.sha256(f.read()).hexdigest()
                        
                        # Check if changed
                        if filepath in self.file_hashes:
                            if self.file_hashes[filepath] != file_hash:
                                changes[filepath] = {
                                    "old_hash": self.file_hashes[filepath],
                                    "new_hash": file_hash,
                                    "status": "MODIFIED"
                                }
                        else:
                            self.file_hashes[filepath] = file_hash
                            
                    except (IOError, OSError):
                        continue
        
        return changes
    
    def get_system_info(self) -> Dict[str, Any]:
        """Get system information"""
        return {
            "platform": os.name,
            "platform_detail": platform.platform(),
            "architecture": platform.machine(),
            "processor": platform.processor(),
            "cpu_count": psutil.cpu_count(),
            "cpu_count_logical": psutil.cpu_count(logical=True),
            "memory_total": psutil.virtual_memory().total,
            "disk_total": psutil.disk_usage('/').total,
            "boot_time": datetime.fromtimestamp(psutil.boot_time()).isoformat(),
            "uptime": time.time() - psutil.boot_time()
        }


import socket
import platform
