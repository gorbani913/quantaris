"""Bounded real public multi-market reliability evidence; no private API/order path."""

from __future__ import annotations

import argparse
import asyncio
import hashlib
import json
from pathlib import Path
import tempfile
import time

from quantaris.config import Settings
from quantaris.runtime import Engine


def fingerprints():
    return {
        str(path).replace("\\", "/"): hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
        for path in Path("src/quantaris").rglob("*.py")
    }


async def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seconds", type=int, default=300)
    parser.add_argument("--warmup-seconds", type=int, default=600)
    parser.add_argument("--output", default="docs/testing/RELIABILITY_RESULTS.json")
    args = parser.parse_args()
    if not 30 <= args.seconds <= 3600 or not 60 <= args.warmup_seconds <= 1800:
        raise ValueError("invalid bounded reliability duration")
    local = Path("evidence/local")
    await asyncio.to_thread(local.mkdir, parents=True, exist_ok=True)
    source_before = await asyncio.to_thread(fingerprints)
    with tempfile.TemporaryDirectory(prefix="reliability-", dir=local) as folder:
        engine = Engine(Settings(db=str(Path(folder) / "market.db")))
        started = time.monotonic()
        result = {
            "suite": "real_public_multi_market",
            "phase": "warmup",
            "source_fingerprints": {path: {"sha256": value} for path, value in source_before.items()},
        }
        try:
            await engine.start()
            while time.monotonic() - started < args.warmup_seconds:
                view = await asyncio.to_thread(engine.snapshot)
                fresh = {book["exchange"] for book in view["books"] if book["valid"] and not book["stale"]}
                if len(fresh) >= 5:
                    break
                await asyncio.sleep(1)
            else:
                result.update(
                    {
                        "status": "blocked",
                        "reason": "five fresh eligible public venues not reached within warmup",
                        "last_snapshot": view,
                    }
                )
                return
            warmup = time.monotonic() - started
            print(
                json.dumps(
                    {
                        "phase": "measuring",
                        "warmup_seconds": warmup,
                        "catalog": engine.catalog_view()["counts"],
                    }
                ),
                flush=True,
            )
            initial = {name: dict(state) for name, state in engine.states.items()}
            samples, fresh_samples, max_books = 0, {}, 0
            clock_offsets = {}
            measure_start = time.monotonic()
            while time.monotonic() - measure_start < args.seconds:
                view = await asyncio.to_thread(engine.snapshot)
                samples += 1
                max_books = max(max_books, len(view["books"]))
                fresh = {book["exchange"] for book in view["books"] if book["valid"] and not book["stale"]}
                for name in fresh:
                    fresh_samples[name] = fresh_samples.get(name, 0) + 1
                for book in view["books"]:
                    if book.get("exchange_time_ms") is not None:
                        clock_offsets[book["exchange"]] = book["received_time_ms"] - book["exchange_time_ms"]
                await asyncio.sleep(1)
            await asyncio.to_thread(engine.writer.flush, 30)
            final = await asyncio.to_thread(engine.snapshot)
            catalog = engine.catalog_view()
            result.update(
                {
                    "status": "measured",
                    "phase": "complete",
                    "warmup_seconds": warmup,
                    "measured_seconds": time.monotonic() - measure_start,
                    "total_seconds": time.monotonic() - started,
                    "samples": samples,
                    "catalog_counts": catalog["counts"],
                    "selection": catalog["selection"],
                    "exchange_results": [
                        {
                            **state,
                            "measured_messages": state["messages"] - initial.get(name, {}).get("messages", 0),
                            "measured_errors": state["errors"] - initial.get(name, {}).get("errors", 0),
                            "measured_reconnects": state["reconnects"]
                            - initial.get(name, {}).get("reconnects", 0),
                            "fresh_sample_fraction": fresh_samples.get(name, 0) / samples,
                        }
                        for name, state in engine.states.items()
                    ],
                    "maximum_cached_books": max_books,
                    "final_snapshot": final,
                    "storage": engine.store.capacity(),
                    "clock_receive_minus_source_ms": clock_offsets,
                    "clock_limit": "Uncalibrated wall clocks; signed differences are not measured one-way network latency.",
                    "source_changed_during_run": await asyncio.to_thread(fingerprints) != source_before,
                }
            )
            # Replay every active stream from actual durable checkpoints, never publish it as live.
            result["replay_checks"] = []
            for exchange, symbol in list(engine.subscriptions):
                history = await asyncio.to_thread(engine.store.reconstruct, exchange, symbol)
                result["replay_checks"].append(
                    {
                        "exchange": exchange,
                        "symbol": symbol,
                        "valid": history["valid"],
                        "historical": history["historical"],
                        "stale": history["stale"],
                    }
                )
        finally:
            await engine.close()
            output = Path(args.output)
            output.parent.mkdir(parents=True, exist_ok=True)
            await asyncio.to_thread(output.write_text, json.dumps(result, indent=2) + "\n", encoding="utf-8")
            print(
                json.dumps(
                    {
                        key: result.get(key)
                        for key in (
                            "status",
                            "warmup_seconds",
                            "measured_seconds",
                            "catalog_counts",
                            "source_changed_during_run",
                        )
                    }
                ),
                flush=True,
            )


if __name__ == "__main__":
    asyncio.run(main())
