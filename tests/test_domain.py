from dataclasses import replace
from decimal import Decimal

from hypothesis import given, strategies as st
import pytest

from quantaris.adapters.base import BookEvent
from quantaris.domain import BookError, OrderBook, exact


def snapshot(**kwargs):
    values = dict(
        exchange="test",
        symbol="BTC-USD",
        bids=[("100.01", "0.10")],
        asks=[("100.02", "0.20")],
        kind="snapshot",
        sequence=1,
        received_time_ms=1000,
    )
    values.update(kwargs)
    return BookEvent(**values)


@pytest.mark.parametrize(
    "value", ["NaN", "Infinity", "-1", "1e3", ".1", "1.", " 1", 1.0, "1" * 25, "0.0000000000000000001"]
)
def test_invalid_numeric_input(value):
    with pytest.raises(ValueError):
        exact(value)


@given(st.integers(min_value=0, max_value=10**18))
def test_precision_property(units):
    text = f"{units // 10**8}.{units % 10**8:08d}"
    assert exact(text) == Decimal(units) / Decimal(10**8)


def test_snapshot_delta_duplicate_and_delete():
    book = OrderBook("test", "BTC-USD")
    assert book.apply(snapshot())
    delta = snapshot(
        kind="delta",
        sequence=2,
        previous_sequence=1,
        received_time_ms=1001,
        bids=[("100.01", "0"), ("100.00", "0.3")],
        asks=[],
    )
    assert book.apply(delta)
    assert not book.apply(delta)
    assert book.received_time_ms == 1001
    assert book.view(1002, 5000)["bids"] == [["100.00", "0.3"]]
    assert book.view(6002, 5000)["stale"]
    assert not book.view(6001, 5000)["stale"]


@pytest.mark.parametrize(
    "changes",
    [
        {"exchange": "other"},
        {"symbol": "ETH-USD"},
        {"kind": "other"},
        {"received_time_ms": 0},
        {"bids": []},
        {"asks": []},
        {"bids": [("101", "1")]},
        {"bids": [("0", "1")]},
        {"bids": [("100", "-1")]},
        {"bids": [("100", "NaN")]},
    ],
)
def test_invalid_snapshot_fails_closed(changes):
    book = OrderBook("test", "BTC-USD")
    book.apply(snapshot())
    previous = book.bids.copy()
    with pytest.raises(BookError):
        book.apply(snapshot(**changes))
    assert not book.valid
    assert book.bids == previous


def test_sequence_gap_invalidates_and_snapshot_recovers():
    book = OrderBook("test", "BTC-USD")
    book.apply(snapshot())
    with pytest.raises(BookError, match="sequence gap"):
        book.apply(snapshot(kind="delta", sequence=3, previous_sequence=2))
    assert not book.valid
    with pytest.raises(BookError, match="before valid snapshot"):
        book.apply(snapshot(kind="delta", sequence=4, previous_sequence=3))
    assert book.apply(snapshot(sequence=4))


def test_out_of_order_and_limits():
    book = OrderBook("test", "BTC-USD", max_levels=1)
    book.apply(snapshot())
    with pytest.raises(BookError, match="out-of-order"):
        book.apply(snapshot(kind="delta", sequence=2, previous_sequence=1, received_time_ms=999))
    with pytest.raises(BookError, match="oversized"):
        book.apply(snapshot(bids=[("98", "1"), ("99", "1")]))
    book.apply(snapshot())
    with pytest.raises(BookError, match="level limit"):
        book.apply(snapshot(kind="delta", sequence=2, previous_sequence=1, bids=[("99", "1")]))


def test_unsequenced_stream_and_invalidation():
    book = OrderBook("test", "BTC-USD")
    event = snapshot(sequence=None)
    book.apply(event)
    assert book.apply(replace(event, kind="delta", received_time_ms=1001))
    book.invalidate("disconnected")
    assert book.view(1001, 5000)["stale"]


def test_clock_rollback_fails_closed():
    book = OrderBook("test", "BTC-USD")
    book.apply(snapshot())
    assert book.view(999, 5000)["stale"]


@pytest.mark.parametrize("value", [True, -1, "1", 1.2])
def test_invalid_sequence_types(value):
    book = OrderBook("test", "BTC-USD")
    with pytest.raises(BookError):
        book.apply(snapshot(sequence=value))


def test_sequence_cannot_disappear():
    book = OrderBook("test", "BTC-USD")
    book.apply(snapshot())
    with pytest.raises(BookError, match="lost sequence"):
        book.apply(snapshot(kind="delta", sequence=None))


@pytest.mark.parametrize("value", [float("nan"), float("inf"), True, -1, "1", 2**63])
def test_optional_exchange_timestamp_rejects_non_integer_or_out_of_range_values(value):
    book = OrderBook("test", "BTC-USD")
    with pytest.raises(BookError, match="exchange timestamp"):
        book.apply(snapshot(exchange_time_ms=value))
    assert not book.valid


def test_receive_timestamp_requires_storable_int64():
    book = OrderBook("test", "BTC-USD")
    with pytest.raises(BookError, match="int64"):
        book.apply(snapshot(received_time_ms=2**63))
