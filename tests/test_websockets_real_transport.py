"""Real asyncio WebSocket transport; synthetic venues, loopback only, no exchange network.

Dependency compatibility regression under issue21; not independent review. Do not replace connect
with fake sockets: only redirect the URI to a real loopback WebSocket server.
"""

from __future__ import annotations

import asyncio
import json
import zlib
from decimal import Decimal
from urllib.parse import urlsplit

import httpx
import pytest
import websockets
from packaging.version import Version
from websockets.asyncio.client import ClientConnection, connect as real_connect
from websockets.asyncio.server import serve
from websockets.exceptions import ConnectionClosedError

from quantaris.adapters import (
    BinanceUSAdapter,
    BitstampAdapter,
    CoinbaseAdapter,
    GeminiAdapter,
    KrakenAdapter,
)
from quantaris.domain import OrderBook

CASES = [
    (CoinbaseAdapter, "coinbase", 2),
    (BinanceUSAdapter, "binance_us", 0),
    (KrakenAdapter, "kraken", 1),
    (GeminiAdapter, "gemini", 1),
    (BitstampAdapter, "bitstamp", 2),
]


def depth_messages(venue: str):
    if venue == "coinbase":
        # Control acknowledgement consumes sequence1 between book messages.
        def level(kind, sequence, updates):
            return {
                "channel": "l2_data",
                "sequence_num": sequence,
                "events": [{"type": kind, "product_id": "BTC-USD", "updates": updates}],
            }

        return [
            level(
                "snapshot",
                0,
                [
                    {"side": "bid", "price_level": "100", "new_quantity": "1"},
                    {"side": "offer", "price_level": "101", "new_quantity": "1"},
                ],
            ),
            {"channel": "subscriptions", "sequence_num": 1, "events": []},
            level("update", 2, [{"side": "bid", "price_level": "100", "new_quantity": "2"}]),
        ]
    if venue == "binance_us":
        # REST snapshot10 bridges inclusive diff11 after first real recv().
        return [
            {
                "e": "depthUpdate",
                "s": "BTCUSD",
                "U": 11,
                "u": 11,
                "b": [["100", "2"]],
                "a": [],
                "E": 1796162400000,
            }
        ]
    if venue == "kraken":

        def message(kind, quantity, timestamp, crc_input):
            return {
                "channel": "book",
                "type": kind,
                "data": [
                    {
                        "symbol": "BTC/USD",
                        "timestamp": timestamp,
                        "bids": [{"price": "100", "qty": quantity}],
                        "asks": [{"price": "101", "qty": "1"}],
                        "checksum": zlib.crc32(crc_input) & 0xFFFFFFFF,
                    }
                ],
            }

        return [
            message("snapshot", "1", "2026-12-01T22:00:00Z", b"10111001"),
            message("update", "2", "2026-12-01T22:00:01Z", b"10111002"),
        ]
    if venue == "gemini":
        return [
            {"e": "depthUpdate", "s": "btcusd", "U": 1, "u": 1, "b": [["100", "1"]], "a": [["101", "1"]]},
            {"e": "depthUpdate", "s": "btcusd", "U": 1, "u": 2, "b": [["100", "2"]], "a": []},
        ]
    return [
        {
            "event": "data",
            "channel": "order_book_btcusd",
            "data": {"microtimestamp": "1796162400000000", "bids": [["100", "1"]], "asks": [["101", "1"]]},
        },
        {
            "event": "data",
            "channel": "diff_order_book_btcusd",
            "data": {"microtimestamp": "1796162400000001", "bids": [["100", "2"]], "asks": []},
        },
    ]


def assert_subscriptions(venue, requests, path):
    if venue == "coinbase":
        assert {item["channel"] for item in requests} == {"level2", "heartbeats"}
        assert all(item["product_ids"] == ["BTC-USD"] and item["type"] == "subscribe" for item in requests)
    elif venue == "binance_us":
        assert path == "/ws/btcusd@depth@100ms" and requests == []
    elif venue == "kraken":
        assert requests[0] == {
            "method": "subscribe",
            "params": {"channel": "book", "symbol": ["BTC/USD"], "depth": 100, "snapshot": True},
        }
    elif venue == "gemini":
        assert requests[0]["method"] == "subscribe"
        assert requests[0]["params"] == ["btcusd@depth@100ms"]
    else:
        assert {item["data"]["channel"] for item in requests} == {
            "order_book_btcusd",
            "diff_order_book_btcusd",
        }
        assert all(item["event"] == "bts:subscribe" for item in requests)


