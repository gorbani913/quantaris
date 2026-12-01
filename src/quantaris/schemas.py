"""Versioned read-only response contracts; decimals remain strings on the wire."""
from typing import Literal
from pydantic import BaseModel


class Health(BaseModel):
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
    latency_kind: Literal["internal_processing_including_persistence"]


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
