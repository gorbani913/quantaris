"""Deterministic public protocol contract tests; never accesses an exchange."""

import json
from pathlib import Path

import httpx
import pytest

from quantaris.adapters import AdapterError, BinanceUSAdapter, BitrueAdapter, CoinbaseAdapter, RateLimited
from quantaris.adapters.base import RestrictedExchange, levels, normalized_symbol, validate_symbol
from quantaris.adapters.binance_us import parse_depth, parse_exchange_info
from quantaris.adapters.bitrue import parse_depth_fixture
from quantaris.adapters.coinbase import connection_sequence, parse_level2
from quantaris.adapters.http import PublicHTTP


def coinbase_message():
    return json.loads((Path(__file__).parent / "fixtures" / "coinbase_level2.json").read_text())


def binance_message(**changes):
    return {
        "e": "depthUpdate",
        "s": "BTCUSDT",
        "U": 101,
        "u": 103,
        "b": [["100", "1"]],
        "a": [["101", "2"]],
        "E": 1_700_000_000_000,
        **changes,
    }


def exchange_info():
    return {
        "symbols": [
            {
                "symbol": "BTCUSDT",
                "baseAsset": "BTC",
                "quoteAsset": "USDT",
                "status": "TRADING",
                "filters": [
                    {"filterType": "PRICE_FILTER", "tickSize": "0.01"},
                    {"filterType": "LOT_SIZE", "stepSize": "0.00001"},
                ],
            }
        ]
    }


def test_normalization_uses_metadata_and_rejects_path_injection():
    assert normalized_symbol("BTC", "USD") == validate_symbol("BTC-USD") == "BTC-USD"
    for symbol in ("BTCUSD", "btc-USD", "BTC-USD/../../", "BTC--USD", "BTC-USD?x=1"):
        with pytest.raises(AdapterError):
            validate_symbol(symbol)
    for invalid in ([[1.1, "2"]], [["1", 2]], [["1"]], "bad", [["1" * 81, "2"]]):
        with pytest.raises(AdapterError):
            levels(invalid)


def test_coinbase_exact_strings_snapshots_deltas_and_duplicates():
    payload = coinbase_message()
    event = parse_level2(payload, "BTC-USD")
    assert event.kind == "snapshot"
    assert event.bids == [("100.00", "1.25000000")]
    assert event.exchange_time_ms == 1_796_155_200_000
    payload["sequence_num"] = 1
    payload["events"][0]["type"] = "update"
    payload["events"][0]["updates"][0]["new_quantity"] = "0"
    event = parse_level2(payload, "BTC-USD", 0)
    assert event.kind == "delta" and event.previous_sequence == 0
    assert event.bids[0][1] == "0"
    assert parse_level2(payload, "BTC-USD", 1) is None
    assert parse_level2({"channel": "heartbeats"}, "BTC-USD") is None


@pytest.mark.parametrize(
    "mutation", ["missing-sequence", "wrong-product", "wrong-side", "wrong-kind", "error"]
)
def test_coinbase_protocol_failures_require_recovery(mutation):
    payload = coinbase_message()
    previous = None
    if mutation == "missing-sequence":
        del payload["sequence_num"]
    elif mutation == "wrong-product":
        payload["events"][0]["product_id"] = "ETH-USD"
    elif mutation == "wrong-side":
        payload["events"][0]["updates"][0]["side"] = "unknown"
    elif mutation == "wrong-kind":
        payload["events"][0]["type"] = "bad"
    else:
        payload = {"type": "error"}
    with pytest.raises(AdapterError):
        parse_level2(payload, "BTC-USD", previous)


def test_binance_snapshot_bridge_overlapping_ranges_and_duplicates():
    event = parse_depth(binance_message(U=99, u=103), "BTC-USDT", 100)
    assert event.previous_sequence == 100 and event.sequence == 103
    assert parse_depth(binance_message(), "BTC-USDT", 103) is None
    assert parse_depth(binance_message(U=104, u=105), "BTC-USDT", 103).sequence == 105
    for changes in ({"U": 105}, {"U": 104, "u": 103}, {"U": True}, {"s": "ETHUSDT"}, {"e": "serverShutdown"}):
        with pytest.raises(AdapterError):
            parse_depth(binance_message(**changes), "BTC-USDT", 100)


def test_binance_metadata_precision_is_preserved():
    market = parse_exchange_info(exchange_info())[0]
    assert (market.symbol, market.price_increment, market.quantity_increment) == (
        "BTC-USDT",
        "0.01",
        "0.00001",
    )


