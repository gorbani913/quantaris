"""Versioned read-only response contracts; decimals remain strings on the wire."""

from typing import Literal
from typing import Any
from pydantic import BaseModel, ConfigDict


class Health(BaseModel):
    application: Literal["quantaris"] = "quantaris"
    status: Literal["ok"]
    mode: Literal["MARKET_DATA_ONLY"]
    live_trading_enabled: Literal[False]


class Latency(BaseModel):
    p50_ms: float | None
    p95_ms: float | None
    p99_ms: float | None


class ExchangeState(BaseModel):
    exchange: str
    status: str
    markets_count: int
    messages: int
    errors: int
    reconnects: int
    rest_latency_ms: float | None
    ws_connect_latency_ms: float | None
    last_message_ms: int | None
    error: str | None
    latency: Latency
    latency_kind: Literal[
        "internal_processing_including_persistence", "internal_book_processing_excludes_async_commit"
    ]
    active_markets: list[str] = []
    active_count: int = 0
    metadata_errors: int = 0


class BookView(BaseModel):
    exchange: str
    symbol: str
    bids: list[tuple[str, str]]
    asks: list[tuple[str, str]]
    sequence: int | None
    received_time_ms: int
    exchange_time_ms: int | None
    stale: bool
    valid: bool
    reason: str
    durable: bool = False
    spread: str | None = None
    spread_bps: str | None = None
    bid_depth_quantity: str | None = None
    ask_depth_quantity: str | None = None
    bid_depth_notional: str | None = None
    ask_depth_notional: str | None = None
    depth_levels: int = 0
    depth_scope: str | None = None


class Resources(BaseModel):
    cpu_percent: float
    memory_bytes: int
    storage_bytes: int
    disk_free_bytes: int


class Status(BaseModel):
    stale_ms: int
    mode: Literal["MARKET_DATA_ONLY"]
    live_trading_enabled: Literal[False]
    source: Literal["public", "fixture"]
    started_at_ms: int
    now_ms: int
    exchanges: list[ExchangeState]
    books: list[BookView]
    alerts: list[str]
    processing_latency: Latency
    resources: Resources
    persistence: dict[str, Any] = {}
    ingress: dict[str, Any] = {}
    ingress_latency: dict[str, float | None] = {}
    catalog: dict[str, int] = {}


class CatalogMarket(BaseModel):
    model_config = ConfigDict(extra="allow")
    exchange: str
    symbol: str
    base: str
    quote: str
    status: str
    base_asset_id: str
    quote_asset_id: str
    asset_identity_verified: bool
    active: bool
    price_increment: str | None = None
    quantity_increment: str | None = None
    min_quantity: str | None = None
    min_notional: str | None = None
    volume_24h_base: str | None = None
    volume_24h_quote: str | None = None


class CatalogResponse(BaseModel):
    markets: list[CatalogMarket]
    overlaps: list[dict[str, Any]]
    selection: dict[str, Any]
    fees: list[dict[str, Any]]
    counts: dict[str, int]


class HistoricalBook(BookView):
    historical: Literal[True]
    as_of_received_ms: int


class StoredEvent(BaseModel):
    schema_version: Literal[1, 2] = 1
    event_id: int
    exchange: str
    symbol: str
    bids: list[tuple[str, str]]
    asks: list[tuple[str, str]]
    kind: Literal["snapshot", "delta"]
    sequence: int | None = None
    previous_sequence: int | None = None
    exchange_time_ms: int | None = None
    received_time_ms: int
    checkpoint: bool = False
