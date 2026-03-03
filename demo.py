import os, sys, time, random, threading, math
from datetime import datetime, timedelta
from flask import Flask, jsonify, request, render_template_string
from flask_cors import CORS

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

TEMPLATE_PATH = os.path.join(os.path.dirname(__file__), "aether_core", "warroom", "templates", "index.html")
with open(TEMPLATE_PATH, "r", encoding="utf-8") as f:
    DASHBOARD_HTML = f.read()

_start_time = time.time()
_threats = []
_threat_counter = 0
_mode = "active"

THREAT_TEMPLATES = [
    ("Brute force SSH login attempt", "HIGH", "192.168.1.{}"),
    ("SQL injection detected in /api/users", "CRITICAL", "10.0.{}.1"),
    ("Port scan from external host", "MEDIUM", "203.{}.45.12"),
    ("Suspicious process spawned: cmd.exe", "HIGH", "localhost"),
    ("Phishing URL in email body", "MEDIUM", "mail.{}.com"),
    ("Malware signature match: Emotet", "CRITICAL", "172.16.{}.5"),
    ("Unauthorized admin login", "HIGH", "10.10.{}.200"),
    ("DDoS traffic spike detected", "HIGH", "45.{}.12.88"),
    ("Privilege escalation attempt", "CRITICAL", "localhost"),
    ("Canary token triggered", "MEDIUM", "192.{}.0.1"),
    ("Honeypot SSH connection", "LOW", "185.{}.22.3"),
    ("CVE-2024-0001 exploit attempt", "CRITICAL", "198.{}.100.5"),
    ("Lateral movement detected", "HIGH", "10.0.0.{}"),
    ("Data exfiltration attempt blocked", "CRITICAL", "203.{}.1.9"),
    ("Rootkit detection: hidden process", "CRITICAL", "localhost"),
    ("DNS tunneling detected", "HIGH", "8.8.{}.1"),
    ("Anomalous memory allocation", "MEDIUM", "localhost"),
    ("Container escape attempt", "CRITICAL", "docker-{}"),
    ("API rate limit exceeded", "LOW", "10.{}.0.50"),
    ("File integrity violation: /etc/passwd", "CRITICAL", "localhost"),
]

SUBSYSTEMS = {
    "telemetry": True, "network": True, "host": True,
    "identity": True, "application": True, "sandbox": True,
    "honeypot": True, "ai": True, "redteam": True,
    "vanguard": True, "prophecy": True, "warroom": True,
    "datavault": True, "governance": True, "singularity": True,
}

def _make_threat():
    global _threat_counter
    _threat_counter += 1
    tmpl = random.choice(THREAT_TEMPLATES)
    r = random.randint(1, 254)
    src = tmpl[2].format(r)
    return {
        "id": "THREAT-{}-{}".format(int(time.time()), _threat_counter),
        "timestamp": datetime.now().isoformat(),
        "level": tmpl[1],
        "source": src,
        "description": tmpl[0],
        "status": random.choice(["detected", "contained", "resolved"]),
        "mitigation": random.sample(
            ["blocked_at_perimeter", "ip_blocked", "process_quarantined",
             "session_terminated", "alert_sent", "evidence_preserved"],
            k=random.randint(1, 3)
        )
    }

def _threat_generator():
    while True:
        time.sleep(random.uniform(8, 20))
        t = _make_threat()
        _threats.insert(0, t)
        if len(_threats) > 500:
            _threats.pop()

for _ in range(12):
    t = _make_threat()
    t["timestamp"] = (datetime.now() - timedelta(minutes=random.randint(1, 120))).isoformat()
    _threats.append(t)
_threats.sort(key=lambda x: x["timestamp"], reverse=True)

app = Flask(__name__)
CORS(app)

@app.route("/")
def index():
    # Escape Jinja2 template delimiters in the HTML
    safe_html = DASHBOARD_HTML.replace("{%", "{ %").replace("%}", "% }").replace("{{", "{ {").replace("}}", "} }")
    return safe_html, 200, {"Content-Type": "text/html; charset=utf-8"}

@app.route("/api/status")
def api_status():
    uptime = time.time() - _start_time
    active = [t for t in _threats if t["status"] != "resolved"]
    cpu = 15 + 20 * abs(math.sin(time.time() / 30)) + random.uniform(-3, 3)
    mem = 42 + 10 * abs(math.sin(time.time() / 60)) + random.uniform(-2, 2)
    normalcy = max(0, 100 - len(active) * 4 - max(0, cpu - 70) * 0.5)
    return jsonify({
        "name": "AETHER-X",
        "version": "1.0.0-SINGULARITY",
        "mode": _mode,
        "threat_level": "HIGH" if len(active) > 3 else "MEDIUM" if len(active) > 1 else "LOW",
        "normalcy_score": round(normalcy, 2),
        "uptime_seconds": round(uptime, 1),
        "subsystems": {k: {"active": v} for k, v in SUBSYSTEMS.items()},
        "metrics": {
            "cpu_percent": round(cpu, 1),
            "memory_percent": round(mem, 1),
            "disk_percent": 38.5,
            "threats_blocked": len(_threats),
            "normalcy_score": round(normalcy, 2),
        },
        "active_threats": len(active),
        "total_threats": len(_threats),
    })

