"""Deterministic venue-specific expansion contracts; no exchange network in CI."""

import copy
import json
import zlib
from dataclasses import asdict
from decimal import Decimal

import httpx
import pytest

from quantaris.adapters import (
    BinanceUSAdapter,
    BitstampAdapter,
    CoinbaseAdapter,
    GeminiAdapter,
    KrakenAdapter,
)
from quantaris.adapters.base import AdapterError, Market, RateLimited, optional_decimal
from quantaris.adapters.bitstamp import parse_book
from quantaris.adapters.gemini import parse_depth
from quantaris.adapters.kraken import KrakenBook, checksum
from quantaris.domain import OrderBook


class Socket:
    def __init__(self, values):
        self.values = iter(values)
        self.sent = []

    async def __aenter__(self):
        return self

    async def __aexit__(self, *args):
        return None

    async def send(self, value):
        self.sent.append(json.loads(value))

    def __aiter__(self):
        return self

    async def __anext__(self):
        try:
            return json.dumps(next(self.values))
        except StopIteration:
            raise StopAsyncIteration from None


def kraken_message(kind="snapshot", timestamp="2026-12-01T22:00:00.000000Z"):
    return {
        "channel": "book",
        "type": kind,
        "data": [
            {
                "symbol": "BTC/USD",
                "timestamp": timestamp,
                "bids": [{"price": "100", "qty": "1"}],
                "asks": [{"price": "101", "qty": "2"}],
                "checksum": zlib.crc32(b"10121001") & 0xFFFFFFFF,
            }
        ],
    }


def test_kraken_official_checksum_vector_preserves_decimal_zeros():
    # Official v2 checksum guide's independent published answer:3310070434.
    bids = dict(
        zip(
            [
                "45283.5",
                "45283.4",
                "45282.1",
                "45281.0",
                "45280.3",
                "45279.0",
                "45277.6",
                "45277.5",
                "45277.3",
                "45276.6",
            ],
            [
                "0.10000000",
                "1.54582015",
                "0.10000000",
                "0.10000000",
                "1.54592586",
                "0.07990000",
                "0.03310103",
                "0.30000000",
                "1.54602737",
                "0.15445238",
            ],
            strict=True,
        )
    )
    asks = dict(
        zip(
            [
                "45285.2",
                "45286.4",
                "45286.6",
                "45289.6",
                "45290.2",
                "45291.8",
                "45294.7",
                "45296.1",
                "45297.5",
                "45299.5",
            ],
            [
                "0.00100000",
                "1.54571953",
                "1.54571109",
                "1.54560911",
                "0.15890660",
                "1.54553491",
                "0.04454749",
                "0.35380000",
                "0.09945542",
                "0.18772827",
            ],
            strict=True,
        )
    )
    assert checksum(bids, asks) == 3310070434


def test_kraken_duplicates_out_of_order_checksum_and_recovery():
    parser = KrakenBook("BTC-USD")
    core = OrderBook("kraken", "BTC-USD")
    snapshot = kraken_message()
    assert core.apply(parser.parse(snapshot))
    before = core.received_time_ms
    assert parser.parse(copy.deepcopy(snapshot)) is None
    assert core.received_time_ms == before
    update = kraken_message("update", "2026-12-01T22:00:00.000002Z")
    update["data"][0]["bids"][0]["qty"] = "3"
    update["data"][0]["checksum"] = zlib.crc32(b"10121003") & 0xFFFFFFFF
    assert core.apply(parser.parse(update))
    assert core.bids[Decimal("100")] == Decimal("3")
    old = kraken_message("update", "2026-12-01T22:00:00.000001Z")
    with pytest.raises(AdapterError, match="out-of-order"):
        parser.parse(old)
    bad = kraken_message("update", "2026-12-01T22:00:01Z")
    bad["data"][0]["checksum"] = 0
    with pytest.raises(AdapterError, match="checksum"):
        parser.parse(bad)
    # Failed validation does not commit the parser state; fresh connection reset
    # initializes from a separately authoritative snapshot.
    assert parser.bids["100"] == "3"
    assert KrakenBook("BTC-USD").parse(snapshot).kind == "snapshot"


