import os
import json
import logging
from datetime import datetime, timezone
from typing import Dict, Any, Optional
from threading import Lock
import socket

logger = logging.getLogger("AETHER-X.EventLogger")

class _GELFEmitter:
    def __init__(self):
        self._host = os.getenv("AETHER_GELF_HOST", "")
        self._port = int(os.getenv("AETHER_GELF_PORT", "12201"))
        self._sock = None
        if self._host:
            try:
                self._sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            except Exception:
                self._sock = None
    def emit(self, record: Dict[str, Any]):
        if not self._sock:
            return
        try:
            data = {
                "version": "1.1",
                "host": os.getenv("AETHER_NODE","aether"),
                "short_message": record.get("event_type","event"),
                "timestamp": datetime.now(timezone.utc).timestamp(),
                "level": 6,
                "_subsystem": record.get("subsystem"),
                "_details": record.get("details"),
            }
            raw = json.dumps(data).encode("utf-8")
            self._sock.sendto(raw, (self._host, self._port))
        except Exception:
            pass

class _OTelEmitter:
    def __init__(self):
        try:
            from opentelemetry import metrics
            from opentelemetry.sdk.metrics import MeterProvider
            from opentelemetry.sdk.metrics.export import PeriodicExportingMetricReader
            from opentelemetry.exporter.otlp.proto.http.metric_exporter import OTLPMetricExporter
            endpoint = os.getenv("OTEL_EXPORTER_OTLP_ENDPOINT","")
            if not endpoint:
                self._enabled = False
                return
            exporter = OTLPMetricExporter(endpoint=endpoint)
            reader = PeriodicExportingMetricReader(exporter)
            provider = MeterProvider(metric_readers=[reader])
            metrics.set_meter_provider(provider)
            meter = metrics.get_meter("aether")
            self._counter = meter.create_counter("aether_events_total")
            self._enabled = True
        except Exception:
            self._enabled = False
            self._counter = None
    def emit(self, record: Dict[str, Any]):
        if not self._enabled or not self._counter:
            return
        try:
            attrs = {"subsystem": record.get("subsystem"), "level": record.get("level")}
            self._counter.add(1, attributes=attrs)
        except Exception:
            pass


class EventLogger:
    _instance = None
    _lock = Lock()

    def __new__(cls, log_path: Optional[str] = None):
        with cls._lock:
            if cls._instance is None:
                cls._instance = super().__new__(cls)
                cls._instance._init(log_path)
        return cls._instance

    def _init(self, log_path: Optional[str]):
        base = os.path.join(os.getcwd(), "logs")
        os.makedirs(base, exist_ok=True)
        self._gelf = _GELFEmitter()
        self._otel = _OTelEmitter()
        self.log_file = log_path or os.path.join(base, "security_events.jsonl")

    def write(self, subsystem: str, level: str, event_type: str, details: Dict[str, Any]):
        rec = {
            "ts": datetime.now(timezone.utc).isoformat(),
            "subsystem": subsystem,
            "level": level.lower(),
            "event_type": event_type,
            "details": details,
            "schema": "aether_log_v1",
        }
        try:
            self._rotate_if_needed()
            with open(self.log_file, "a", encoding="utf-8") as f:
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
            try:
                self._gelf.emit(rec)
            except Exception:
                pass
            try:
                self._otel.emit(rec)
            except Exception:
                pass
        except Exception as e:
            logger.error(f"Failed to write event: {e}")

    def _rotate_if_needed(self):
        try:
            max_bytes = int(os.getenv("AETHER_LOG_MAX_BYTES", "10485760"))
            if os.path.exists(self.log_file) and os.path.getsize(self.log_file) >= max_bytes:
                base, ext = os.path.splitext(self.log_file)
                ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
                new_name = f"{base}.{ts}{ext or '.jsonl'}"
                os.replace(self.log_file, new_name)
        except Exception:
            pass

def get_event_logger() -> EventLogger:
    return EventLogger()
