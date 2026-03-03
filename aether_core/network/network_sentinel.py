"""
AETHER-X Network Sentinel
Minimal implementation sufficient for tests and core features
"""

import os
import time
import logging
from datetime import datetime
from typing import Dict, List, Any, Optional, Set
from collections import defaultdict, deque
import re
import ipaddress

logger = logging.getLogger("AETHER-X.Network")

from .firewall import FirewallManager
from aether_core.utils.event_logger import get_event_logger
import json
import sqlite3
import threading

try:
    import redis as redis_lib
except Exception:
    redis_lib = None


class NetworkSentinel:
    def __init__(self, config):
        self.config = config
        self.is_running = False
        self.threats: List[Dict[str, Any]] = []
        self.blocked_ips: Set[str] = set()
        self.recent_actions: deque = deque(maxlen=200)
        self._ip_windows: Dict[str, deque] = defaultdict(deque)
        self.rate_limit = getattr(self.config.phase2, "rate_limit", 1000)
        self.rate_window = getattr(self.config.phase2, "rate_window", 1)
        self._alert_severity_threshold = getattr(self.config.phase2, "alert_severity_threshold", 2)
        self._block_dest_on_alert = getattr(self.config.phase2, "block_dest_on_alert", False)
        self.firewall = FirewallManager()
        self.event_logger = get_event_logger()
        self._eve_path = getattr(self.config.phase2, "suricata_eve_path", "") or os.getenv("AETHER_SURICATA_EVE", "")
        self._reputation_file = getattr(self.config.phase2, "reputation_file", "")
        self._reputation_set: Set[str] = set()
        self._redis = None
        if getattr(self.config.phase2, "redis_blocklist_enabled", False) and redis_lib is not None:
            try:
                self._redis = redis_lib.Redis(
                    host=self.config.redis.host,
                    port=self.config.redis.port,
                    db=self.config.redis.db,
                    password=self.config.redis.password or None,
                    socket_timeout=1,
                )
            except Exception:
                self._redis = None
        if self._reputation_file and os.path.exists(self._reputation_file):
            self._load_reputation()
        self._block_expirations: Dict[str, float] = {}
        self._alert_last_map: Dict[str, float] = {}
        self._alert_counts: Dict[str, int] = {}
        self._alert_summary_last: Dict[str, float] = {}
        self._policy_hits: Dict[str, int] = {}
        self._bucket_by_sig: Dict[str, int] = {}
        self._bucket_by_src: Dict[str, int] = {}
        self._summary_window_start: Optional[float] = None
        self._ip_rate_limit_overrides: Dict[str, tuple] = {}
        self._ioc_provenance: Dict[str, str] = {}
        self.metrics: Dict[str, int] = {
            "blocks_total": 0,
            "blocks_threshold": 0,
            "blocks_policy": 0,
            "dedupe_suppressed": 0,
            "summaries_emitted": 0,
            "allowlist_skips": 0,
        }
        self._db_path = os.path.join(os.getcwd(), "data", "aether_blocks.db")
        if getattr(self.config.phase2, "persist_local_blocks", False):
            self._init_persistence()
            self._load_persisted_blocks()
        logger.info("Network Sentinel initialized")

    async def start(self):
        self.is_running = True
        logger.info("Network Sentinel started")
        if getattr(self.config.phase2, "threat_feeds_enabled", False):
            try:
                self._feeds_thread = threading.Thread(target=self._feeds_loop, daemon=True)
                self._feeds_thread.start()
            except Exception as e:
                logger.warning(f"Failed to start threat feeds loop: {e}")

    async def stop(self):
        self.is_running = False
        logger.info("Network Sentinel stopped")

    def _track_ip_activity(self, ip: str):
        now = time.time()
        window = self._ip_windows[ip]
        window.append(now)
        cutoff = now - self.rate_window
        while window and window[0] < cutoff:
            window.popleft()

    def _is_ip_rate_limited(self, ip: str) -> bool:
        limit = self.rate_limit
        window = self.rate_window
        if ip in self._ip_rate_limit_overrides:
            limit, window = self._ip_rate_limit_overrides[ip]
        # Purge old entries based on effective window
        now = time.time()
        window_deque = self._ip_windows[ip]
        cutoff = now - window
        while window_deque and window_deque[0] < cutoff:
            window_deque.popleft()
        return len(window_deque) >= limit

    def block_ip(self, ip: str, ttl_override: Optional[int] = None) -> bool:
        ok = self.firewall.block_ip(ip)
        if ok:
            self.blocked_ips.add(ip)
            ttl = int(ttl_override) if ttl_override is not None else int(self.config.phase2.block_ttl_seconds or 0)
            if ttl > 0:
                self._block_expirations[ip] = time.time() + ttl
            if getattr(self.config.phase2, "persist_local_blocks", False):
                try:
                    self._persist_block(ip, ttl)
                except Exception:
                    pass
            if self._redis:
                try:
                    self._redis.sadd("aether:blocked_ips", ip)
                    if getattr(self.config.phase2, "redis_persist_blocks", False) and ttl > 0:
                        try:
                            self._redis.set(f"aether:block:ip:{ip}", "1", ex=ttl)
                        except Exception:
                            pass
                except Exception as e:
                    logger.warning(f"Failed to store IP in Redis: {e}")
            self.metrics["blocks_total"] += 1
            evt = {
                "timestamp": datetime.now().isoformat(),
                "ip": ip,
                "reason": "manual_block",
            }
            self.event_logger.write("network", "info", "ip_blocked", evt)
            self.recent_actions.append({"timestamp": evt["timestamp"], "action": "block_ip", "ip": ip})
        return ok

    def unblock_ip(self, ip: str) -> bool:
        ok = self.firewall.unblock_ip(ip)
        if ok and ip in self.blocked_ips:
            self.blocked_ips.remove(ip)
            if getattr(self.config.phase2, "persist_local_blocks", False):
                try:
                    self._persist_unblock(ip)
                except Exception:
                    pass
            evt = {
                "timestamp": datetime.now().isoformat(),
                "ip": ip,
                "reason": "manual_unblock",
            }
            self.event_logger.write("network", "info", "ip_unblocked", evt)
            self.recent_actions.append({"timestamp": evt["timestamp"], "action": "unblock_ip", "ip": ip})
        return ok

    def is_blocked(self, ip: str) -> bool:
        return ip in self.blocked_ips

    def _purge_expired_blocks(self):
        if not self._block_expirations:
            return
        now = time.time()
        to_remove = [ip for ip, exp in list(self._block_expirations.items()) if exp <= now]
        for ip in to_remove:
            self._block_expirations.pop(ip, None)
            if ip in self.blocked_ips:
                self.blocked_ips.remove(ip)
                try:
                    self.firewall.unblock_ip(ip)
                except Exception:
                    pass

    def get_blocked_ips(self) -> List[str]:
        self._purge_expired_blocks()
        if self._redis:
            try:
                redis_ips = self._redis.smembers("aether:blocked_ips")
                for ip in redis_ips or []:
                    ip_str = ip.decode() if isinstance(ip, bytes) else ip
                    # If using redis-persisted TTLs, only include still-live keys
                    if getattr(self.config.phase2, "redis_persist_blocks", False):
                        try:
                            exists = bool(self._redis.exists(f"aether:block:ip:{ip_str}"))
                            if exists:
                                self.blocked_ips.add(ip_str)
                            else:
                                try:
                                    self._redis.srem("aether:blocked_ips", ip_str)
                                except Exception:
                                    pass
                        except Exception:
                            self.blocked_ips.add(ip_str)
                    else:
                        self.blocked_ips.add(ip_str)
            except Exception as e:
                logger.warning(f"Failed to sync blocked IPs from Redis: {e}")
        return list(self.blocked_ips)

    def get_threats(self) -> List[Dict[str, Any]]:
        return self.threats[-100:]

    def get_actions(self, n: int = 20) -> List[Dict[str, Any]]:
        return list(self.recent_actions)[-n:]

    def get_recent_summaries(self, n: int = 10) -> List[Dict[str, Any]]:
        return [t for t in self.threats if t.get("reason") in ("suricata_alert_summary", "suricata_window_summary")][-n:]

    def get_policy_stats(self) -> Dict[str, Any]:
        return {"hits": dict(self._policy_hits)}

    def get_expiring_blocks(self, n: int = 50) -> List[Dict[str, Any]]:
        items = []
        for ip, exp in list(self._block_expirations.items())[:n]:
            items.append({"ip": ip, "expires_at": datetime.fromtimestamp(exp).isoformat()})
        return items

    def get_ioc_overview(self, limit: int = 200) -> Dict[str, Any]:
        out = []
        for ip, prov in list(self._ioc_provenance.items())[:limit]:
            out.append({"indicator": ip, "provenance": prov, "tags": self._get_ioc_tags(ip)})
        return {"count": len(self._ioc_provenance), "sample": out}

    def get_dynamic_policies(self) -> List[Dict[str, Any]]:
        """Return dynamic policies based on current IOCs"""
        policies = []
        for ip, provenance in list(self._ioc_provenance.items())[:100]:  # Limit to prevent overwhelming response
            tags = self._get_ioc_tags(ip)
            policy = {
                "type": "ioc_block",
                "indicator": ip,
                "provenance": provenance,
                "tags": tags,
                "action": "block",
                "priority": "high" if "malware" in tags or "c2" in tags else "medium",
                "created_at": datetime.now().isoformat(),
                "ttl_seconds": getattr(self.config.phase2, "ioc_block_ttl_seconds", 86400)
            }
            policies.append(policy)
        return policies

    def set_ioc_block_enabled(self, enabled: bool) -> bool:
        """Toggle IOC blocking functionality"""
        try:
            # This would typically update a config flag
            # For now, we'll simulate by updating the config object
            if hasattr(self.config.phase2, 'ioc_block_enabled'):
                self.config.phase2.ioc_block_enabled = enabled
            else:
                # Add the attribute if it doesn't exist
                setattr(self.config.phase2, 'ioc_block_enabled', enabled)
            
            # Log the change
            evt = {
                "timestamp": datetime.now().isoformat(),
                "action": "ioc_block_toggle",
                "enabled": enabled,
                "reason": "api_request"
            }
            self.event_logger.write("network", "info", "ioc_block_toggle", evt)
            self.recent_actions.append({"timestamp": evt["timestamp"], "action": "ioc_block_toggle", "enabled": enabled})
            
            return enabled
        except Exception as e:
            logger.error(f"Failed to toggle IOC block: {e}")
            return not enabled  # Return opposite to indicate failure

    def _get_ioc_tags(self, ip: str) -> List[str]:
        """Get tags for an IOC based on its characteristics"""
        tags = []
        
        # Add basic tags based on provenance
        provenance = self._ioc_provenance.get(ip, "")
        if "feed" in provenance:
            tags.append("threat_feed")
        elif "manual" in provenance:
            tags.append("manual")
        
        # Add tags based on IP characteristics
        try:
            ip_obj = ipaddress.ip_address(ip)
            if ip_obj.is_private:
                tags.append("private")
            elif ip_obj.is_multicast:
                tags.append("multicast")
            elif ip_obj.is_loopback:
                tags.append("loopback")
            else:
                tags.append("public")
                
            # Check for common malicious ranges (simplified)
            if ip_obj.version == 4:
                first_octet = int(ip.split('.')[0])
                if first_octet in [0, 10, 127, 169, 192, 198, 203, 224, 240, 255]:
                    tags.append("reserved")
                else:
                    tags.append("routable")
        except Exception:
            tags.append("invalid")
        
        # Add reputation-based tags
        if ip in self._reputation_set:
            tags.append("reputation")
            tags.append("malicious")
        
        # Add activity-based tags
        if ip in self.blocked_ips:
            tags.append("blocked")
        
        return tags

    def get_prom_stats(self) -> str:
        s = self.get_stats()
        lines = []
        lines.append("# HELP aether_sentinel_blocked_total Total blocked IPs (current count)")
        lines.append("# TYPE aether_sentinel_blocked_total gauge")
        lines.append(f"aether_sentinel_blocked_total {s.get('blocked',0)}")
        lines.append("# HELP aether_sentinel_threats_total Total threats observed (counter-like)")
        lines.append("# TYPE aether_sentinel_threats_total gauge")
        lines.append(f"aether_sentinel_threats_total {s.get('threats',0)}")
        m = s.get("metrics",{})
        for k in ("blocks_total","blocks_threshold","blocks_policy","dedupe_suppressed","summaries_emitted","allowlist_skips"):
            lines.append(f"# HELP aether_sentinel_{k} {k.replace('_',' ')}")
            lines.append("# TYPE aether_sentinel_{} counter".format(k))
            lines.append(f"aether_sentinel_{k} {m.get(k,0)}")
        return "\n".join(lines) + "\n"

    def _record_bucket(self, src_ip: Optional[str], signature: Optional[str]):
        window = int(getattr(self.config.phase2, "alert_summary_window_seconds", 0) or 0)
        if window <= 0:
            return
        now_ts = time.time()
        if self._summary_window_start is None:
            self._summary_window_start = now_ts
        # Roll window
        if now_ts - self._summary_window_start >= window:
            # Emit bucket summary
            top_sigs = sorted(self._bucket_by_sig.items(), key=lambda x: x[1], reverse=True)[:5]
            top_srcs = sorted(self._bucket_by_src.items(), key=lambda x: x[1], reverse=True)[:5]
            summary = {
                "timestamp": datetime.now().isoformat(),
                "reason": "suricata_window_summary",
                "window_seconds": window,
                "counts": {
                    "total": sum(self._bucket_by_sig.values()),
                    "by_signature": top_sigs,
                    "by_source": top_srcs,
                },
            }
            self.threats.append(summary)
            self.event_logger.write("network", "info", "suricata_window_summary", summary)
            if self._redis and getattr(self.config.phase2, "redis_persist_summaries", False):
                try:
                    self._redis.lpush("aether:alert_summaries", json.dumps(summary))
                    self._redis.ltrim("aether:alert_summaries", 0, 999)
                except Exception:
                    pass
            # Reset window
            self._bucket_by_sig.clear()
            self._bucket_by_src.clear()
            self._summary_window_start = now_ts
        # Increment current bucket
        if signature:
            self._bucket_by_sig[signature] = self._bucket_by_sig.get(signature, 0) + 1
        if src_ip:
            self._bucket_by_src[src_ip] = self._bucket_by_src.get(src_ip, 0) + 1

    def _process_eve_line(self, line: str):
        try:
            obj = json.loads(line.strip())
        except Exception:
            return
        event_type = obj.get("event_type")
        if event_type != "alert":
            return
        src_ip = obj.get("src_ip")
        dest_ip = obj.get("dest_ip")
        severity = obj.get("alert", {}).get("severity", 1)
        sig = obj.get("alert", {}).get("signature", "")
        # Always record into bucket, even if deduped
        self._record_bucket(src_ip, sig)
        key = f"{src_ip}|{dest_ip}|{sig}"
        dedupe_window = int(getattr(self.config.phase2, "alert_dedupe_window_seconds", 0) or 0)
        now_ts = time.time()
        if dedupe_window > 0:
            last_ts = self._alert_last_map.get(key)
            if last_ts and now_ts - last_ts < dedupe_window:
                self._alert_counts[key] = self._alert_counts.get(key, 1) + 1
                last_sum = self._alert_summary_last.get(key, 0)
                if now_ts - last_sum >= dedupe_window:
                    count = self._alert_counts.get(key, 2)
                    summary = {
                        "timestamp": datetime.now().isoformat(),
                        "source": src_ip,
                        "dest": dest_ip,
                        "signature": sig,
                        "count": count,
                        "reason": "suricata_alert_summary",
                    }
                    self.threats.append(summary)
                    self.event_logger.write("network", "info", "suricata_alert_summary", summary)
                    if self._redis and getattr(self.config.phase2, "redis_persist_summaries", False):
                        try:
                            self._redis.lpush("aether:alert_summaries", json.dumps(summary))
                            self._redis.ltrim("aether:alert_summaries", 0, 999)
                        except Exception:
                            pass
                    self._alert_summary_last[key] = now_ts
                    self._alert_counts[key] = 0
                # Refresh TTL on deduped hit if blocked and TTL active
                ttl = int(self.config.phase2.block_ttl_seconds or 0)
                if ttl > 0 and src_ip in self.blocked_ips:
                    self._block_expirations[src_ip] = time.time() + ttl
                    if self._redis and getattr(self.config.phase2, "redis_persist_blocks", False):
                        try:
                            self._redis.set(f"aether:block:ip:{src_ip}", "1", ex=ttl)
                        except Exception:
                            pass
                self.metrics["dedupe_suppressed"] += 1
                return
            self._alert_last_map[key] = now_ts
            self._alert_counts.setdefault(key, 1)

        policy_force_block_dest = False
        ttl_override = None
        effective_threshold = self._alert_severity_threshold
        if getattr(self.config.phase2, "ioc_block_enabled", False) and src_ip and src_ip in self._reputation_set:
            effective_threshold = 1
            ttl_ioc = int(getattr(self.config.phase2, "ioc_block_ttl_seconds", 86400) or 86400)
            if ttl_ioc > 0:
                ttl_override = ttl_ioc

        # Allowlist / denylist precedence
        try:
            if self.config.phase2.allowlist:
                for entry in self.config.phase2.allowlist:
                    try:
                        if ipaddress.ip_address(src_ip) in ipaddress.ip_network(entry, strict=False):
                            self.metrics["allowlist_skips"] += 1
                            return
                    except Exception:
                        continue
        except Exception:
            pass
        try:
            if self.config.phase2.denylist:
                for entry in self.config.phase2.denylist:
                    try:
                        if ipaddress.ip_address(src_ip) in ipaddress.ip_network(entry, strict=False):
                            if src_ip not in self.blocked_ips:
                                self.metrics["blocks_policy"] += 1
                            self.block_ip(src_ip, ttl_override=ttl_override)
                            return
                    except Exception:
                        continue
        except Exception:
            pass
        if getattr(self.config.phase2, "signature_policies", None):
            try:
                for pol in self.config.phase2.signature_policies:
                    pat = pol.get("pattern")
                    if not pat:
                        continue
                    matched = False
                    if pol.get("regex", False):
                        try:
                            if re.search(pat, sig or "", re.I):
                                matched = True
                        except Exception:
                            pass
                    else:
                        if pat.lower() in (sig or "").lower():
                            matched = True
                    if matched:
                        self._policy_hits[pat] = self._policy_hits.get(pat, 0) + 1
                        action = pol.get("action", "")
                        # Back-compat: raise_severity supported but not required
                        min_sev = int(pol.get("min_severity", 0) or 0)
                        if action == "raise_severity" and min_sev > 0 and severity < min_sev:
                            severity = min_sev
                        # New: override threshold for block decision
                        if "threshold" in pol:
                            try:
                                effective_threshold = int(pol.get("threshold", effective_threshold))
                            except Exception:
                                pass
                        # Dest block directive
                        if action == "block_dest" or pol.get("block_dest", False):
                            policy_force_block_dest = True
                        # TTL override
                        ttl_over = int(pol.get("block_ttl_seconds", 0) or 0)
                        if ttl_over > 0:
                            ttl_override = ttl_over
                        # Rate limit override
                        if "rate_limit" in pol or "rate_window" in pol:
                            rl = int(pol.get("rate_limit", self.rate_limit))
                            rw = int(pol.get("rate_window", self.rate_window))
                            if src_ip:
                                self._ip_rate_limit_overrides[src_ip] = (rl, rw)
                        # Tag-only action: do not block regardless
                        if action == "tag_only":
                            evt = {
                                "timestamp": datetime.now().isoformat(),
                                "source": src_ip,
                                "dest": dest_ip,
                                "signature": sig,
                                "severity": severity,
                                "reason": "suricata_alert_tagged",
                                "policy": pat,
                            }
                            self.threats.append(evt)
                            self.event_logger.write("network", "info", "suricata_alert_tagged", evt)
                            return
                        break
            except Exception:
                pass
        evt = {
            "timestamp": datetime.now().isoformat(),
            "source": src_ip,
            "dest": dest_ip,
            "signature": sig,
            "severity": severity,
            "reason": "suricata_alert",
        }
        self.threats.append(evt)
        self.event_logger.write("network", "warn", "suricata_alert", evt)
        threshold = effective_threshold
        if severity >= threshold and src_ip:
            before = src_ip in self.blocked_ips
            self.block_ip(src_ip, ttl_override=ttl_override)
            if not before:
                self.metrics["blocks_threshold"] += 1
            self.recent_actions.append({
                "timestamp": datetime.now().isoformat(),
                "action": "block_ip",
                "ip": src_ip,
                "reason": "suricata_alert"
            })
        if severity >= threshold and (self._block_dest_on_alert or policy_force_block_dest) and dest_ip:
            if dest_ip not in self.blocked_ips:
                self.block_ip(dest_ip, ttl_override=ttl_override)
                self.recent_actions.append({
                    "timestamp": datetime.now().isoformat(),
                    "action": "block_ip",
                    "ip": dest_ip,
                    "reason": "suricata_alert_dest"
                })

    def process_eve_file(self, file_path: str):
        try:
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                for line in f:
                    if not line:
                        continue
                    self._process_eve_line(line)
        except Exception as e:
            logger.error(f"Error processing EVE file {file_path}: {e}")

    def get_stats(self) -> Dict[str, Any]:
        return {
            "blocked": len(self.get_blocked_ips()),
            "threats": len(self.threats),
            "rate_limit": self.rate_limit,
            "rate_window": self.rate_window,
            "reputation_size": len(self._reputation_set),
            "metrics": self.metrics,
        }

    def _init_persistence(self):
        try:
            base = os.path.dirname(self._db_path)
            os.makedirs(base, exist_ok=True)
            conn = sqlite3.connect(self._db_path)
            with conn:
                conn.execute("""CREATE TABLE IF NOT EXISTS blocks (
                    ip TEXT PRIMARY KEY,
                    created_at REAL NOT NULL,
                    expires_at REAL
                )""")
            conn.close()
        except Exception:
            pass

    def _persist_block(self, ip: str, ttl: int):
        try:
            conn = sqlite3.connect(self._db_path)
            now = time.time()
            exp = now + ttl if ttl and ttl > 0 else None
            with conn:
                conn.execute("INSERT OR REPLACE INTO blocks (ip, created_at, expires_at) VALUES (?, ?, ?)",
                             (ip, now, exp))
            conn.close()
        except Exception:
            pass

    def _persist_unblock(self, ip: str):
        try:
            conn = sqlite3.connect(self._db_path)
            with conn:
                conn.execute("DELETE FROM blocks WHERE ip = ?", (ip,))
            conn.close()
        except Exception:
            pass

    def _load_persisted_blocks(self):
        try:
            conn = sqlite3.connect(self._db_path)
            now = time.time()
            rows = []
            with conn:
                rows = list(conn.execute("SELECT ip, expires_at FROM blocks"))
            conn.close()
            for ip, exp in rows:
                if exp is not None and exp <= now:
                    # expired; best-effort cleanup
                    try:
                        self._persist_unblock(ip)
                    except Exception:
                        pass
                    continue
                self.blocked_ips.add(ip)
                if exp:
                    self._block_expirations[ip] = exp
        except Exception:
            pass

    def _feeds_loop(self):
        try:
            from aether_core.intel import feeds
        except Exception:
            return
        interval = int(getattr(self.config.phase2, "threat_feeds_interval_seconds", 3600) or 3600)
        limit = int(getattr(self.config.phase2, "threat_feeds_limit", 20000) or 20000)
        while self.is_running:
            try:
                a, o = feeds.run_feeds_once()
                iocs = feeds.load_iocs()
                if iocs:
                    # Cap reputation set growth
                    count = 0
                    for ind in iocs:
                        if count >= limit:
                            break
                        self._reputation_set.add(ind)
                        if ind not in self._ioc_provenance:
                            self._ioc_provenance[ind] = "feed"
                        count += 1
                # Sleep with jitter
                time.sleep(max(60, interval))
            except Exception:
                time.sleep(300)

    def _load_reputation(self):
        try:
            with open(self._reputation_file, "r", encoding="utf-8", errors="ignore") as f:
                for line in f:
                    ip = line.strip()
                    if ip:
                        self._reputation_set.add(ip)
        except Exception:
            pass
