"""Deterministic CPU/book benchmark. This measures neither network nor execution latency."""

import argparse
import json
import statistics
import time

from quantaris.adapters.base import BookEvent
from quantaris.domain import OrderBook


def run(iterations=10000):
    book = OrderBook("benchmark", "BTC-USD")
    book.apply(BookEvent("benchmark", "BTC-USD", [("100.00", "1")], [("100.01", "1")], "snapshot", 0))
    samples = []
    for i in range(1, iterations + 1):
        event = BookEvent("benchmark", "BTC-USD", [("100.00", "0.1")], [], "delta", i, i - 1)
        start = time.perf_counter_ns()
        book.apply(event)
        samples.append((time.perf_counter_ns() - start) / 1000)
    samples.sort()
    result = {
        "name": "single_level_delta_no_io",
        "iterations": iterations,
        "unit": "microseconds",
        "p50": statistics.median(samples),
        "p95": samples[int(iterations * 0.95)],
        "p99": samples[int(iterations * 0.99)],
        "max": max(samples),
        "includes_network": False,
        "includes_storage": False,
    }
    # A deliberately generous absolute CI budget catches catastrophic regressions;
    # cross-host comparisons require a controlled baseline.
    if result["p99"] > 10000:
        raise SystemExit("p99 exceeded 10ms book update budget")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output")
    args = parser.parse_args()
    result = json.dumps(run(), indent=2)
    if args.output:
        from pathlib import Path

        Path(args.output).parent.mkdir(parents=True, exist_ok=True)
        Path(args.output).write_text(result + "\n", encoding="utf-8")
    print(result)
