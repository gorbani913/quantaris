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
    max_markets_per_exchange: int = 3
    preferred_quotes: tuple[str, ...] = ("USD", "USDT", "USDC")
    min_quote_volume: str = "0"
    max_min_notional: str = "200"
    discovery_interval_seconds: int = 900
    ingress_queue_size: int = 1024
    history_queue_size: int = 4096
    queue_max_bytes: int = 64 * 1024**2
    history_max_bytes: int = 5 * 1024**3
    disk_min_free_bytes: int = 256 * 1024**2
    checkpoint_seconds: int = 30

    def __post_init__(self) -> None:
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
        if not 1 <= self.max_markets_per_exchange <= 10:
            raise ValueError("subscription budget must be 1..10 markets per venue")
        if not self.preferred_quotes or any(
            not value.isalnum() or not value.isupper() for value in self.preferred_quotes
        ):
            raise ValueError("quotes must be explicit uppercase asset identifiers")
        from .domain import exact

        exact(self.min_quote_volume)
        exact(self.max_min_notional, positive=True)
        if not 60 <= self.discovery_interval_seconds <= 86400:
            raise ValueError("discovery interval must be 60..86400 seconds")
        if not 1 <= self.ingress_queue_size <= 10000 or not 2 <= self.history_queue_size <= 10000:
            raise ValueError("invalid queue event budget")
        if not 1024 <= self.queue_max_bytes <= 256 * 1024**2:
            raise ValueError("invalid queue byte budget")
        if (
            self.history_max_bytes < 1024**2
            or self.disk_min_free_bytes < 0
            or not 1 <= self.checkpoint_seconds <= 300
        ):
            raise ValueError("invalid persistence capacity or checkpoint settings")

    @classmethod
    def from_env(cls) -> "Settings":
        return cls(
            mode=os.getenv("QUANTARIS_MODE", "MARKET_DATA_ONLY"),
            source=os.getenv("QUANTARIS_SOURCE", "public"),
            db=os.getenv("QUANTARIS_DB", "data/market.sqlite3"),
            stale_ms=int(os.getenv("QUANTARIS_STALE_MS", "5000")),
            retention_days=int(os.getenv("QUANTARIS_RETENTION_DAYS", "7")),
            host=os.getenv("QUANTARIS_HOST", "127.0.0.1"),
            port=int(os.getenv("QUANTARIS_PORT", "8000")),
            max_markets_per_exchange=int(os.getenv("QUANTARIS_MARKETS_PER_EXCHANGE", "3")),
            preferred_quotes=tuple(
                value.strip() for value in os.getenv("QUANTARIS_QUOTES", "USD,USDT,USDC").split(",")
            ),
            min_quote_volume=os.getenv("QUANTARIS_MIN_QUOTE_VOLUME", "0"),
            max_min_notional=os.getenv("QUANTARIS_MAX_MIN_NOTIONAL", "200"),
            discovery_interval_seconds=int(os.getenv("QUANTARIS_DISCOVERY_SECONDS", "900")),
            ingress_queue_size=int(os.getenv("QUANTARIS_INGRESS_QUEUE", "1024")),
            history_queue_size=int(os.getenv("QUANTARIS_HISTORY_QUEUE", "4096")),
            queue_max_bytes=int(os.getenv("QUANTARIS_QUEUE_MAX_BYTES", str(64 * 1024**2))),
            history_max_bytes=int(os.getenv("QUANTARIS_HISTORY_MAX_BYTES", str(5 * 1024**3))),
            disk_min_free_bytes=int(os.getenv("QUANTARIS_DISK_MIN_FREE_BYTES", str(256 * 1024**2))),
            checkpoint_seconds=int(os.getenv("QUANTARIS_CHECKPOINT_SECONDS", "30")),
        )