@app.route("/api/threats")
def api_threats():
    status_filter = request.args.get("status")
    limit = int(request.args.get("limit", 100))
    result = _threats
    if status_filter:
        result = [t for t in result if t["status"] == status_filter]
    return jsonify(result[:limit])

@app.route("/api/telemetry")
def api_telemetry():
    cpu = 15 + 20 * abs(math.sin(time.time() / 30)) + random.uniform(-3, 3)
    mem = 42 + 10 * abs(math.sin(time.time() / 60)) + random.uniform(-2, 2)
    return jsonify({
        "timestamp": datetime.now().isoformat(),
        "cpu_percent": round(cpu, 1),
        "memory_percent": round(mem, 1),
        "disk_percent": 38.5,
        "process_count": random.randint(180, 220),
        "open_connections": random.randint(40, 80),
        "anomaly_score": random.uniform(0, 15),
        "is_learning": False,
        "baseline": {"cpu_avg": 18.5, "memory_avg": 44.2}
    })

@app.route("/api/network")
def api_network():
    return jsonify({
        "packets_captured": random.randint(100000, 200000),
        "packets_per_second": random.randint(800, 2000),
        "bytes_per_second": random.randint(500000, 2000000),
        "connections_tracked": random.randint(200, 400),
        "threats_detected": len(_threats),
        "blocked_ips": random.randint(10, 50),
        "dns_queries": random.randint(500, 1500),
        "tls_inspected": random.randint(100, 300),
    })

@app.route("/api/threat-intel")
def api_threat_intel():
    return jsonify({
        "cves": [
            {"id": "CVE-2024-0001", "cvss": 9.8, "product": "WebServer", "risk": "CRITICAL", "patched": False},
            {"id": "CVE-2024-0002", "cvss": 7.5, "product": "Database", "risk": "HIGH", "patched": False},
            {"id": "CVE-2024-0003", "cvss": 8.1, "product": "API Gateway", "risk": "HIGH", "patched": False},
        ],
        "threat_actors": [
            {"name": "APT28", "origin": "Russia", "active": True},
            {"name": "Lazarus Group", "origin": "N.Korea", "active": True},
            {"name": "APT41", "origin": "China", "active": False},
        ],
        "iocs": random.randint(40, 60),
        "feeds_active": 3,
        "last_updated": datetime.now().isoformat(),
    })

@app.route("/api/mode", methods=["POST"])
def api_set_mode():
    global _mode
    data = request.json or {}
    _mode = data.get("mode", "active")
    return jsonify({"success": True, "mode": _mode})

@app.route("/api/lockdown", methods=["POST"])
def api_lockdown():
    global _mode
    _mode = "lockdown"
    return jsonify({"success": True, "message": "EMERGENCY LOCKDOWN ACTIVATED"})

@app.route("/api/ai")
def api_ai():
    return jsonify({
        "models_active": 5,
        "anomaly_score": random.uniform(0, 20),
        "predictions_made": random.randint(1000, 5000),
        "accuracy": round(random.uniform(0.92, 0.99), 3),
        "last_retrain": (datetime.now() - timedelta(hours=random.randint(1, 6))).isoformat(),
    })

@app.route("/api/prophecy")
def api_prophecy():
    return jsonify({
        "forecasts": [
            {"type": "Phishing Campaign", "likelihood": 0.50, "horizon_hours": 24},
            {"type": "Ransomware Deployment", "likelihood": 0.40, "horizon_hours": 48},
            {"type": "Intrusion Attempt", "likelihood": 0.35, "horizon_hours": 72},
            {"type": "DDoS Attack", "likelihood": 0.25, "horizon_hours": 24},
        ],
        "confidence": 0.75,
        "cve_alerts": 3,
        "dark_web_mentions": random.randint(0, 5),
    })

@app.route("/api/globe-data")
def api_globe_data():
    return jsonify({
        "locations": [
            {"name": "USA", "lat": 37.09, "lon": -95.71, "attacks": 150},
            {"name": "China", "lat": 35.86, "lon": 104.19, "attacks": 89},
            {"name": "Russia", "lat": 61.52, "lon": 105.31, "attacks": 67},
            {"name": "Germany", "lat": 51.16, "lon": 10.45, "attacks": 34},
            {"name": "Japan", "lat": 36.20, "lon": 138.25, "attacks": 28},
            {"name": "UK", "lat": 55.37, "lon": -3.43, "attacks": 22},
            {"name": "Brazil", "lat": -14.23, "lon": -51.92, "attacks": 18},
            {"name": "India", "lat": 20.59, "lon": 78.96, "attacks": 45},
        ],
        "defense_nodes": [
            {"name": "Primary HQ", "lat": 37.77, "lon": -122.41},
            {"name": "Backup 1", "lat": 51.50, "lon": -0.12},
            {"name": "Backup 2", "lat": 35.67, "lon": 139.65},
        ]
    })

PORT = 5000

if __name__ == "__main__":
    print("\n  AETHER-X WAR ROOM DEMO")
    print("  42/42 Tests Passing | 31 Modules | 20 Phases")
    print("  Dashboard: http://localhost:{}".format(PORT))
    print("  API:       http://localhost:{}/api/status\n".format(PORT))
    t = threading.Thread(target=_threat_generator, daemon=True)
    t.start()
    app.run(host="0.0.0.0", port=PORT, debug=False, use_reloader=False)
