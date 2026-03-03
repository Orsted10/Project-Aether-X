import urllib.request, json

PORT = 5000
BASE = "http://localhost:{}".format(PORT)

tests = [
    BASE + "/",
    BASE + "/api/status",
    BASE + "/api/threats",
    BASE + "/api/threat-intel",
    BASE + "/api/telemetry",
    BASE + "/api/network",
    BASE + "/api/prophecy",
    BASE + "/api/globe-data",
]

print("Testing AETHER-X API on port {}...\n".format(PORT))
all_ok = True
for url in tests:
    try:
        r = urllib.request.urlopen(url, timeout=5)
        body = r.read()
        if url.endswith("/api/status"):
            d = json.loads(body)
            print("OK  {} -> {} | name={} score={} threats={}".format(
                url, r.status, d.get("name"), d.get("normalcy_score"), d.get("total_threats")))
        elif url.endswith("/api/threats"):
            d = json.loads(body)
            print("OK  {} -> {} | {} threats returned".format(url, r.status, len(d)))
        else:
            print("OK  {} -> {} ({} bytes)".format(url, r.status, len(body)))
    except urllib.error.HTTPError as e:
        print("ERR {} -> HTTP {}".format(url, e.code))
        all_ok = False
    except Exception as e:
        print("ERR {} -> {}".format(url, e))
        all_ok = False

print()
if all_ok:
    print("ALL ENDPOINTS OK - AETHER-X War Room is fully operational!")
    print("Open http://localhost:{} in your browser".format(PORT))
else:
    print("Some endpoints failed - check server logs")
