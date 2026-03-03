#!/usr/bin/env python3
"""
AETHER-X KERNEL WEB INTERFACE
Professional Web Application with Real Kali Linux Theme
"""

import sys
import os
import time
import random
import json
import threading
from datetime import datetime
from flask import Flask, render_template, jsonify, request
from flask_socketio import SocketIO, emit
sys.path.append('.')

try:
    from aether_core.security.application_shield_asgi import MatrixTheme, CoreAI, KernelInterface
except ImportError:
    print("Warning: Core AI modules not available, running in demo mode")
    MatrixTheme = None
    CoreAI = None

app = Flask(__name__)
app.config['SECRET_KEY'] = 'aether-x-kernel-secret-key'
socketio = SocketIO(app, cors_allowed_origins="*")

class AetherKernelWeb:
    """AETHER-X KERNEL Web Interface"""
    
    def __init__(self):
        self.core_ai = None
        self.kernel_interface = None
        self.is_running = False
        self.metrics_data = {
            'cpu': 0,
            'memory': 0,
            'network': 0,
            'quantum_cores': 0,
            'neural_threads': 0,
            'threats_blocked': 0,
            'active_threats': 0
        }
        self.ai_subsystems = {
            'Core AI': 'OFFLINE',
            'Network AI': 'OFFLINE',
            'Endpoint AI': 'OFFLINE',
            'Cloud AI': 'OFFLINE',
            'Application AI': 'OFFLINE',
            'Database AI': 'OFFLINE',
            'Identity AI': 'OFFLINE',
            'Threat AI': 'OFFLINE',
            'Vulnerability AI': 'OFFLINE',
            'Compliance AI': 'OFFLINE',
            'Forensics AI': 'OFFLINE',
            'Intelligence AI': 'OFFLINE',
            'Automation AI': 'OFFLINE'
        }
        self.threat_log = []
        
    def start_system(self):
        """Start the AETHER-X KERNEL system"""
        if self.is_running:
            return False
            
        self.is_running = True
        
        # Initialize Core AI if available
        try:
            if CoreAI:
                self.core_ai = CoreAI()
                self.kernel_interface = KernelInterface(self.core_ai)
                self.add_log("Core AI initialized successfully", "SUCCESS")
            else:
                self.add_log("Core AI running in demo mode", "INFO")
        except Exception as e:
            self.add_log(f"Core AI initialization failed: {str(e)}", "WARNING")
            
        # Update AI subsystems
        self.update_ai_subsystems()
        
        # Start monitoring
        self.add_log("AETHER-X KERNEL SYSTEM STARTED", "SUCCESS")
        self.add_log("All defense systems activated", "SUCCESS")
        self.add_log("Neural Defense Matrix initialized", "SUCCESS")
        self.add_log("Quantum Processor online", "SUCCESS")
        self.add_log("Multi-AI Defense Matrix active", "SUCCESS")
        
        return True
        
    def stop_system(self):
        """Stop the AETHER-X KERNEL system"""
        if not self.is_running:
            return False
            
        self.is_running = False
        
        # Update AI subsystems
        for ai_name in self.ai_subsystems:
            self.ai_subsystems[ai_name] = 'OFFLINE'
            
        self.add_log("AETHER-X KERNEL SYSTEM STOPPED", "WARNING")
        return True
        
    def run_threat_scan(self):
        """Run threat scan simulation"""
        if not self.is_running:
            return False
            
        self.add_log("Initiating threat scan...", "INFO")
        
        # Simulate threat detection
        threats = [
            "Suspicious IP detected: 192.168.1.100",
            "XSS attack attempt blocked",
            "SQL injection attempt prevented",
            "Brute force attack detected",
            "Malware signature matched"
        ]
        
        for threat in random.sample(threats, 3):
            time.sleep(0.5)
            self.add_log(f"THREAT DETECTED: {threat}", "WARNING")
            self.metrics_data['threats_blocked'] += 1
            
        self.add_log("Threat scan completed", "SUCCESS")
        return True
        
    def update_ai_subsystems(self):
        """Update AI subsystems status"""
        if not self.is_running:
            return
            
        statuses = ['ACTIVE', 'MONITORING', 'SCANNING', 'ANALYZING', 'PROTECTING', 'GUARDING']
        
        for ai_name in self.ai_subsystems:
            if self.is_running:
                self.ai_subsystems[ai_name] = random.choice(statuses)
            else:
                self.ai_subsystems[ai_name] = 'OFFLINE'
                
    def update_metrics(self):
        """Update system metrics"""
        if not self.is_running:
            return
            
        # Generate realistic metrics
        self.metrics_data.update({
            'cpu': random.randint(20, 80),
            'memory': random.randint(30, 70),
            'network': random.randint(100, 1000),
            'quantum_cores': random.randint(100, 900),
            'neural_threads': random.randint(50, 400),
            'active_threats': random.randint(0, 10)
        })
        
    def add_log(self, message, level="INFO"):
        """Add message to threat log"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        log_entry = {
            'timestamp': timestamp,
            'level': level,
            'message': message
        }
        self.threat_log.append(log_entry)
        
        # Keep only last 100 entries
        if len(self.threat_log) > 100:
            self.threat_log = self.threat_log[-100:]
            
    def start_monitoring(self):
        """Start background monitoring"""
        def monitor():
            while True:
                if self.is_running:
                    self.update_metrics()
                    self.update_ai_subsystems()
                    # Emit real-time updates to web clients
                    socketio.emit('system_update', {
                        'metrics': self.metrics_data,
                        'ai_subsystems': self.ai_subsystems,
                        'is_running': self.is_running
                    })
                time.sleep(2)
                
        monitor_thread = threading.Thread(target=monitor, daemon=True)
        monitor_thread.start()

# Initialize the web application
aether_kernel = AetherKernelWeb()
aether_kernel.start_monitoring()

@app.route('/')
def index():
    """Main page"""
    return render_template('index.html')

@app.route('/api/system/start', methods=['POST'])
def start_system():
    """Start system API"""
    success = aether_kernel.start_system()
    return jsonify({'success': success, 'is_running': aether_kernel.is_running})

@app.route('/api/system/stop', methods=['POST'])
def stop_system():
    """Stop system API"""
    success = aether_kernel.stop_system()
    return jsonify({'success': success, 'is_running': aether_kernel.is_running})

@app.route('/api/system/scan', methods=['POST'])
def run_scan():
    """Run threat scan API"""
    success = aether_kernel.run_threat_scan()
    return jsonify({'success': success})

@app.route('/api/system/status')
def get_status():
    """Get system status API"""
    return jsonify({
        'is_running': aether_kernel.is_running,
        'metrics': aether_kernel.metrics_data,
        'ai_subsystems': aether_kernel.ai_subsystems,
        'threat_log': aether_kernel.threat_log[-20:]  # Last 20 entries
    })

@socketio.on('connect')
def handle_connect():
    """Handle client connection"""
    emit('system_update', {
        'metrics': aether_kernel.metrics_data,
        'ai_subsystems': aether_kernel.ai_subsystems,
        'is_running': aether_kernel.is_running
    })

if __name__ == '__main__':
    # Create templates directory
    os.makedirs('templates', exist_ok=True)
    
    # Create HTML template
    html_content = '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>AETHER-X KERNEL - Advanced Threat Defense System</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            background: #0a0a0a;
            color: #00ff00;
            font-family: 'Courier New', monospace;
            overflow: hidden;
        }
        
        .container {
            display: grid;
            grid-template-columns: 300px 1fr 250px;
            grid-template-rows: 200px 1fr 200px;
            gap: 10px;
            height: 100vh;
            padding: 10px;
        }
        
        .panel {
            background: #1a1a1a;
            border: 2px solid #333333;
            border-radius: 5px;
            padding: 10px;
            overflow: hidden;
        }
        
        .header {
            grid-column: 1 / -1;
            text-align: center;
        }
        
        .left-panel {
            grid-row: 2;
        }
        
        .main-panel {
            grid-row: 2;
        }
        
        .right-panel {
            grid-row: 2;
        }
        
        .bottom-panel {
            grid-column: 1 / -1;
        }
        
        h1, h2, h3 {
            color: #00ffff;
            text-shadow: 0 0 10px #00ffff;
            margin-bottom: 10px;
        }
        
        .ascii-art {
            font-size: 10px;
            line-height: 1;
            white-space: pre;
            color: #00ff00;
        }
        
        .controls {
            display: flex;
            justify-content: center;
            gap: 10px;
            margin: 10px 0;
        }
        
        button {
            background: #00ff00;
            color: #000000;
            border: none;
            padding: 10px 20px;
            font-family: 'Courier New', monospace;
            font-weight: bold;
            cursor: pointer;
            border-radius: 3px;
            transition: all 0.3s;
        }
        
        button:hover {
            background: #00ffff;
            box-shadow: 0 0 20px #00ffff;
        }
        
        button:disabled {
            background: #666666;
            color: #999999;
            cursor: not-allowed;
        }
        
        .status-indicator {
            display: inline-block;
            width: 12px;
            height: 12px;
            border-radius: 50%;
            margin-right: 5px;
        }
        
        .status-online {
            background: #00ff00;
            box-shadow: 0 0 10px #00ff00;
        }
        
        .status-offline {
            background: #ff0000;
            box-shadow: 0 0 10px #ff0000;
        }
        
        .metric {
            display: flex;
            justify-content: space-between;
            margin: 5px 0;
            padding: 5px;
            background: #0a0a0a;
            border-radius: 3px;
        }
        
        .metric-value {
            color: #00ffff;
            font-weight: bold;
        }
        
        .ai-system {
            display: flex;
            justify-content: space-between;
            margin: 3px 0;
            padding: 3px;
            background: #0a0a0a;
            border-radius: 3px;
            font-size: 12px;
        }
        
        .ai-status {
            font-weight: bold;
        }
        
        .ai-active { color: #00ff00; }
        .ai-monitoring { color: #00ffff; }
        .ai-scanning { color: #ffff00; }
        .ai-offline { color: #ff0000; }
        
        .log-container {
            height: 100%;
            overflow-y: auto;
            background: #000000;
            padding: 10px;
            border-radius: 3px;
        }
        
        .log-entry {
            margin: 2px 0;
            font-size: 12px;
        }
        
        .log-info { color: #00ff00; }
        .log-success { color: #00ff00; font-weight: bold; }
        .log-warning { color: #ffff00; }
        .log-error { color: #ff0000; }
        
        .main-display {
            height: 100%;
            overflow-y: auto;
            background: #000000;
            padding: 10px;
            border-radius: 3px;
            white-space: pre;
            font-size: 12px;
        }
        
        .blink {
            animation: blink 1s infinite;
        }
        
        @keyframes blink {
            0%, 50% { opacity: 1; }
            51%, 100% { opacity: 0; }
        }
    </style>
</head>
<body>
    <div class="container">
        <!-- Header Panel -->
        <div class="panel header">
            <div class="ascii-art">
╔════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════╗
║ ██████╗██╗   ██╗███████╗███████╗██████╗       ██╗  ██╗ █████╗ ██████╗ ██████╗ ██╗   ██╗██╗     ███████╗ ║
║ ██╔════╝██║   ██║╚══███╔╝╚══███╔╝██╔══██╗      ██║  ██║██╔══██╗██╔══██╗██╔══██╗██║   ██║██║     ██╔════╝ ║  
║ ██║     ██║   ██║  ███╔╝  ███╔╝ ██████╔╝█████████████████║███████║██████╔╝██║  ██║██║   ██║██║     █████╗   ║
║ ██║     ██║   ██║ ███╔╝   ███╔╝  ██╔══██╗      ╚██╗██╔╝██╔══██║██╔══██╗██╔══██╗██║   ██║██║     ██╔══╝   ║
║ ╚██████╗╚██████╔╝███████╗███████╗██║  ██║       ╚███╔╝ ██║  ██║██║  ██║██████╔╝╚██████╔╝███████╗███████╗ ║
║  ╚═════╝ ╚═════╝ ╚══════╝╚══════╝╚═╝  ╚═╝        ╚══╝  ╚═╝  ╚═╝╚═╝  ╚═╝╚═════╝  ╚═════╝ ╚══════╝╚══════╝ ║
╚════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════╝
            </div>
            <h1>AETHER-X KERNEL DEFENSE SYSTEM</h1>
            <div class="controls">
                <button id="startBtn" onclick="startSystem()">▶ START SYSTEM</button>
                <button id="stopBtn" onclick="stopSystem()" disabled>■ STOP SYSTEM</button>
                <button id="scanBtn" onclick="runScan()">⚡ THREAT SCAN</button>
            </div>
            <div>
                <span class="status-indicator status-offline" id="statusIndicator"></span>
                <span id="statusText">SYSTEM OFFLINE</span>
            </div>
        </div>
        
        <!-- Left Panel - System Metrics -->
        <div class="panel left-panel">
            <h2>┌─ SYSTEM METRICS ─┐</h2>
            <div id="metricsContainer">
                <div class="metric">
                    <span>CPU Usage:</span>
                    <span class="metric-value" id="cpuMetric">0%</span>
                </div>
                <div class="metric">
                    <span>Memory Usage:</span>
                    <span class="metric-value" id="memoryMetric">0%</span>
                </div>
                <div class="metric">
                    <span>Network I/O:</span>
                    <span class="metric-value" id="networkMetric">0 Mbps</span>
                </div>
                <div class="metric">
                    <span>Quantum Cores:</span>
                    <span class="metric-value" id="quantumMetric">0/1024</span>
                </div>
                <div class="metric">
                    <span>Neural Threads:</span>
                    <span class="metric-value" id="neuralMetric">0/512</span>
                </div>
                <div class="metric">
                    <span>Threats Blocked:</span>
                    <span class="metric-value" id="threatsBlockedMetric">0</span>
                </div>
                <div class="metric">
                    <span>Active Threats:</span>
                    <span class="metric-value" id="activeThreatsMetric">0</span>
                </div>
            </div>
        </div>
        
        <!-- Main Panel - Display -->
        <div class="panel main-panel">
            <h2>┌─ AETHER-X KERNEL MONITOR ─┐</h2>
            <div class="main-display" id="mainDisplay">
╔════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════╗
║ AETHER-X KERNEL DEFENSE SYSTEM - REAL TIME MONITOR                                                                 ║
╚════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════╝

[SYSTEM STATUS - OFFLINE]
├─ Core AI: OFFLINE
├─ Neural Network: NOT INITIALIZED
├─ Quantum Processor: OFFLINE
├─ Multi-AI Systems: INACTIVE
├─ Threat Intelligence: DISCONNECTED
├─ Enterprise Sandbox: OFFLINE
└─ Retaliation Systems: DISARMED

Press START to initialize AETHER-X KERNEL defense systems...
            </div>
        </div>
        
        <!-- Right Panel - AI Subsystems -->
        <div class="panel right-panel">
            <h2>┌─ AI SUBSYSTEMS ─┐</h2>
            <div id="aiContainer">
                <div class="ai-system">
                    <span>Core AI:</span>
                    <span class="ai-status ai-offline" id="ai-Core AI">OFFLINE</span>
                </div>
                <div class="ai-system">
                    <span>Network AI:</span>
                    <span class="ai-status ai-offline" id="ai-Network AI">OFFLINE</span>
                </div>
                <div class="ai-system">
                    <span>Endpoint AI:</span>
                    <span class="ai-status ai-offline" id="ai-Endpoint AI">OFFLINE</span>
                </div>
                <div class="ai-system">
                    <span>Cloud AI:</span>
                    <span class="ai-status ai-offline" id="ai-Cloud AI">OFFLINE</span>
                </div>
                <div class="ai-system">
                    <span>Application AI:</span>
                    <span class="ai-status ai-offline" id="ai-Application AI">OFFLINE</span>
                </div>
                <div class="ai-system">
                    <span>Database AI:</span>
                    <span class="ai-status ai-offline" id="ai-Database AI">OFFLINE</span>
                </div>
                <div class="ai-system">
                    <span>Identity AI:</span>
                    <span class="ai-status ai-offline" id="ai-Identity AI">OFFLINE</span>
                </div>
                <div class="ai-system">
                    <span>Threat AI:</span>
                    <span class="ai-status ai-offline" id="ai-Threat AI">OFFLINE</span>
                </div>
                <div class="ai-system">
                    <span>Vulnerability AI:</span>
                    <span class="ai-status ai-offline" id="ai-Vulnerability AI">OFFLINE</span>
                </div>
                <div class="ai-system">
                    <span>Compliance AI:</span>
                    <span class="ai-status ai-offline" id="ai-Compliance AI">OFFLINE</span>
                </div>
                <div class="ai-system">
                    <span>Forensics AI:</span>
                    <span class="ai-status ai-offline" id="ai-Forensics AI">OFFLINE</span>
                </div>
                <div class="ai-system">
                    <span>Intelligence AI:</span>
                    <span class="ai-status ai-offline" id="ai-Intelligence AI">OFFLINE</span>
                </div>
                <div class="ai-system">
                    <span>Automation AI:</span>
                    <span class="ai-status ai-offline" id="ai-Automation AI">OFFLINE</span>
                </div>
            </div>
        </div>
        
        <!-- Bottom Panel - Threat Log -->
        <div class="panel bottom-panel">
            <h2>┌─ THREAT INTELLIGENCE LOG ─┐</h2>
            <div class="log-container" id="threatLog">
                <div class="log-entry log-info">[SYSTEM] Threat intelligence log initialized...</div>
            </div>
        </div>
    </div>
    
    <script src="https://cdnjs.cloudflare.com/ajax/libs/socket.io/4.0.1/socket.io.js"></script>
    <script>
        const socket = io();
        let isRunning = false;
        
        // Socket.io event handlers
        socket.on('connect', function() {
            console.log('Connected to server');
        });
        
        socket.on('system_update', function(data) {
            updateMetrics(data.metrics);
            updateAISubsystems(data.ai_subsystems);
            updateMainDisplay(data.is_running);
            isRunning = data.is_running;
        });
        
        // Control functions
        async function startSystem() {
            try {
                const response = await fetch('/api/system/start', { method: 'POST' });
                const data = await response.json();
                if (data.success) {
                    updateSystemStatus(true);
                    addLogEntry('AETHER-X KERNEL SYSTEM STARTED', 'success');
                }
            } catch (error) {
                console.error('Error starting system:', error);
            }
        }
        
        async function stopSystem() {
            try {
                const response = await fetch('/api/system/stop', { method: 'POST' });
                const data = await response.json();
                if (data.success) {
                    updateSystemStatus(false);
                    addLogEntry('AETHER-X KERNEL SYSTEM STOPPED', 'warning');
                }
            } catch (error) {
                console.error('Error stopping system:', error);
            }
        }
        
        async function runScan() {
            try {
                const response = await fetch('/api/system/scan', { method: 'POST' });
                const data = await response.json();
                if (data.success) {
                    addLogEntry('Threat scan initiated...', 'info');
                }
            } catch (error) {
                console.error('Error running scan:', error);
            }
        }
        
        // Update functions
        function updateSystemStatus(running) {
            const indicator = document.getElementById('statusIndicator');
            const statusText = document.getElementById('statusText');
            const startBtn = document.getElementById('startBtn');
            const stopBtn = document.getElementById('stopBtn');
            
            if (running) {
                indicator.className = 'status-indicator status-online';
                statusText.textContent = 'SYSTEM ONLINE';
                startBtn.disabled = true;
                stopBtn.disabled = false;
            } else {
                indicator.className = 'status-indicator status-offline';
                statusText.textContent = 'SYSTEM OFFLINE';
                startBtn.disabled = false;
                stopBtn.disabled = true;
            }
        }
        
        function updateMetrics(metrics) {
            document.getElementById('cpuMetric').textContent = metrics.cpu + '%';
            document.getElementById('memoryMetric').textContent = metrics.memory + '%';
            document.getElementById('networkMetric').textContent = metrics.network + ' Mbps';
            document.getElementById('quantumMetric').textContent = metrics.quantum_cores + '/1024';
            document.getElementById('neuralMetric').textContent = metrics.neural_threads + '/512';
            document.getElementById('threatsBlockedMetric').textContent = metrics.threats_blocked;
            document.getElementById('activeThreatsMetric').textContent = metrics.active_threats;
        }
        
        function updateAISubsystems(ai_subsystems) {
            for (const [name, status] of Object.entries(ai_subsystems)) {
                const element = document.getElementById('ai-' + name);
                if (element) {
                    element.textContent = status;
                    element.className = 'ai-status ai-' + status.toLowerCase();
                }
            }
        }
        
        function updateMainDisplay(isRunning) {
            const display = document.getElementById('mainDisplay');
            
            if (isRunning) {
                display.innerHTML = `╔════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════╗
║ AETHER-X KERNEL DEFENSE SYSTEM - REAL TIME MONITOR                                                                 ║
╚════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════╝

[SYSTEM STATUS - ONLINE]
├─ Core AI: ACTIVE
├─ Neural Network: OPERATIONAL
├─ Quantum Processor: ONLINE
├─ Multi-AI Systems: ACTIVE
├─ Threat Intelligence: CONNECTED
├─ Enterprise Sandbox: READY
└─ Retaliation Systems: ARMED

[REAL-TIME METRICS]
├─ CPU Usage: ${document.getElementById('cpuMetric').textContent}
├─ Memory Usage: ${document.getElementById('memoryMetric').textContent}
├─ Network I/O: ${document.getElementById('networkMetric').textContent}
├─ Quantum Cores: ${document.getElementById('quantumMetric').textContent}
├─ Neural Threads: ${document.getElementById('neuralMetric').textContent}
├─ Threat Processing: ${Math.floor(Math.random() * 9000) + 1000}/sec
└─ Defense Actions: ${Math.floor(Math.random() * 900) + 100}/min

[THREAT INTELLIGENCE]
├─ Active Threats: ${document.getElementById('activeThreatsMetric').textContent}
├─ Blocked Today: ${document.getElementById('threatsBlockedMetric').textContent}
├─ Threat Score: ${(Math.random() * 0.8 + 0.1).toFixed(2)}
├─ Risk Level: ${['LOW', 'MEDIUM', 'HIGH', 'CRITICAL'][Math.floor(Math.random() * 4)]}
├─ IOC Matches: ${Math.floor(Math.random() * 50)}
├─ Malware Detected: ${Math.floor(Math.random() * 20)}
├─ Exploits Blocked: ${Math.floor(Math.random() * 90) + 10}
└─ Data Exfiltrated: ${(Math.random() * 1000).toFixed(1)} MB

[KERNEL PROMPT]
┌─[aether-x@matrix]-[~]
└─╼ $ System monitoring active...`;
            } else {
                display.innerHTML = `╔════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════╗
║ AETHER-X KERNEL DEFENSE SYSTEM - OFFLINE                                                                        ║
╚════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════╝

[SYSTEM STATUS - OFFLINE]
├─ Core AI: OFFLINE
├─ Neural Network: NOT INITIALIZED
├─ Quantum Processor: OFFLINE
├─ Multi-AI Systems: INACTIVE
├─ Threat Intelligence: DISCONNECTED
├─ Enterprise Sandbox: OFFLINE
└─ Retaliation Systems: DISARMED

Press START to initialize AETHER-X KERNEL defense systems...`;
            }
        }
        
        function addLogEntry(message, level) {
            const logContainer = document.getElementById('threatLog');
            const timestamp = new Date().toLocaleTimeString();
            const logEntry = document.createElement('div');
            logEntry.className = 'log-entry log-' + level;
            logEntry.textContent = `[${timestamp}] [${level.toUpperCase()}] ${message}`;
            logContainer.appendChild(logEntry);
            logContainer.scrollTop = logContainer.scrollHeight;
            
            // Keep only last 50 entries
            while (logContainer.children.length > 50) {
                logContainer.removeChild(logContainer.firstChild);
            }
        }
        
        // Initialize
        updateSystemStatus(false);
    </script>
</body>
</html>'''
    
    with open('templates/index.html', 'w') as f:
        f.write(html_content)
    
    print("🌐 AETHER-X KERNEL Web Interface Starting...")
    print("📱 Open your browser and go to: http://localhost:5000")
    print("🚀 Professional Web UI with Real Kali Linux Theme!")
    
    socketio.run(app, host='0.0.0.0', port=5000, debug=False)
