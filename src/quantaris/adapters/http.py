"""Small public HTTP boundary with bounded requests and explicit throttling."""

from __future__ import annotations

import json
import time
from decimal import Decimal
from typing import Any

import httpx

from .base import AdapterError, RateLimited


class PublicHTTP:
    def __init__(self, client: httpx.AsyncClient | None = None) -> None:
        self._owned = client is None
        self.client = client or httpx.AsyncClient(timeout=15.0, follow_redirects=False)
        self.rest_latency_ms: float | None = None
        self.ws_connect_latency_ms: float | None = None

    async def get_json(self, url: str, **params: Any) -> dict | list:
        start = time.perf_counter()
        async with self.client.stream(
            "GET", url, params=params, timeout=15.0, follow_redirects=False
        ) as response:
            self.rest_latency_ms = (time.perf_counter() - start) * 1000
            if response.status_code in (418, 429):
                try:
                    delay = float(response.headers.get("Retry-After", "60"))
                except ValueError:
                    delay = 60.0
                raise RateLimited(delay)
            response.raise_for_status()
            size = 0
            chunks = []
            async for chunk in response.aiter_bytes():
                size += len(chunk)
                if size > 20_000_000:
                    raise AdapterError("Public response exceeded size limit")
                chunks.append(chunk)
            value = json.loads(b"".join(chunks), parse_float=Decimal)
        self.rest_latency_ms = (time.perf_counter() - start) * 1000
        if not isinstance(value, (dict, list)):
            raise AdapterError("Expected public JSON object or list")
        return value

    async def get(self, url: str, **params: Any) -> dict:
        value = await self.get_json(url, **params)
        if not isinstance(value, dict):
            raise AdapterError("Expected public endpoint object")
        return value

    async def get_list(self, url: str, **params: Any) -> list:
        value = await self.get_json(url, **params)
        if not isinstance(value, list):
            raise AdapterError("Expected public endpoint list")
        return value

    async def close(self) -> None:
        if self._owned:
            await self.client.aclose()