def test_kraken_depth_truncation_emits_delete_and_duplicate_level_updates_in_order():
    parser = KrakenBook("BTC-USD", depth=1)
    core = OrderBook("kraken", "BTC-USD")
    core.apply(parser.parse(kraken_message()))
    value = kraken_message("update", "2026-12-01T22:00:01Z")
    value["data"][0]["bids"] = [
        {"price": "100.0", "qty": "3"},
        {"price": "100.0", "qty": "4"},
        {"price": "100.5", "qty": "1"},
    ]
    value["data"][0]["checksum"] = zlib.crc32(b"101210051") & 0xFFFFFFFF
    event = parser.parse(value)
    core.apply(event)
    assert core.bids == {Decimal("100.5"): Decimal("1")}
    assert event.bids[0] == ("100", "0")


def test_kraken_rejects_delta_before_snapshot_and_bad_identity():
    with pytest.raises(AdapterError, match="before snapshot"):
        KrakenBook("BTC-USD").parse(kraken_message("update"))
    value = kraken_message()
    value["data"][0]["symbol"] = "ETH/USD"
    with pytest.raises(AdapterError, match="identity"):
        KrakenBook("BTC-USD").parse(value)
    with pytest.raises(AdapterError, match="rejected"):
        KrakenBook("BTC-USD").parse({"success": False})


def test_kraken_old_snapshot_after_duplicate_window_cannot_reset_live_book():
    parser = KrakenBook("BTC-USD")
    snapshot = kraken_message()
    parser.parse(snapshot)
    parser._seen.clear()  # model fingerprint eviction from the bounded window
    with pytest.raises(AdapterError, match="second snapshot"):
        parser.parse(snapshot)


def test_gemini_initial_snapshot_inclusive_range_nanoseconds_and_duplicates():
    value = {
        "e": "depthUpdate",
        "s": "btcusd",
        "U": 100,
        "u": 100,
        "E": 1796165080353975806,
        "b": [["100", "1"]],
        "a": [["101", "2"]],
    }
    event = parse_depth(value, "BTC-USD", None)
    assert event.kind == "snapshot" and event.exchange_time_ms == 1796165080353
    core = OrderBook("gemini", "BTC-USD")
    core.apply(event)
    value["u"] = 105
    value["b"] = [["100", "3"]]
    event = parse_depth(value, "BTC-USD", 100)
    assert event.previous_sequence == 100 and event.kind == "delta"
    core.apply(event)
    assert parse_depth(value, "BTC-USD", 105) is None
    for changed in ({"U": 107, "u": 108}, {"s": "ethusd"}, {"u": True}, {"E": "bad"}):
        with pytest.raises(AdapterError):
            parse_depth({**value, "u": 106, **changed}, "BTC-USD", 105)
    assert parse_depth({"id": "1", "status": 200}, "BTC-USD", 105) is None
    with pytest.raises(AdapterError, match="rejected"):
        parse_depth({"status": 429}, "BTC-USD", 105)


def bitstamp_message(prefix="order_book_", timestamp="1796165080353000"):
    return {
        "event": "data",
        "channel": prefix + "btcusd",
        "data": {"bids": [["100", "1"]], "asks": [["101", "2"]], "microtimestamp": timestamp},
    }


def test_bitstamp_snapshot_anchor_duplicate_order_and_reconnect():
    assert parse_book(bitstamp_message("diff_order_book_"), "BTC-USD", None) is None
    event = parse_book(bitstamp_message(), "BTC-USD", None)
    assert event.kind == "snapshot" and event.sequence is None
    assert event.exchange_time_ms == 1796165080353
    assert parse_book(bitstamp_message(), "BTC-USD", 1796165080353000) is None
    assert parse_book(bitstamp_message(timestamp="1796165080352999"), "BTC-USD", 1796165080353000) is None
    event = parse_book(bitstamp_message("diff_order_book_", "1796165080353001"), "BTC-USD", 1796165080353000)
    assert event.kind == "delta" and event.sequence is None  # timestamp is never invented as sequence
    assert (
        parse_book(bitstamp_message(timestamp="1796165080354000"), "BTC-USD", 1796165080353001).kind
        == "snapshot"
    )
    for value in (
        {"event": "bts:error"},
        {"event": "bts:request_reconnect"},
        {**bitstamp_message(), "channel": "order_book_ethusd"},
    ):
        with pytest.raises(AdapterError):
            parse_book(value, "BTC-USD", None)