@pytest.mark.asyncio
async def test_bitrue_restriction_is_enforced_without_any_network():
    adapter = BitrueAdapter()
    with pytest.raises(RestrictedExchange, match="United States"):
        await adapter.discover()
    with pytest.raises(RestrictedExchange):
        await anext(adapter.stream("BTC-USDT"))
    await adapter.close()
    event = parse_depth_fixture(
        {"ts": 123, "tick": {"buys": [["100", "1"]], "asks": [["101", "2"]]}}, "BTC-USDT"
    )
    assert event.kind == "snapshot" and event.sequence is None


@pytest.mark.asyncio
async def test_public_http_rate_limit_and_client_ownership():
    def handler(request):
        assert request.method == "GET" and "authorization" not in request.headers
        return httpx.Response(429, headers={"Retry-After": "90"})

    async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
        adapter = PublicHTTP(client)
        with pytest.raises(RateLimited) as error:
            await adapter.get("https://api.binance.us/api/v3/exchangeInfo")
        assert error.value.retry_after == 90
        assert adapter.rest_latency_ms >= 0
        await adapter.close()
        assert not client.is_closed


@pytest.mark.asyncio
async def test_public_http_invalid_retry_after_and_response_shapes():
    for response, expected in (
        (httpx.Response(418, headers={"Retry-After": "invalid"}), RateLimited),
        (httpx.Response(200, json=[]), AdapterError),
        (httpx.Response(403), httpx.HTTPStatusError),
    ):
        async with httpx.AsyncClient(
            transport=httpx.MockTransport(lambda request, current=response: current)
        ) as client:
            with pytest.raises(expected):
                await PublicHTTP(client).get("https://api.binance.us/api/v3/exchangeInfo")


class FakeSocket:
    def __init__(self, messages):
        self.messages = iter(messages)
        self.sent = []

    async def __aenter__(self):
        return self

    async def __aexit__(self, *args):
        return None

    async def send(self, value):
        self.sent.append(json.loads(value))

    async def recv(self):
        return json.dumps(next(self.messages))

    def __aiter__(self):
        return self

    async def __anext__(self):
        try:
            return json.dumps(next(self.messages))
        except StopIteration:
            raise StopAsyncIteration from None


@pytest.mark.asyncio
async def test_coinbase_public_discovery_and_stream_subscriptions(monkeypatch):
    payload = {
        "products": [
            {
                "product_id": "BTC-USD",
                "base_currency_id": "BTC",
                "quote_currency_id": "USD",
                "base_increment": "0.00000001",
                "price_increment": "0.01",
                "product_type": "SPOT",
            }
        ]
    }
    async with httpx.AsyncClient(
        transport=httpx.MockTransport(lambda request: httpx.Response(200, json=payload))
    ) as client:
        adapter = CoinbaseAdapter(client)
        assert (await adapter.discover())[0].symbol == "BTC-USD"
        socket = FakeSocket([coinbase_message(), {"channel": "heartbeats", "sequence_num": 1}])
        monkeypatch.setattr("quantaris.adapters.coinbase.connect", lambda *args, **kwargs: socket)
        events = [event async for event in adapter.stream("BTC-USD")]
        assert len(events) == 1 and events[0].kind == "snapshot"
        assert {msg["channel"] for msg in socket.sent} == {"level2", "heartbeats"}
        assert all("jwt" not in msg for msg in socket.sent)


@pytest.mark.asyncio
async def test_coinbase_delta_before_snapshot_fails(monkeypatch):
    message = coinbase_message()
    message["events"][0]["type"] = "update"
    socket = FakeSocket([message])
    monkeypatch.setattr("quantaris.adapters.coinbase.connect", lambda *args, **kwargs: socket)
    adapter = CoinbaseAdapter()
    try:
        with pytest.raises(AdapterError, match="before snapshot"):
            await anext(adapter.stream("BTC-USD"))
    finally:
        await adapter.close()


@pytest.mark.asyncio
async def test_binance_snapshot_is_fetched_after_connect_and_bridged(monkeypatch):
    snapshot = {"lastUpdateId": 100, "bids": [["99", "1"]], "asks": [["102", "1"]]}
    requests = []

    def handler(request):
        requests.append(str(request.url))
        return httpx.Response(200, json=snapshot if request.url.path.endswith("/depth") else exchange_info())

    socket = FakeSocket([binance_message(U=99, u=103), binance_message(U=104, u=105)])
    monkeypatch.setattr("quantaris.adapters.binance_us.connect", lambda *args, **kwargs: socket)
    async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
        adapter = BinanceUSAdapter(client)
        assert (await adapter.discover())[0].base == "BTC"
        events = [event async for event in adapter.stream("BTC-USDT")]
        assert [event.sequence for event in events] == [100, 103, 105]
        assert [event.kind for event in events] == ["snapshot", "delta", "delta"]
        assert "api.binance.us" in requests[-1]


