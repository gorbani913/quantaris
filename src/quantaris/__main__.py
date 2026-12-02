"""Local launcher with explicit service identity and safe port-conflict handling."""

from __future__ import annotations

import argparse
from dataclasses import replace
import json
import logging
import socket

import uvicorn

from .api import create_app
from .config import Settings


class JsonFormatter(logging.Formatter):
    def format(self, record):
        return json.dumps(
            {
                "level": record.levelname,
                "event": record.getMessage(),
                "exchange": getattr(record, "exchange", None),
                "error_type": getattr(record, "error_type", None),
            }
        )


def bind_local(settings: Settings, strict_port: bool = False):
    """Reserve a loopback socket without stopping or replacing another service."""
    family = socket.AF_INET6 if settings.host == "::1" else socket.AF_INET
    host = "127.0.0.1" if settings.host == "localhost" else settings.host
    last = settings.port if strict_port else min(65535, settings.port + 20)
    for port in range(settings.port, last + 1):
        listener = socket.socket(family, socket.SOCK_STREAM)
        if hasattr(socket, "SO_EXCLUSIVEADDRUSE"):
            listener.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        try:
            listener.bind((host, port))
            listener.listen(128)
            listener.setblocking(False)
            return replace(settings, host=host, port=port), listener
        except OSError:
            listener.close()
    raise OSError(
        "Requested loopback ports are occupied; choose QUANTARIS_PORT or --port. No existing service was stopped."
    )


def main():
    parser = argparse.ArgumentParser(description="Quantaris public market monitoring; no trading")
    parser.add_argument("--port", type=int)
    parser.add_argument("--strict-port", action="store_true")
    parser.add_argument("--fixture", action="store_true", help="Clearly labelled synthetic offline input")
    args = parser.parse_args()
    settings = Settings.from_env()
    if args.port is not None:
        settings = replace(settings, port=args.port)
    if args.fixture:
        settings = replace(settings, source="fixture")
    requested = settings.port
    try:
        settings, listener = bind_local(settings, args.strict_port)
    except OSError as exc:
        parser.exit(2, str(exc) + "\n")
    host = f"[{settings.host}]" if ":" in settings.host else settings.host
    url = f"http://{host}:{settings.port}/"
    if settings.port != requested:
        print(
            f"Port {requested} is occupied by another service; Quantaris reserved {settings.port}. No service was stopped.",
            flush=True,
        )
    print(f"Quantaris: {url}  mode=MARKET_DATA_ONLY source={settings.source}", flush=True)
    handler = logging.StreamHandler()
    handler.setFormatter(JsonFormatter())
    logging.getLogger("quantaris").addHandler(handler)
    logging.getLogger("quantaris").setLevel(logging.INFO)
    server = uvicorn.Server(
        uvicorn.Config(create_app(settings), host=settings.host, port=settings.port, access_log=False)
    )
    try:
        server.run(sockets=[listener])
    finally:
        listener.close()


if __name__ == "__main__":
    main()