@pytest.mark.asyncio
async def test_new_adapter_metadata_exact_string_contract_and_us_spot_filter(monkeypatch):
    bitstamp_values = [
        {
            "base_currency": "ALT",
            "counter_currency": "USDC",
            "base_decimals": 8,
            "counter_decimals": 5,
            "market_symbol": "altusdc",
            "name": "ALT/USDC",
            "market_type": "SPOT",
            "minimum_order_value": 5.0,
            "minimum_order_amount": 0.00001,
            "tick_size": 0.00001,
            "trading": "Enabled",
            "matching": "Disabled",
        },
        {"market_type": "PERPETUAL"},
    ]

    def handler(request):
        assert request.url.params.get("entity") == "US_INC" if request.url.path.endswith("markets/") else True
        return httpx.Response(200, json=bitstamp_values if request.url.path.endswith("markets/") else [])

    async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
        markets = await BitstampAdapter(client).discover()
    assert len(markets) == 1 and markets[0].status == "offline"
    assert markets[0].trading_restrictions == ("matching_disabled",)
    numeric_fields = (
        "price_increment",
        "quantity_increment",
        "min_quantity",
        "min_notional",
        "volume_24h_base",
        "volume_24h_quote",
    )
    assert all(
        getattr(markets[0], key) is None or isinstance(getattr(markets[0], key), str)
        for key in numeric_fields
    )
    payload = {
        "base_currency": "ALT",
        "quote_currency": "USDT",
        "product_type": "spot",
        "status": "post_only",
        "quote_increment": 0.01,
        "tick_size": 1e-8,
        "min_order_size": "0.00001",
    }
    async with httpx.AsyncClient(
        transport=httpx.MockTransport(lambda request: httpx.Response(200, json=payload))
    ) as client:
        market = await GeminiAdapter(client)._details("altusdt")
    assert market.native_status == "post_only" and market.trading_restrictions == ("post_only",)
    assert market.symbol == "ALT-USDT" and market.quantity_increment == "0.00000001"
    assert all(
        getattr(market, key) is None or isinstance(getattr(market, key), str) for key in numeric_fields
    )


@pytest.mark.asyncio
async def test_gemini_discovery_is_metadata_based_cached_and_spot_only(monkeypatch):
    calls = []

    def handler(request):
        calls.append(request.url.path)
        if request.url.path == "/v1/symbols":
            return httpx.Response(200, json=["altusdt", "btcusdperp"])
        return httpx.Response(
            200,
            json={
                "base_currency": "ALT",
                "quote_currency": "USDT",
                "quote_increment": 0.01,
                "tick_size": 0.0001,
                "min_order_size": "1",
                "status": "open",
                "product_type": "swap" if request.url.path.endswith("perp") else "spot",
            },
        )

    async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
        adapter = GeminiAdapter(client)

        async def details(native):
            adapter._metadata_next = 0
            return await original(native)

        original = adapter._details
        monkeypatch.setattr(adapter, "_details", details)
        first = await adapter.discover()
        assert first == await adapter.discover() and len(first) == 1
    assert len(calls) == 3 and first[0].symbol == "ALT-USDT"


@pytest.mark.asyncio
async def test_new_stream_subscriptions_recovery_snapshots_and_exact_decoding(monkeypatch):
    gemini_snapshot = {
        "e": "depthUpdate",
        "s": "btcusd",
        "U": 1,
        "u": 1,
        "b": [["100", "1"]],
        "a": [["101", "2"]],
    }
    cases = [
        (KrakenAdapter, "quantaris.adapters.kraken.connect", [kraken_message()], "params"),
        (GeminiAdapter, "quantaris.adapters.gemini.connect", [gemini_snapshot], "method"),
        (BitstampAdapter, "quantaris.adapters.bitstamp.connect", [bitstamp_message()], "event"),
    ]
    for cls, path, messages, key in cases:
        socket = Socket(messages)
        monkeypatch.setattr(path, lambda *args, current=socket, **kwargs: current)
        adapter = cls()
        try:
            result = [event async for event in adapter.stream("BTC-USD")]
            assert len(result) == 1 and result[0].kind == "snapshot"
            assert key in socket.sent[0]
            assert all("auth" not in asdict(event) for event in result)
        finally:
            await adapter.close()


def test_public_fees_unknown_not_zero_and_metadata_backward_compatibility():
    assert KrakenAdapter.fee_schedule.maker_rate == "0.004"
    assert GeminiAdapter.fee_schedule.taker_rate == "0.012"
    assert BinanceUSAdapter.fee_schedule.taker_rate == "0.0002"
    assert BinanceUSAdapter.fee_schedule.maker_rate == "0"  # explicitly published,not unknown-as-zero
    assert BitstampAdapter.fee_schedule.maker_rate is None
    assert not GeminiAdapter.fee_schedule.account_specific
    assert Market("old", "BTC-USD", "BTC", "USD").min_quantity is None
    assert optional_decimal(Decimal("1E-8")) == "0.00000001"
    assert optional_decimal("1e-8") == "0.00000001"
    for invalid in (float("nan"), True, Decimal("NaN"), Decimal("-1")):
        with pytest.raises(AdapterError):
            optional_decimal(invalid)


