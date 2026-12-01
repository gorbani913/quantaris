# ADR 0001 — Local modular Python foundation

Date: 2026-12-01. Status: selected for initial Phase 1 implementation; verification tracked separately.

The mandate proposes Rust/Tokio, FastAPI, Next/React, PostgreSQL and optional analytical storage, and permits justified alternatives. Initial workload is local single-user public market monitoring. Python 3.13 and Node are available; Rust was not found on the initial PATH. No execution throughput requirement has been measured.

Use one modular Python process with FastAPI, asynchronous adapters, Decimal domain arithmetic, SQLite transactional history and same-origin static HTML/CSS/JavaScript. Keep exchange protocol, domain, ingestion, persistence and presentation boundaries explicit. CPU-only operation is mandatory; private execution is absent.

Rust/Tokio adds a second toolchain and integration boundary before measured need. Next/React adds build/runtime surface to a read-only dashboard. PostgreSQL/ClickHouse adds database service operations. SQLite permits transactional portable local storage; static UI meets current presentation needs without npm runtime.

Python event-loop work, SQLite writes and history queries require bounded operation and measurement. This decision makes no production trading performance claim. Reconsider Rust after profiling cannot meet measured latency/throughput targets; PostgreSQL at hosted or multi-writer requirements; analytical storage at measured volume/query limits; React at richer application interaction needs. Material later architecture changes require owner approval.
