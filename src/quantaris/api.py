"""Read-only same-origin loopback API. No authentication or execution endpoints."""

from contextlib import asynccontextmanager
import asyncio
from pathlib import Path
import shutil

from fastapi import FastAPI, Query, HTTPException
from fastapi.responses import FileResponse, PlainTextResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from starlette.middleware.trustedhost import TrustedHostMiddleware
import psutil

from .config import Settings
from .engine import Engine
from .schemas import Health, Status, CatalogMarket, CatalogResponse, HistoricalBook, StoredEvent
from pydantic import TypeAdapter

STATIC = Path(__file__).parent / "static"


def create_app(settings: Settings | None = None, adapters=None) -> FastAPI:
    config = settings or Settings.from_env()

    @asynccontextmanager
    async def lifespan(app):
        engine = Engine(config, adapters=adapters)
        app.state.engine = engine
        try:
            await engine.start()
            yield
        finally:
            await engine.close()

    app = FastAPI(
        title="Quantaris Public Market Data",
        version="0.1.0",
        lifespan=lifespan,
        docs_url=None,
        redoc_url=None,
    )
    process = psutil.Process()
    process.cpu_percent()
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost", "[::1]", "testserver"])

    @app.middleware("http")
    async def security_headers(request, call_next):
        response = await call_next(request)
        response.headers.update(
            {
                "Content-Security-Policy": "default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self'; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'",
                "X-Content-Type-Options": "nosniff",
                "Referrer-Policy": "no-referrer",
                "X-Frame-Options": "DENY",
                "Cache-Control": "no-store",
            }
        )
        return response

    @app.get("/healthz", response_model=Health)
    async def health():
        return {
            "status": "ok",
            "application": "quantaris",
            "mode": config.mode,
            "live_trading_enabled": False,
        }

    @app.get("/api/v1/status", response_model=Status)
    async def status():
        def build():
            data = app.state.engine.snapshot()
            directory = Path(config.db).parent
            storage = app.state.engine.store.capacity()["storage_bytes"]
            data["resources"] = {
                "cpu_percent": process.cpu_percent(),
                "memory_bytes": process.memory_info().rss,
                "storage_bytes": storage,
                "disk_free_bytes": shutil.disk_usage(directory).free,
            }
            return data

        return await asyncio.to_thread(build)

    @app.get("/api/v1/markets", response_model=list[CatalogMarket])
    async def markets():
        def render():
            adapter = TypeAdapter(list[CatalogMarket])
            values = adapter.validate_python(app.state.engine.market_views())
            return JSONResponse(adapter.dump_python(values, mode="json"))

        return await asyncio.to_thread(render)

    @app.get("/api/v1/catalog", response_model=CatalogResponse)
    async def catalog():
        return await asyncio.to_thread(
            lambda: JSONResponse(
                CatalogResponse.model_validate(app.state.engine.catalog_view()).model_dump(mode="json")
            )
        )

    @app.get("/api/v1/events", response_model=list[StoredEvent])
    async def events(
        since_ms: int = Query(0, ge=0),
        limit: int = Query(100, ge=1, le=10000),
        after_id: int = Query(0, ge=0),
    ):
        try:
            return await asyncio.to_thread(
                lambda: JSONResponse(app.state.engine.store.replay(since_ms, limit, after_id))
            )
        except ValueError as exc:
            raise HTTPException(409, "Retained event data exceeds the supported history contract") from exc

    @app.get("/api/v1/replay", response_model=HistoricalBook)
    async def replay(
        exchange: str = Query(min_length=1, max_length=30, pattern="^[a-z0-9_]+$"),
        symbol: str = Query(min_length=3, max_length=55, pattern="^[A-Z0-9]+-[A-Z0-9]+$"),
        at_ms: int | None = Query(None, ge=0),
    ):
        try:
            return await asyncio.to_thread(app.state.engine.store.reconstruct, exchange, symbol, at_ms)
        except ValueError as exc:
            raise HTTPException(404, "No valid retained snapshot is available") from exc

    @app.get("/metrics", response_class=PlainTextResponse)
    async def metrics():
        snapshot = app.state.engine.snapshot()
        lines = ["# TYPE quantaris_live_trading_enabled gauge", "quantaris_live_trading_enabled 0"]
        for state in snapshot["exchanges"]:
            exchange = state["exchange"]
            if not exchange.replace("_", "").replace("-", "").isalnum():
                continue
            for key in ("messages", "errors", "reconnects"):
                lines.append(f'quantaris_{key}_total{{exchange="{exchange}"}} {state[key]}')
        return "\n".join(lines) + "\n"

    @app.get("/", include_in_schema=False)
    async def dashboard():
        return FileResponse(STATIC / "index.html")

    if STATIC.exists():
        app.mount("/static", StaticFiles(directory=STATIC), name="static")
    return app