@pytest.mark.parametrize(
    "value",
    [
        "1e999999999",
        "1e-999999999",
        Decimal("1e1000000"),
        Decimal("1e-1000000"),
        Decimal("0e1000000"),
        2**1024,
    ],
)
def test_metadata_decimal_exponent_expansion_is_bounded_before_format(value):
    with pytest.raises(AdapterError, match="bounded market decimal"):
        optional_decimal(value)


@pytest.mark.asyncio
@pytest.mark.parametrize("cls", [KrakenAdapter, GeminiAdapter, BitstampAdapter])
async def test_new_discovery_respects_public_rate_limit_cooldown(cls):
    async with httpx.AsyncClient(
        transport=httpx.MockTransport(lambda request: httpx.Response(429, headers={"Retry-After": "120"}))
    ) as client:
        with pytest.raises(RateLimited) as error:
            await cls(client).discover()
    assert error.value.retry_after == 120


@pytest.mark.asyncio
async def test_all_five_public_trade_streams_preserve_exact_prices_and_no_auth(monkeypatch):
    cases = [
        (
            CoinbaseAdapter,
            "coinbase",
            {
                "channel": "market_trades",
                "sequence_num": 0,
                "events": [
                    {
                        "trades": [
                            {
                                "product_id": "BTC-USD",
                                "trade_id": "7",
                                "price": "100.123456789",
                                "size": "0.00000001",
                                "time": "2026-12-01T22:00:00Z",
                                "side": "BUY",
                            }
                        ]
                    }
                ],
            },
        ),
        (
            BinanceUSAdapter,
            "binance_us",
            {
                "e": "trade",
                "s": "BTCUSD",
                "t": 7,
                "p": "100.123456789",
                "q": "0.00000001",
                "m": True,
                "T": 1796162400000,
            },
        ),
        (
            KrakenAdapter,
            "kraken",
            {
                "channel": "trade",
                "data": [
                    {
                        "symbol": "BTC/USD",
                        "trade_id": 7,
                        "price": "100.123456789",
                        "qty": "0.00000001",
                        "side": "sell",
                        "timestamp": "2026-12-01T22:00:00Z",
                    }
                ],
            },
        ),
        (
            GeminiAdapter,
            "gemini",
            {
                "s": "btcusd",
                "t": 7,
                "p": "100.123456789",
                "q": "0.00000001",
                "m": True,
                "E": 1796162400000000000,
            },
        ),
        (
            BitstampAdapter,
            "bitstamp",
            {
                "event": "trade",
                "channel": "live_trades_btcusd",
                "data": {
                    "id": 7,
                    "price_str": "100.123456789",
                    "amount_str": "0.00000001",
                    "type": 1,
                    "microtimestamp": "1796162400000000",
                },
            },
        ),
    ]
    for cls, module, value in cases:
        socket = Socket([value])
        monkeypatch.setattr(
            f"quantaris.adapters.{module}.connect", lambda *args, current=socket, **kwargs: current
        )
        adapter = cls()
        try:
            stream = adapter.stream_trades("BTC-USD")
            values = [value async for value in stream]
            assert len(values) == 1
            assert values[0].price == "100.123456789" and values[0].quantity == "0.00000001"
            assert all("jwt" not in item and "auth" not in item for item in socket.sent)
        finally:
            await adapter.close()


@pytest.mark.asyncio
async def test_kraken_metadata_aliases_limits_status_volume_and_decimal_contract():
    metadata = {
        "error": [],
        "result": {
            "XXBTZUSD": {
                "wsname": "XBT/USD",
                "base": "XXBT",
                "quote": "ZUSD",
                "pair_decimals": 1,
                "lot_decimals": 8,
                "tick_size": "0.1",
                "status": "online",
                "ordermin": "0.0001",
                "costmin": "0.5",
            }
        },
    }
    stats = {"error": [], "result": {"XXBTZUSD": {"v": ["1", "2.12345678"]}}}

    def handler(request):
        return httpx.Response(200, json=metadata if request.url.path.endswith("AssetPairs") else stats)

    async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
        market = (await KrakenAdapter(client).discover())[0]
    assert market.symbol == "BTC-USD" and market.native_base == "XXBT"
    assert market.min_quantity == "0.0001" and market.min_notional == "0.5"
    assert market.volume_24h_base == "2.12345678" and market.native_status == "online"
    assert not market.asset_identity_verified  # core registry performs independent identity mapping


