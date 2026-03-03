import os
import time
import hmac
import json
import base64
import hashlib
import sqlite3

_DB = os.path.join(os.getcwd(), "data", "aether_rbac.db")

def _init():
    os.makedirs(os.path.dirname(_DB), exist_ok=True)
    conn = sqlite3.connect(_DB)
    with conn:
        conn.execute("CREATE TABLE IF NOT EXISTS keys (id INTEGER PRIMARY KEY, kid TEXT NOT NULL, secret TEXT NOT NULL, created REAL NOT NULL)")
    conn.close()

def _current():
    _init()
    s = os.getenv("AETHER_RBAC_SECRET","")
    if s:
        return {"kid":"env", "secret": s.encode()}
    conn = sqlite3.connect(_DB)
    row = None
    with conn:
        row = conn.execute("SELECT kid, secret FROM keys ORDER BY id DESC LIMIT 1").fetchone()
        if not row:
            sec = base64.urlsafe_b64encode(os.urandom(32)).decode()
            kid = base64.urlsafe_b64encode(os.urandom(8)).decode()
            conn.execute("INSERT INTO keys (kid, secret, created) VALUES (?, ?, ?)", (kid, sec, time.time()))
            row = (kid, sec)
    conn.close()
    return {"kid": row[0], "secret": row[1].encode()}

def rotate_key():
    _init()
    conn = sqlite3.connect(_DB)
    with conn:
        sec = base64.urlsafe_b64encode(os.urandom(32)).decode()
        kid = base64.urlsafe_b64encode(os.urandom(8)).decode()
        conn.execute("INSERT INTO keys (kid, secret, created) VALUES (?, ?, ?)", (kid, sec, time.time()))
    conn.close()
    return kid

def jwks():
    _init()
    conn = sqlite3.connect(_DB)
    rows = []
    with conn:
        rows = list(conn.execute("SELECT kid, secret FROM keys ORDER BY id DESC LIMIT 5"))
    conn.close()
    keys = []
    for kid, sec in rows:
        keys.append({"kty":"oct","kid":kid,"k":sec})
    return {"keys": keys}

def issue_token(scopes=None, ttl_seconds=3600):
    scopes = scopes or ["admin"]
    cur = _current()
    header = {"alg":"HS256","typ":"JWT","kid": cur["kid"]}
    payload = {"iat": int(time.time()), "exp": int(time.time()+ttl_seconds), "scopes": scopes}
    h = base64.urlsafe_b64encode(json.dumps(header).encode()).rstrip(b"=")
    p = base64.urlsafe_b64encode(json.dumps(payload).encode()).rstrip(b"=")
    msg = b".".join([h,p])
    sig = base64.urlsafe_b64encode(hmac.new(cur["secret"], msg, hashlib.sha256).digest()).rstrip(b"=")
    return b".".join([h,p,sig]).decode()

def _secret_by_kid(kid: str):
    if kid == "env":
        return _current()["secret"]
    conn = sqlite3.connect(_DB)
    row = None
    with conn:
        row = conn.execute("SELECT secret FROM keys WHERE kid=? ORDER BY id DESC LIMIT 1", (kid,)).fetchone()
    conn.close()
    if row:
        return row[0].encode()
    return _current()["secret"]

def verify_token(token, required_scope=None):
    try:
        parts = token.split(".")
        if len(parts) != 3:
            return False
        h,p,s = parts
        header = json.loads(base64.urlsafe_b64decode(h + "==").decode())
        kid = header.get("kid","")
        secret = _secret_by_kid(kid) if kid else _current()["secret"]
        msg = (h+"."+p).encode()
        sig = base64.urlsafe_b64decode(s + "==")
        if not hmac.compare_digest(hmac.new(secret, msg, hashlib.sha256).digest(), sig):
            return False
        payload = json.loads(base64.urlsafe_b64decode(p + "==").decode())
        if int(time.time()) > int(payload.get("exp",0)):
            return False
        if required_scope:
            scopes = payload.get("scopes",[])
            if required_scope not in scopes:
                return False
        return True
    except Exception:
        return False
