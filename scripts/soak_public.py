"""Bounded public-only recovery diagnostic; never a trading or long-run reliability claim."""

import asyncio
import json
from pathlib import Path
import tempfile
import time

from quantaris.config import Settings
from quantaris.engine import Engine, now_ms


async def main():
    with tempfile.TemporaryDirectory(prefix="quantaris-soak-") as folder:
        engine = Engine(Settings(db=str(Path(folder) / "market.db")))
        failures = []
        previous = {}
        started = time.monotonic()
        try:
            await engine.start()
            while time.monotonic() - started < 45:
                for name, state in engine.states.items():
                    if state["errors"] != previous.get(name, 0):
                        failures.append(
                            {
                                "elapsed_seconds": round(time.monotonic() - started, 2),
                                "exchange": name,
                                "error": state["error"],
                                "errors": state["errors"],
                                "book_reasons": [
                                    b.reason for (venue, _), b in engine.books.items() if venue == name
                                ],
                            }
                        )
                        previous[name] = state["errors"]
                await asyncio.sleep(0.05)
            result = {
                "duration_seconds": round(time.monotonic() - started, 2),
                "states": list(engine.states.values()),
                "failures": failures,
                "books": [
                    {
                        "exchange": b.exchange,
                        "symbol": b.symbol,
                        "valid": b.valid,
                        "stale": not b.valid
                        or not 0 <= now_ms() - b.received_time_ms <= engine.settings.stale_ms,
                        "age_ms": now_ms() - b.received_time_ms,
                        "reason": b.reason,
                        "bids_count": len(b.bids),
                        "asks_count": len(b.asks),
                    }
                    for b in engine.books.values()
                ],
            }
            output = Path("docs/testing/PUBLIC_SOAK_RESULTS.json")
            output.parent.mkdir(parents=True, exist_ok=True)
            await asyncio.to_thread(output.write_text, json.dumps(result, indent=2) + "\n", encoding="utf-8")
            print(json.dumps(result, indent=2))
        finally:
            await engine.close()


if __name__ == "__main__":
    asyncio.run(main())