@pytest.mark.asyncio
async def test_binance_stale_snapshot_retries_are_bounded(monkeypatch):
    calls = []

    def handler(request):
        calls.append(request.url.path)
        return httpx.Response(200, json={"lastUpdateId": 1, "bids": [], "asks": []})

    monkeypatch.setattr(
        "quantaris.adapters.binance_us.connect", lambda *args, **kwargs: FakeSocket([binance_message()])
    )
    async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
        with pytest.raises(AdapterError, match="snapshot is behind"):
            await anext(BinanceUSAdapter(client).stream("BTC-USDT"))
    assert len(calls) == 3


@pytest.mark.asyncio
async def test_binance_recovery_drops_buffered_old_updates(monkeypatch):
    snapshot = {"lastUpdateId": 103, "bids": [["100", "1"]], "asks": [["101", "2"]]}
    socket = FakeSocket([binance_message(), binance_message(U=104, u=104)])
    monkeypatch.setattr("quantaris.adapters.binance_us.connect", lambda *args, **kwargs: socket)
    async with httpx.AsyncClient(
        transport=httpx.MockTransport(lambda request: httpx.Response(200, json=snapshot))
    ) as client:
        events = [event async for event in BinanceUSAdapter(client).stream("BTC-USDT")]
    assert [event.sequence for event in events] == [103, 104]


@pytest.mark.asyncio
async def test_coinbase_discovery_filters_derivatives_and_noncanonical_ids():
    payload = {
        "products": [
            {"product_type": "FUTURE", "product_id": "BTC-PERP"},
            {
                "product_type": "SPOT",
                "base_currency_id": "BTC",
                "quote_currency_id": "USD",
                "product_id": "alias",
            },
            {
                "product_type": "SPOT",
                "base_currency_id": "BTC",
                "quote_currency_id": "USD",
                "product_id": "BTC-USD",
                "is_disabled": True,
            },
        ]
    }
    async with httpx.AsyncClient(
        transport=httpx.MockTransport(lambda request: httpx.Response(200, json=payload))
    ) as client:
        markets = await CoinbaseAdapter(client).discover()
    assert len(markets) == 1 and markets[0].status == "offline"


@pytest.mark.asyncio
async def test_http_does_not_follow_redirects_even_with_redirecting_client():
    calls = []

    def handler(request):
        calls.append(str(request.url))
        return httpx.Response(302, headers={"Location": "https://untrusted.invalid"})

    async with httpx.AsyncClient(transport=httpx.MockTransport(handler), follow_redirects=True) as client:
        with pytest.raises(httpx.HTTPStatusError):
            await PublicHTTP(client).get("https://api.binance.us/api/v3/exchangeInfo")
    assert len(calls) == 1


def test_coinbase_shared_connection_sequence_preserves_real_gap_detection():
    assert connection_sequence({"channel": "subscriptions", "sequence_num": 3}, 2) == 3
    assert connection_sequence({"channel": "heartbeats", "sequence_num": 4}, 3) == 4
    assert connection_sequence({"channel": "l2_data", "sequence_num": 4}, 4) is None
    for payload in (
        {"channel": "l2_data", "sequence_num": 6},
        {"channel": "heartbeats"},
        {"sequence_num": True},
    ):
        with pytest.raises(AdapterError):
            connection_sequence(payload, 4)


@pytest.mark.asyncio
async def test_coinbase_control_envelopes_do_not_create_false_market_gaps(monkeypatch):
    snapshot = coinbase_message()
    update = coinbase_message()
    update["events"][0]["type"] = "update"
    update["sequence_num"] = 5
    socket = FakeSocket(
        [
            snapshot,
            {"channel": "subscriptions", "sequence_num": 1},
            {"channel": "subscriptions", "sequence_num": 2},
            {"channel": "heartbeats", "sequence_num": 3},
            {"channel": "heartbeats", "sequence_num": 4},
            update,
        ]
    )
    monkeypatch.setattr("quantaris.adapters.coinbase.connect", lambda *args, **kwargs: socket)
    adapter = CoinbaseAdapter()
    try:
        events = [event async for event in adapter.stream("BTC-USD")]
        assert [event.sequence for event in events] == [0, 5]
        assert events[1].previous_sequence == 0
    finally:
        await adapter.close()


@pytest.mark.asyncio
async def test_coinbase_stream_actual_connection_gap_fails_closed(monkeypatch):
    socket = FakeSocket([coinbase_message(), {"channel": "heartbeats", "sequence_num": 2}])
    monkeypatch.setattr("quantaris.adapters.coinbase.connect", lambda *args, **kwargs: socket)
    adapter = CoinbaseAdapter()
    try:
        stream = adapter.stream("BTC-USD")
        assert (await anext(stream)).kind == "snapshot"
        with pytest.raises(AdapterError, match="connection sequence gap"):
            await anext(stream)
    finally:
        await adapter.close()
