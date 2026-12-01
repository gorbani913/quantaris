"""Validated, fail-closed configuration. Environment files are never implicitly loaded."""
from dataclasses import dataclass
import os
from pathlib import Path


@dataclass(frozen=True)
class Settings:
    mode: str = "MARKET_DATA_ONLY"
    source: str = "public"
    db: str = "data/market.sqlite3"
    stale_ms: int = 5000
    retention_days: int = 7
    host: str = "127.0.0.1"
    port: int = 8000

    def __post_init__(self):
        if self.mode != "MARKET_DATA_ONLY":
            raise ValueError("Phase 1 permits MARKET_DATA_ONLY exclusively")
        if self.source not in {"public", "fixture"}:
            raise ValueError("source must be public or fixture")
        if self.host not in {"127.0.0.1", "::1", "localhost"}:
            raise ValueError("Phase 1 requires loopback binding")
        if not 1 <= self.port <= 65535 or not 100 <= self.stale_ms <= 60000:
            raise ValueError("invalid port or stale threshold")
        if not 1 <= self.retention_days <= 30:
            raise ValueError("retention must be 1..30 days")
        if self.db != ":memory:" and Path(self.db).suffix not in {".db", ".sqlite", ".sqlite3"}:
            raise ValueError("database must be a SQLite file")

    @classmethod
    def from_env(cls):
        return cls(
            mode=os.getenv("QUANTARIS_MODE", "MARKET_DATA_ONLY"),
            source=os.getenv("QUANTARIS_SOURCE", "public"),
            db=os.getenv("QUANTARIS_DB", "data/market.sqlite3"),
            stale_ms=int(os.getenv("QUANTARIS_STALE_MS", "5000")),
            retention_days=int(os.getenv("QUANTARIS_RETENTION_DAYS", "7")),
            host=os.getenv("QUANTARIS_HOST", "127.0.0.1"),
            port=int(os.getenv("QUANTARIS_PORT", "8000")),
        )
