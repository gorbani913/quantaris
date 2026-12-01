"""Read-only same-origin loopback API. No authentication or execution endpoints."""
from contextlib import asynccontextmanager
from pathlib import Path
import shutil

from fastapi import FastAPI, Query
from fastapi.responses import FileResponse, PlainTextResponse
from fastapi.staticfiles import StaticFiles
from starlette.middleware.trustedhost import TrustedHostMiddleware
import psutil

from .config import Settings
from .engine import Engine
from .schemas import Health, Status
from .adapters.base import Market

STATIC = Path(__file__).parent / "static"


def create_app(settings: Settings | None = None, adapters=None) -> FastAPI:
    config = settings or Settings.from_env()

    @asynccontextmanager
    async def lifespan(app):
        engine = Engine(config, adapters=adapters)
        app.state.engine = engine
        await engine.start()
        try:
            yield
        finally:
            await engine.close()

    app = FastAPI(title="Quantaris Public Market Data", version="0.1.0", lifespan=lifespan,
                  docs_url=None, redoc_url=None)
    process = psutil.Process()
    process.cpu_percent()
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost", "[::1]", "testserver"])

    @app.middleware("http")
    async def security_headers(request, call_next):
        response = await call_next(request)
        response.headers.update({
            "Content-Security-Policy": "default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self'; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'",
            "X-Content-Type-Options": "nosniff", "Referrer-Policy": "no-referrer",
            "X-Frame-Options": "DENY", "Cache-Control": "no-store",
        })
        return response

    @app.get("/healthz", response_model=Health)
    async def health():
        return {"status": "ok", "mode": config.mode, "live_trading_enabled": False}

    @app.get("/api/v1/status", response_model=Status)
    async def status():
        data = app.state.engine.snapshot()
        directory = Path(config.db).parent
        storage = sum(p.stat().st_size for p in directory.glob(Path(config.db).name + "*")) if config.db != ":memory:" else 0
        data["resources"] = {"cpu_percent": process.cpu_percent(), "memory_bytes": process.memory_info().rss,
                             "storage_bytes": storage, "disk_free_bytes": shutil.disk_usage(directory).free}
        return data

    @app.get("/api/v1/markets", response_model=list[Market])
    async def markets():
        return app.state.engine.market_views()

    @app.get("/api/v1/events")
    async def events(since_ms: int = Query(0, ge=0), limit: int = Query(100, ge=1, le=10000)):
        return app.state.engine.store.replay(since_ms, limit)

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
