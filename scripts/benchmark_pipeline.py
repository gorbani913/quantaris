"""Reproducible synthetic offered loads, durable history and concurrent API reads.

Offered target rates are not claimed production capabilities. Backpressure and
drain time count against achieved throughput. No exchange network is contacted.
"""

from __future__ import annotations

import argparse
import asyncio
import json
from pathlib import Path
import statistics
import tempfile
import time

import httpx
import psutil

from quantaris.adapters.base import BookEvent
from quantaris.api import create_app
from quantaris.config import Settings
from quantaris.runtime import now_ms


def distribution(values):
    samples = sorted(values)
    return {
        "samples": len(samples),
        "p50_ms": statistics.median(samples) if samples else None,
        "p95_ms": samples[int((len(samples) - 1) * 0.95)] if samples else None,
        "p99_ms": samples[int((len(samples) - 1) * 0.99)] if samples else None,
        "max_ms": max(samples) if samples else None,
    }


async def workload(rate: int, seconds: float, directory: Path):
    path = directory / f"load-{rate}.db"
    app = create_app(Settings(db=str(path)), adapters=[])
    process = psutil.Process()
    process.cpu_percent()
    async with app.router.lifespan_context(app):
        engine = app.state.engine
        for market in range(10):
            await engine.submit(
                BookEvent(
                    "benchmark",
                    f"ASSET{market}-USD",
                    [(str(100 - level), "1") for level in range(20)],
                    [(str(101 + level), "1") for level in range(20)],
                    "snapshot",
                    0,
                )
            )
        await asyncio.to_thread(engine.writer.flush)
        storage_before = engine.store.capacity()["storage_bytes"]
        target = max(10, int(rate * seconds))
        finished = asyncio.Event()
        api_latencies, api_errors = [], []
        pending = set()

        async def probe():
            async with httpx.AsyncClient(
                transport=httpx.ASGITransport(app), base_url="http://localhost"
            ) as client:
                while not finished.is_set():
                    started = time.perf_counter_ns()
                    try:
                        response = await asyncio.wait_for(client.get("/api/v1/status"), timeout=5)
                        if response.status_code != 200:
                            api_errors.append(response.status_code)
                    except Exception as exc:
                        api_errors.append(type(exc).__name__)
                    api_latencies.append((time.perf_counter_ns() - started) / 1_000_000)
                    await asyncio.sleep(0.02)

        probe_task = asyncio.create_task(probe())
        started = time.perf_counter()
        offered = 0
        max_schedule_lag_ms = 0.0
        while offered < target:
            elapsed = time.perf_counter() - started
            due = min(target, int(elapsed * rate))
            if due <= offered:
                await asyncio.sleep(0.002)
                continue
            for _ in range(min(128, due - offered)):
                if engine.ingress.qsize() >= engine.settings.ingress_queue_size - 128:
                    await asyncio.wait_for(engine.ingress.join(), timeout=30)
                market, sequence = offered % 10, offered // 10 + 1
                event = BookEvent(
                    "benchmark",
                    f"ASSET{market}-USD",
                    [("100", str(1 + offered % 7))],
                    [],
                    "delta",
                    sequence,
                    sequence - 1,
                    received_time_ms=now_ms(),
                )
                pending.add(await engine.enqueue(event))
                offered += 1
            for future in list(pending):
                if future.done():
                    if future.exception() is not None:
                        failure = {
                            "offered_target_events_per_second": rate,
                            "offered_events": offered,
                            "first_observed_error": type(future.exception()).__name__,
                            "invalid_book_reasons": sorted(
                                {book.reason for book in engine.books.values() if not book.valid}
                            ),
                            "persistence": engine.writer.metrics(),
                            "ingress": engine.snapshot()["ingress"],
                        }
                        await asyncio.to_thread(
                            Path("docs/testing/PIPELINE_OVERLOAD_BASELINE.json").write_text,
                            json.dumps(failure, indent=2) + "\n",
                            encoding="utf-8",
                        )
                    assert future.result() is True
                    pending.remove(future)
            max_schedule_lag_ms = max(
                max_schedule_lag_ms, (time.perf_counter() - started - offered / rate) * 1000
            )
            await asyncio.sleep(0)
        producer_seconds = time.perf_counter() - started
        await asyncio.gather(*pending)
        flush_start = time.perf_counter_ns()
        await asyncio.to_thread(engine.writer.flush, 30)
        flush_ms = (time.perf_counter_ns() - flush_start) / 1_000_000
        elapsed = time.perf_counter() - started
        await asyncio.get_running_loop().run_in_executor(engine._executor, engine._publish_dirty)
        finished.set()
        await probe_task
        snapshot = engine.snapshot()
        consistency = all(book.valid for book in engine.books.values()) and len(engine.books) == 10
        storage_after = engine.store.capacity()["storage_bytes"]
        result = {
            "offered_target_events_per_second": rate,
            "synthetic_events": offered,
            "requested_seconds": seconds,
            "producer_seconds": producer_seconds,
            "completed_and_durable_seconds": elapsed,
            "achieved_durable_events_per_second": offered / elapsed,
            "max_producer_schedule_lag_ms": max_schedule_lag_ms,
            "processing_latency_last_2048": engine._percentiles(list(engine.processing_ms)),
            "ingress_latency_last_2048": engine._percentiles(list(engine.arrival_ms)),
            "api_latency": distribution(api_latencies),
            "api_errors": api_errors,
            "persistence": snapshot["persistence"],
            "ingress": snapshot["ingress"],
            "persistence_final_flush_ms": flush_ms,
            "storage_growth_bytes": storage_after - storage_before,
            "estimated_storage_bytes_per_accepted_event": (storage_after - storage_before) / offered,
            "cpu_percent_process": process.cpu_percent(),
            "resident_memory_bytes": process.memory_info().rss,
            "books_consistent": consistency,
            "includes_network": False,
            "book_depth_levels_per_side": 20,
            "monitored_synthetic_markets": 10,
        }
        assert consistency and not api_errors
        assert result["persistence"]["queue_depth"] == 0
        assert result["persistence"]["error"] is None
        assert result["persistence"]["rejected_events"] == 0
        assert result["ingress"]["rejected_events"] == 0
        return result


async def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seconds", type=float, default=2)
    parser.add_argument("--output", default="docs/testing/PIPELINE_BENCHMARK_RESULTS.json")
    args = parser.parse_args()
    if not 0.1 <= args.seconds <= 30:
        raise ValueError("benchmark duration must be 0.1..30 seconds per target")
    local = Path("evidence/local")
    await asyncio.to_thread(local.mkdir, parents=True, exist_ok=True)
    results = []
    with tempfile.TemporaryDirectory(prefix="pipeline-", dir=local) as directory:
        for rate in (100, 1000, 5000, 10000):
            result = await workload(rate, args.seconds, Path(directory))
            results.append(result)
            print(
                json.dumps(
                    {
                        key: result[key]
                        for key in (
                            "offered_target_events_per_second",
                            "achieved_durable_events_per_second",
                            "books_consistent",
                            "api_latency",
                        )
                    }
                )
            )
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    await asyncio.to_thread(
        output.write_text,
        json.dumps(
            {
                "suite": "synthetic_pipeline",
                "workloads": results,
                "limits": "20-level books and local disk; offered targets are not guaranteed capabilities. API/worker/commit costs included. Live exchange measurements are separate.",
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    asyncio.run(main())