def trade_payload(module, price, quantity):
    if module == "coinbase":
        return {
            "channel": "market_trades",
            "sequence_num": 0,
            "events": [
                {
                    "trades": [
                        {
                            "product_id": "BTC-USD",
                            "trade_id": "1",
                            "price": price,
                            "size": quantity,
                            "time": "2026-12-01T22:00:00Z",
                            "side": "BUY",
                        }
                    ]
                }
            ],
        }
    if module == "binance_us":
        return {"e": "trade", "s": "BTCUSD", "t": 1, "p": price, "q": quantity, "m": True, "T": 1796162400000}
    if module == "kraken":
        return {
            "channel": "trade",
            "data": [
                {
                    "symbol": "BTC/USD",
                    "trade_id": 1,
                    "price": price,
                    "qty": quantity,
                    "side": "sell",
                    "timestamp": "2026-12-01T22:00:00Z",
                }
            ],
        }
    if module == "gemini":
        return {"s": "btcusd", "t": 1, "p": price, "q": quantity, "m": True, "E": 1796162400000000000}
    return {
        "event": "trade",
        "channel": "live_trades_btcusd",
        "data": {
            "id": 1,
            "price_str": price,
            "amount_str": quantity,
            "type": 1,
            "microtimestamp": "1796162400000000",
        },
    }


_PUBLIC_CASES = [
    (CoinbaseAdapter, "coinbase"),
    (BinanceUSAdapter, "binance_us"),
    (KrakenAdapter, "kraken"),
    (GeminiAdapter, "gemini"),
    (BitstampAdapter, "bitstamp"),
]


@pytest.mark.asyncio
@pytest.mark.parametrize("cls,module", _PUBLIC_CASES)
@pytest.mark.parametrize("field", ["price", "quantity"])
@pytest.mark.parametrize("invalid", ["0", "-1", "NaN", "Infinity", "1e999999999", True])
async def test_every_public_trade_boundary_rejects_invalid_financial_values(
    monkeypatch, cls, module, field, invalid
):
    payload = trade_payload(
        module, invalid if field == "price" else "100", invalid if field == "quantity" else "1"
    )
    socket = Socket([payload])
    monkeypatch.setattr(f"quantaris.adapters.{module}.connect", lambda *args, **kwargs: socket)
    adapter = cls()
    try:
        with pytest.raises(AdapterError):
            await anext(adapter.stream_trades("BTC-USD"))
    finally:
        await adapter.close()


def ticker_payload(module, bid="100", ask="101", volume="2"):
    if module == "coinbase":
        return {"best_bid_price": bid, "best_ask_price": ask, "volume_24h": volume}
    if module == "binance_us":
        return {"bidPrice": bid, "askPrice": ask, "volume": volume}
    if module == "kraken":
        return {"error": [], "result": {"XXBTZUSD": {"b": [bid], "a": [ask], "v": ["0", volume]}}}
    if module == "gemini":
        return {"bid": bid, "ask": ask, "volume": {"BTC": volume}}
    return {"bid": bid, "ask": ask, "volume": volume}


@pytest.mark.asyncio
@pytest.mark.parametrize("cls,module", _PUBLIC_CASES)
@pytest.mark.parametrize(
    "fields",
    [
        {"bid": "NaN"},
        {"ask": "-1"},
        {"bid": "0"},
        {"volume": "Infinity"},
        {"volume": "-1"},
        {"volume": "1e999999999"},
    ],
)
async def test_every_public_ticker_boundary_rejects_invalid_available_fields(cls, module, fields):
    payload = ticker_payload(module, **fields)
    async with httpx.AsyncClient(
        transport=httpx.MockTransport(lambda request: httpx.Response(200, json=payload))
    ) as client:
        with pytest.raises(AdapterError):
            await cls(client).ticker("BTC-USD")


def test_shared_public_contract_unknown_fields_zero_volumes_and_timestamps():
    from quantaris.adapters.base import Ticker, TradeEvent

    assert Ticker("x", "BTC-USD", volume_24h_base="0").bid is None
    assert Ticker("x", "BTC-USD", volume_24h_base="0").volume_24h_base == "0"
    for timestamp in (-1, True, 2**63, "1"):
        with pytest.raises(AdapterError, match="timestamp"):
            TradeEvent("x", "BTC-USD", "1", "1", "1", exchange_time_ms=timestamp)
        with pytest.raises(AdapterError, match="timestamp"):
            Ticker("x", "BTC-USD", received_time_ms=timestamp)
