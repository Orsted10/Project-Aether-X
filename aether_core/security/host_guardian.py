"""
AETHER-X Host Guardian
OS-Level Behavioral AI monitoring
Part of Phase 3: Host Guardian
"""

import os
import time
import asyncio
import logging
import psutil
from datetime import datetime
from typing import Dict, List, Any, Optional, Set
from dataclasses import dataclass, field
from collections import defaultdict
import threading

logger = logging.getLogger("AETHER-X.HostGuardian")

from aether_core.utils.event_logger import get_event_logger

@dataclass
class ProcessBehavior:
    """Process behavior profile"""
    pid: int
    name: str
    parent_pid: int
    cpu_percent: float
    memory_percent: float
    num_threads: int
    open_files: int
    open_connections: int
    suspicious_flags: List[str] = field(default_factory=list)
    risk_score: float = 0.0


class HostGuardian:
    """
    Host Guardian - Monitors OS-level behavior
    Part of Phase 3: Host Guardian
    """
    
    def __init__(self, config):
        self.config = config
        self.is_running = False
        
        # Process tracking
        self.processes: Dict[int, ProcessBehavior] = {}
        self.suspicious_processes: Dict[int, ProcessBehavior] = {}
        self.quarantined_pids: Set[int] = set()
        
        # Parent-child relationships
        self.process_tree: Dict[int, List[int]] = defaultdict(list)
        
        # Suspicious patterns
        self.suspicious_names = {"nc", "ncat", "netcat", "socat", "meterpreter", 
                                "msfconsole", "msfvenom", "nikto", "sqlmap", 
                                "hydra", "john", "hashcat", "responder", "mimikatz"}
        
        self.suspicious_ports = {4444, 5555, 6666, 7777, 31337, 12345, 54321}
        
        # Memory patterns
        self.malicious_patterns = [
            b"\\x90\\x90\\x90",  # NOP sled
            b"MZ",              # PE header
            b"\\x7fELF",        # ELF header
        ]
        
        # Background thread
        self._monitor_thread: Optional[threading.Thread] = None
        self._stop_event = threading.Event()
        
        # Alerts
        self.alerts: List[Dict[str, Any]] = []
        self.event_logger = get_event_logger()
        
        logger.info("🖥️ Host Guardian initialized")
    
    async def start(self):
        """Start the host guardian"""
        self.is_running = True
        self._stop_event.clear()
        
        self._monitor_thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self._monitor_thread.start()
        
        logger.info("✅ Host Guardian started")
    
    async def stop(self):
        """Stop the host guardian"""
        self.is_running = False
        self._stop_event.set()
        
        if self._monitor_thread:
            self._monitor_thread.join(timeout=5)
        
        logger.info("✅ Host Guardian stopped")
    
    def _monitor_loop(self):
        """Main process monitoring loop"""
        while not self._stop_event.is_set():
            try:
                self._scan_processes()
                self._detect_anomalies()
                time.sleep(self.config.phase3.process_monitor_enabled and 2 or 5)
            except Exception as e:
                logger.error(f"Error in host monitor: {e}")
                time.sleep(1)
    
    def _scan_processes(self):
        """Scan all running processes"""
        current_pids = set()
        
        for proc in psutil.process_iter(['pid', 'name', 'ppid', 'cpu_percent', 
                                         'memory_percent', 'num_threads', 'status',
                                         'create_time', 'cmdline']):
            try:
                info = proc.info
                pid = info['pid']
                current_pids.add(pid)
                
                # Get connections
                try:
                    connections = len(proc.connections())
                except:
                    connections = 0
                
                # Get open files
                try:
                    open_files = len(proc.open_files())
                except:
                    open_files = 0
                
                behavior = ProcessBehavior(
                    pid=pid,
                    name=info['name'],
                    parent_pid=info['ppid'],
                    cpu_percent=info['cpu_percent'] or 0,
                    memory_percent=info['memory_percent'] or 0,
                    num_threads=info['num_threads'],
                    open_files=open_files,
                    open_connections=connections
                )
                
                self.processes[pid] = behavior
                
                # Build process tree
                if info['ppid']:
                    self.process_tree[info['ppid']].append(pid)
                    
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        
        # Remove dead processes
        dead_pids = set(self.processes.keys()) - current_pids
        for pid in dead_pids:
            del self.processes[pid]
            if pid in self.suspicious_processes:
                del self.suspicious_processes[pid]
    
    def _detect_anomalies(self):
        """Detect suspicious process behavior"""
        for pid, proc in self.processes.items():
            flags = []
            risk = 0.0
            
            # Check for suspicious process names
            proc_name_lower = proc.name.lower()
            for sus_name in self.suspicious_names:
                if sus_name in proc_name_lower:
                    flags.append(f"Suspicious name: {proc.name}")
                    risk += 30
                    break
            
            # Check for unusual parent process
            if proc.parent_pid == 1 and proc.name not in ['systemd', 'init', 'services']:
                # Only flag if not a system process
                pass
            
            # Check for suspicious connections
            if proc.open_connections > 0:
                try:
                    proc_obj = psutil.Process(pid)
                    for conn in proc_obj.connections():
                        if conn.raddr and conn.raddr.port in self.suspicious_ports:
                            flags.append(f"Connecting to suspicious port {conn.raddr.port}")
                            risk += 25
                except:
                    pass
            
            # Check for high resource usage
            if proc.cpu_percent > 90:
                flags.append(f"Extremely high CPU: {proc.cpu_percent}%")
                risk += 20
            
            if proc.memory_percent > 50:
                flags.append(f"High memory: {proc.memory_percent}%")
                risk += 15
            
            # Check for many threads
            if proc.num_threads > 100:
                flags.append(f"Many threads: {proc.num_threads}")
                risk += 20
            
            # Check for suspicious parent
            if proc.parent_pid in self.suspicious_processes:
                flags.append(f"Child of suspicious process")
                risk += 25
            
            # Update risk score
            proc.suspicious_flags = flags
            proc.risk_score = min(risk, 100)
            
            # Move to suspicious if high risk
            if proc.risk_score > 50:
                if pid not in self.suspicious_processes:
                    self.suspicious_processes[pid] = proc
                    self._alert_suspicious_process(proc)
            else:
                if pid in self.suspicious_processes:
                    del self.suspicious_processes[pid]
    
    def _alert_suspicious_process(self, proc: ProcessBehavior):
        """Alert about suspicious process"""
        alert = {
            "timestamp": datetime.now().isoformat(),
            "type": "suspicious_process",
            "pid": proc.pid,
            "name": proc.name,
            "parent_pid": proc.parent_pid,
            "risk_score": proc.risk_score,
            "flags": proc.suspicious_flags
        }
        self.alerts.append(alert)
        self.event_logger.write(
            "host",
            "warn",
            "suspicious_process",
            alert,
        )
        
        logger.warning(f"⚠️ Suspicious Process: PID={proc.pid} Name={proc.name} Risk={proc.risk_score:.1f}")
    
    def quarantine_process(self, pid: int) -> bool:
        """Quarantine a suspicious process"""
        try:
            proc = psutil.Process(pid)
            proc.suspend()  # Suspend the process
            
            self.quarantined_pids.add(pid)
            logger.info(f"🔒 Process quarantined: PID={pid}")
            self.event_logger.write("host", "info", "process_quarantined", {"pid": pid})
            
            return True
        except Exception as e:
            logger.error(f"Failed to quarantine process {pid}: {e}")
            return False
    
    def release_process(self, pid: int) -> bool:
        """Release a quarantined process"""
        try:
            proc = psutil.Process(pid)
            proc.resume()  # Resume the process
            
            self.quarantined_pids.discard(pid)
            logger.info(f"🔓 Process released: PID={pid}")
            self.event_logger.write("host", "info", "process_released", {"pid": pid})
            
            return True
        except Exception as e:
            logger.error(f"Failed to release process {pid}: {e}")
            return False
    
    def kill_process(self, pid: int) -> bool:
        """Kill a malicious process"""
        try:
            proc = psutil.Process(pid)
            proc.kill()
            
            if pid in self.quarantined_pids:
                self.quarantined_pids.discard(pid)
            
            logger.warning(f"💀 Malicious process killed: PID={pid}")
            self.event_logger.write("host", "warn", "process_killed", {"pid": pid})
            
            return True
        except Exception as e:
            logger.error(f"Failed to kill process {pid}: {e}")
            return False
    
    def get_status(self) -> Dict[str, Any]:
        """Get host guardian status"""
        return {
            "total_processes": len(self.processes),
            "suspicious_processes": len(self.suspicious_processes),
            "quarantined_processes": len(self.quarantined_pids),
            "alerts": len(self.alerts)
        }
    
    def get_suspicious_processes(self) -> List[Dict[str, Any]]:
        """Get list of suspicious processes"""
        return [
            {
                "pid": p.pid,
                "name": p.name,
                "parent_pid": p.parent_pid,
                "cpu": p.cpu_percent,
                "memory": p.memory_percent,
                "threads": p.num_threads,
                "connections": p.open_connections,
                "risk_score": p.risk_score,
                "flags": p.suspicious_flags
            }
            for p in self.suspicious_processes.values()
        ]
    
    def get_process_tree(self) -> Dict[int, List[int]]:
        """Get process tree"""
        return dict(self.process_tree)