async def read_pair(stream, venue):
    first = await asyncio.wait_for(anext(stream), 3)
    second = await asyncio.wait_for(anext(stream), 3)
    assert first.kind == "snapshot" and second.kind == "delta"
    book = OrderBook(venue, "BTC-USD")
    assert book.apply(first) and book.apply(second)
    assert book.valid and book.bids[Decimal("100")] == Decimal("2")
    return book


@pytest.mark.asyncio
@pytest.mark.parametrize("adapter_cls,venue,subscriptions", CASES)
async def test_real_transport_snapshot_delta_ping_abnormal_close_reconnect_and_cancel(
    monkeypatch, adapter_cls, venue, subscriptions
):
    # Independent of network, private keys, local database and production service.
    observations = []
    handlers_finished = []
    client_connections = []
    close_first = asyncio.Event()
    connection_closed = asyncio.Queue()
    server_failures = []

    async def handler(connection):
        attempt = len(observations)
        observation = {"subscriptions": [], "path": connection.request.path, "ping_pong": False}
        observations.append(observation)
        finished = asyncio.Event()
        handlers_finished.append(finished)
        try:
            for _ in range(subscriptions):
                observation["subscriptions"].append(json.loads(await asyncio.wait_for(connection.recv(), 3)))
            assert_subscriptions(venue, observation["subscriptions"], observation["path"])
            pong = await connection.ping(b"quantaris-public-fixture")
            await asyncio.wait_for(pong, 3)
            observation["ping_pong"] = True
            for message in depth_messages(venue):
                encoded = json.dumps(message)
                # Real fragmented text messages exercise reassembly as well as JSON parsing.
                await connection.send([encoded[: len(encoded) // 2], encoded[len(encoded) // 2 :]])
            if attempt == 0:
                await asyncio.wait_for(close_first.wait(), 3)
                await connection.close(code=1011, reason="synthetic transient venue failure")
            else:
                await connection.wait_closed()
            await connection_closed.put((attempt, connection.close_code))
        except Exception as error:
            server_failures.append(error)
        finally:
            finished.set()

    async with serve(handler, "127.0.0.1", 0, ping_interval=0.02, ping_timeout=1, close_timeout=1) as server:
        port = server.sockets[0].getsockname()[1]

        def redirect(uri, **kwargs):
            assert uri.startswith("wss://")
            assert kwargs["ping_interval"] == 20 and kwargs["ping_timeout"] == 20
            assert kwargs["max_size"] >= 4_000_000 and kwargs["max_queue"] >= 32
            parsed = urlsplit(uri)
            target = f"ws://127.0.0.1:{port}{parsed.path}"
            if parsed.query:
                target += "?" + parsed.query
            # Accelerated documented keepalive intervals; production kwargs above
            # remain checked. Local transport must never use a configured proxy.
            kwargs.update(ping_interval=0.02, ping_timeout=1, close_timeout=1, proxy=None)

            def capture(*args, **options):
                connection = ClientConnection(*args, **options)
                client_connections.append(connection)
                return connection

            return real_connect(target, create_connection=capture, **kwargs)

        monkeypatch.setattr(f"quantaris.adapters.{venue}.connect", redirect)

        def rest(request):
            assert venue == "binance_us" and request.url.path == "/api/v3/depth"
            return httpx.Response(
                200, json={"lastUpdateId": 10, "bids": [["100", "1"]], "asks": [["101", "1"]]}
            )

        async with httpx.AsyncClient(transport=httpx.MockTransport(rest)) as client:
            adapter = adapter_cls(client)
            first_stream = adapter.stream("BTC-USD")
            second_stream = None
            try:
                first_book = await read_pair(first_stream, venue)
                await asyncio.sleep(0.08)  # Exercise multiple actual transport keepalives.
                assert client_connections[0].latency > 0
                close_first.set()
                with pytest.raises(ConnectionClosedError):
                    await asyncio.wait_for(anext(first_stream), 3)
                assert await asyncio.wait_for(connection_closed.get(), 3) == (0, 1011)
                first_book.invalidate("transport disconnected; authoritative resnapshot required")
                assert not first_book.valid

                # The app owns retry/backoff. A new adapter invocation must create
                # a new real connection and begin again with an authoritative snapshot.
                second_stream = adapter.stream("BTC-USD")
                recovered = await read_pair(second_stream, venue)
                assert recovered.valid and len(observations) == 2
                pending_recv = asyncio.create_task(anext(second_stream))
                await asyncio.sleep(0)
                pending_recv.cancel()
                with pytest.raises(asyncio.CancelledError):
                    await pending_recv
                _, close_code = await asyncio.wait_for(connection_closed.get(), 3)
                # >=17.2 treats exception/cancellation context exit as1011.
                expected_close = 1011 if Version(websockets.__version__) >= Version("17.2") else 1000
                assert close_code == expected_close
            finally:
                close_first.set()
                await first_stream.aclose()
                if second_stream is not None:
                    await second_stream.aclose()
                await adapter.close()
        for finished in handlers_finished:
            await asyncio.wait_for(finished.wait(), 3)
    assert len(observations) == 2 and all(item["ping_pong"] for item in observations)
    assert not server_failures
    assert all(connection.close_code is not None for connection in client_connections)


@pytest.mark.asyncio
async def test_real_transport_normal_context_close_and_cancelled_receive_reusable():
    async def handler(connection):
        await connection.send("ready")
        await asyncio.sleep(0.02)
        await connection.send("after cancelled receive")
        await connection.wait_closed()

    async with serve(handler, "127.0.0.1", 0, close_timeout=1) as server:
        port = server.sockets[0].getsockname()[1]
        async with real_connect(f"ws://127.0.0.1:{port}", proxy=None, close_timeout=1) as connection:
            assert await connection.recv() == "ready"
            pending = asyncio.create_task(connection.recv())
            await asyncio.sleep(0)
            pending.cancel()
            with pytest.raises(asyncio.CancelledError):
                await pending
            assert await connection.recv() == "after cancelled receive"
        assert connection.close_code == 1000


@pytest.mark.asyncio
async def test_real_transport_fragment_count_security_boundary():
    # Tiny8KiB maximum and4097single-byte fragments safely demonstrate the17.4
    # bound without allocating a large payload or reaching any external server.
    async def handler(connection):
        try:
            await connection.send(["x"] * 4097)
            await connection.wait_closed()
        except ConnectionClosedError:
            pass

    async with serve(handler, "127.0.0.1", 0, close_timeout=1) as server:
        port = server.sockets[0].getsockname()[1]
        async with real_connect(
            f"ws://127.0.0.1:{port}", proxy=None, max_size=8192, close_timeout=1
        ) as connection:
            if Version(websockets.__version__) >= Version("17.4"):
                with pytest.raises(ConnectionClosedError) as error:
                    await asyncio.wait_for(connection.recv(), 3)
                assert error.value.sent.code == 1009
            else:
                assert await asyncio.wait_for(connection.recv(), 3) == "x" * 4097


@pytest.mark.asyncio
async def test_real_transport_cancel_during_fragment_then_complete_message():
    first_fragment_sent = asyncio.Event()
    allow_final_fragment = asyncio.Event()

    async def fragments():
        yield "exact "
        first_fragment_sent.set()
        await allow_final_fragment.wait()
        yield "message"

    async def handler(connection):
        await connection.send(fragments())
        await connection.wait_closed()

    async with serve(handler, "127.0.0.1", 0, close_timeout=1) as server:
        port = server.sockets[0].getsockname()[1]
        async with real_connect(f"ws://127.0.0.1:{port}", proxy=None, close_timeout=1) as connection:
            pending = asyncio.create_task(connection.recv())
            await asyncio.wait_for(first_fragment_sent.wait(), 3)
            await asyncio.sleep(0)
            pending.cancel()
            with pytest.raises(asyncio.CancelledError):
                await pending
            allow_final_fragment.set()
            assert await asyncio.wait_for(connection.recv(), 3) == "exact message"
