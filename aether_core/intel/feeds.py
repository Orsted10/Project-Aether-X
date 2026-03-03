import os
import time
import json
import sqlite3
import urllib.request


def _db_path():
    base = os.path.join(os.getcwd(), "data")
    os.makedirs(base, exist_ok=True)
    return os.path.join(base, "aether_intel.db")


def _init_db():
    conn = sqlite3.connect(_db_path())
    with conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS iocs (
            indicator TEXT PRIMARY KEY,
            source TEXT NOT NULL,
            first_seen REAL NOT NULL
        )""")
    conn.close()


def store_iocs(indicators, source: str):
    _init_db()
    now = time.time()
    conn = sqlite3.connect(_db_path())
    with conn:
        for ind in indicators:
            try:
                conn.execute("INSERT OR IGNORE INTO iocs (indicator, source, first_seen) VALUES (?, ?, ?)",
                             (ind, source, now))
            except Exception:
                pass
    conn.close()


def load_iocs():
    _init_db()
    conn = sqlite3.connect(_db_path())
    rows = []
    with conn:
        rows = list(conn.execute("SELECT indicator FROM iocs"))
    conn.close()
    return [r[0] for r in rows]


def fetch_abuseipdb():
    key = os.getenv("AETHER_ABUSEIPDB_KEY","")
    if not key:
        return []
    url = "https://api.abuseipdb.com/api/v2/blacklist"
    req = urllib.request.Request(url, headers={"Key": key, "Accept": "application/json"})
    for delay in [1, 2, 4, 8]:
        try:
            with urllib.request.urlopen(req, timeout=10) as r:
                data = json.loads(r.read().decode("utf-8"))
                out = []
                for item in data.get("data", []):
                    ip = item.get("ipAddress") or item.get("ip") or ""
                    if ip:
                        out.append(ip)
                return out
        except Exception:
            time.sleep(delay)
    return []


def fetch_otx():
    key = os.getenv("AETHER_OTX_KEY","")
    if not key:
        return []
    url = "https://otx.alienvault.com/api/v1/pulses/subscribed"
    req = urllib.request.Request(url, headers={"X-OTX-API-KEY": key, "Accept": "application/json"})
    for delay in [1, 2, 4, 8]:
        try:
            with urllib.request.urlopen(req, timeout=10) as r:
                data = json.loads(r.read().decode("utf-8"))
                out = set()
                for p in data.get("results", []):
                    for i in p.get("indicators", []):
                        if i.get("type") in ("IPv4","IPv6","domain","hostname"):
                            v = i.get("indicator","")
                            if v:
                                out.add(v)
                return list(out)
        except Exception:
            time.sleep(delay)
    return []


def run_feeds_once():
    abs_list = fetch_abuseipdb()
    if abs_list:
        store_iocs(abs_list, "abuseipdb")
    otx_list = fetch_otx()
    if otx_list:
        store_iocs(otx_list, "otx")
    return len(abs_list), len(otx_list)
