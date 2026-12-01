"use strict";

(() => {
  const byId = (id) => document.getElementById(id);
  const state = { status: null, selection: null, exchange: "", search: "", sample: null, busy: false, observedAt: null, serverNow: null };
  const names = { coinbase: "Coinbase", binance_us: "Binance.US", binanceus: "Binance.US", bitrue: "Bitrue" };
  const text = (value, fallback = "—") => value === null || value === undefined ? fallback : String(value);
  const element = (tag, className, content) => {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (content !== undefined) node.textContent = text(content);
    return node;
  };
  const put = (id, value) => { byId(id).textContent = text(value); };
  const finite = (value) => typeof value === "number" && Number.isFinite(value);
  const number = (value, digits = 0) => finite(value) ? value.toLocaleString(undefined, { maximumFractionDigits: digits }) : "—";
  const latency = (value) => finite(value) ? `${number(value, 1)} ms` : "—";
  const exchangeName = (name) => names[name] || text(name);
  const age = (timestamp, now) => {
    if (!finite(timestamp) || !finite(now)) return "No events";
    const seconds = Math.max(0, (now - timestamp) / 1000);
    return seconds < 60 ? `${number(seconds, 1)}s ago` : seconds < 3600 ? `${number(seconds / 60, 1)}m ago` : `${number(seconds / 3600, 1)}h ago`;
  };
  const bytes = (value) => {
    if (!finite(value)) return "—";
    if (value < 1024) return `${number(value)} B`;
    if (value < 1024 ** 2) return `${number(value / 1024, 1)} KiB`;
    if (value < 1024 ** 3) return `${number(value / 1024 ** 2, 1)} MiB`;
    return `${number(value / 1024 ** 3, 1)} GiB`;
  };
  const badge = (label, kind) => element("span", `badge ${kind}`, label);
  const bookKey = (book) => `${book.exchange}:${book.symbol}`;
  const bookValid = (book) => book.valid === true && book.stale === false;
  const bookState = (book) => book.valid !== true ? ["INVALID", "error"] : book.stale !== false ? ["STALE", "warning"] : ["FRESH", "ok"];

  function renderExchanges(exchanges) {
    const cards = exchanges.map((exchange) => {
      const connected = exchange.status === "connected";
      const card = element("article", "exchange-card");
      const heading = element("div", "exchange-card-heading");
      const title = element("div");
      title.append(element("h3", "exchange-name", exchangeName(exchange.exchange)), element("div", "exchange-card-subtitle", `${number(exchange.markets_count)} discovered markets`));
      heading.append(title, badge(text(exchange.status, "unknown").toUpperCase(), connected ? "ok" : "warning"));
      const stats = element("dl", "exchange-stats");
      for (const [label, value] of [["REST round trip", latency(exchange.rest_latency_ms)], ["WS connect", latency(exchange.ws_connect_latency_ms)], ["Messages", number(exchange.messages)]]) {
        const stat = element("div", "exchange-stat");
        stat.append(element("dt", "", label), element("dd", "", value));
        stats.append(stat);
      }
      const detail = element("div", "exchange-detail");
      const percentiles = exchange.latency || {};
      detail.append(element("span", "", `Processing P95 ${latency(percentiles.p95_ms)}`), element("span", "", `${number(exchange.reconnects)} reconnects · ${number(exchange.errors)} errors`));
      card.append(heading, stats, detail);
      if (exchange.error) card.append(element("p", "exchange-error", exchange.error));
      return card;
    });
    byId("exchange-grid").replaceChildren(...(cards.length ? cards : [element("div", "empty-state", "No public exchange adapters are enabled.")]));
    const select = byId("exchange-filter");
    const choices = [element("option", "", "All exchanges")];
    choices[0].value = "";
    for (const exchange of exchanges) {
      const choice = element("option", "", exchangeName(exchange.exchange));
      choice.value = exchange.exchange;
      choices.push(choice);
    }
    select.replaceChildren(...choices);
    select.value = state.exchange;
  }

  function renderMarkets() {
    const snapshot = state.status;
    if (!snapshot) return;
    const books = (snapshot.books || []).filter((book) => (!state.exchange || book.exchange === state.exchange) && text(book.symbol).toLowerCase().includes(state.search));
    if (!books.some((book) => bookKey(book) === state.selection)) state.selection = books.length ? bookKey(books[0]) : null;
    const rows = books.map((book) => {
      const row = element("tr", bookKey(book) === state.selection ? "selected" : "");
      const instrument = element("td");
      const button = element("button", "market-pair", book.symbol);
      button.type = "button";
      button.setAttribute("aria-label", `View order book for ${text(book.symbol)} on ${exchangeName(book.exchange)}`);
      button.setAttribute("aria-pressed", String(bookKey(book) === state.selection));
      button.append(element("small", "", exchangeName(book.exchange)));
      button.addEventListener("click", () => { state.selection = bookKey(book); renderMarkets(); });
      instrument.append(button);
      const bid = book.bids && book.bids.length ? book.bids[0][0] : "—";
      const ask = book.asks && book.asks.length ? book.asks[0][0] : "—";
      const statusCell = element("td");
      statusCell.append(badge(...bookState(book)));
      if (book.reason) statusCell.title = text(book.reason);
      row.append(instrument, element("td", `numeric ${bookValid(book) ? "bid" : "stale-value"}`, bid), element("td", `numeric ${bookValid(book) ? "ask" : "stale-value"}`, ask), element("td", "", age(book.received_time_ms, snapshot.now_ms)), statusCell);
      return row;
    });
    if (!rows.length) {
      const row = element("tr");
      const cell = element("td", "table-empty", state.search || state.exchange ? "No order books match these filters." : "No market snapshots received. Check exchange connectivity and operational alerts.");
      cell.colSpan = 5;
      row.append(cell);
      rows.push(row);
    }
    byId("market-rows").replaceChildren(...rows);
    put("market-count", `${books.length} book${books.length === 1 ? "" : "s"} displayed`);
    renderDepth(books.find((book) => bookKey(book) === state.selection));
  }

  function renderDepth(book) {
    const [label, kind] = book ? bookState(book) : ["NO SELECTION", "neutral"];
    const status = byId("depth-status");
    status.textContent = label;
    status.className = `badge ${kind}`;
    put("depth-symbol", book ? book.symbol : "Select a market");
    put("depth-exchange", book ? exchangeName(book.exchange) : "Validated depth appears here");
    put("depth-sequence", `Sequence: ${book ? text(book.sequence, "Not provided by exchange") : "—"}`);
    for (const side of ["bids", "asks"]) {
      const levels = book && Array.isArray(book[side]) ? book[side].slice(0, 10) : [];
      const rows = levels.map(([price, quantity]) => {
        const row = element("div", `depth-row ${bookValid(book) ? side === "bids" ? "bid" : "ask" : "stale-value"}`);
        row.append(element("span", "", price), element("span", "", quantity));
        return row;
      });
      byId(`depth-${side}`).replaceChildren(...(rows.length ? rows : [element("p", "depth-empty", `No ${side === "bids" ? "bid" : "ask"} levels`)]));
    }
  }

  function render(snapshot) {
    state.status = snapshot;
    state.observedAt = performance.now();
    state.serverNow = snapshot.now_ms;
    const exchanges = Array.isArray(snapshot.exchanges) ? snapshot.exchanges : [];
    const books = Array.isArray(snapshot.books) ? snapshot.books : [];
    const connected = exchanges.filter((exchange) => exchange.status === "connected").length;
    const fresh = books.filter(bookValid).length;
    const totalMessages = exchanges.reduce((total, exchange) => total + (finite(exchange.messages) ? exchange.messages : 0), 0);
    const previous = state.sample;
    let rate = null;
    if (previous && snapshot.started_at_ms === previous.started && snapshot.now_ms > previous.time && totalMessages >= previous.messages) rate = (totalMessages - previous.messages) * 1000 / (snapshot.now_ms - previous.time);
    state.sample = { started: snapshot.started_at_ms, time: snapshot.now_ms, messages: totalMessages };
    put("metric-connected", `${connected} / ${exchanges.length}`);
    put("metric-connections-note", snapshot.source === "fixture" ? "Synthetic local fixture; no exchange connection" : connected ? "Receiving public exchange connectivity" : "No exchange currently connected");
    put("metric-markets", number(exchanges.reduce((total, exchange) => total + (finite(exchange.markets_count) ? exchange.markets_count : 0), 0)));
    put("metric-throughput", number(rate, 1));
    put("metric-fresh", `${fresh} / ${books.length}`);
    put("metric-fresh-note", books.length ? `${books.length - fresh} stale or invalid` : "Waiting for validated snapshots");
    const fixture = snapshot.source === "fixture";
    byId("fixture-warning").hidden = !fixture;
    const source = byId("source-badge");
    source.textContent = fixture ? "SYNTHETIC FIXTURE DATA" : snapshot.source === "public" ? "PUBLIC MARKET DATA" : "DATA SOURCE UNKNOWN";
    source.className = `badge ${fixture || snapshot.source !== "public" ? "warning" : "neutral"}`;
    const resources = snapshot.resources || {};
    put("resource-cpu", finite(resources.cpu_percent) ? `${number(resources.cpu_percent, 1)}%` : "—");
    put("resource-memory", bytes(resources.memory_bytes));
    put("resource-storage", bytes(resources.storage_bytes));
    const uptime = finite(snapshot.now_ms) && finite(snapshot.started_at_ms) ? Math.max(0, (snapshot.now_ms - snapshot.started_at_ms) / 1000) : null;
    put("resource-uptime", uptime === null ? "—" : uptime < 3600 ? `${number(uptime / 60, 1)} min` : `${number(uptime / 3600, 1)} hr`);
    const alerts = Array.isArray(snapshot.alerts) ? [...snapshot.alerts] : [];
    if (snapshot.mode !== "MARKET_DATA_ONLY" || snapshot.live_trading_enabled !== false) alerts.unshift("SAFETY CONTRACT VIOLATION: the API did not confirm market-data-only mode with live trading disabled. Stop the application and inspect its configuration.");
    byId("alerts-list").replaceChildren(...(alerts.length ? alerts.map((alert) => element("li", "", alert)) : [element("li", "muted", "No operational alerts reported.")]));
    put("alerts-count", `${alerts.length} ACTIVE`);
    byId("alerts-count").className = `badge ${alerts.length ? "warning" : "neutral"}`;
    renderExchanges(exchanges);
    renderMarkets();
    put("last-updated", finite(snapshot.now_ms) ? `Last update ${new Date(snapshot.now_ms).toLocaleTimeString()}` : "Status received; timestamp unavailable");
  }

  function freshnessTick() {
    if (!state.status || !finite(state.serverNow)) return;
    // Advance the server observation with a monotonic local duration. A hung
    // request cannot leave an old snapshot labeled fresh until its timeout.
    const current = state.serverNow + Math.max(0, performance.now() - state.observedAt);
    const threshold = finite(state.status.stale_ms) ? state.status.stale_ms : 5000;
    state.status.now_ms = current;
    state.status.books = (state.status.books || []).map((book) => ({ ...book, stale: book.stale !== false || !finite(book.received_time_ms) || current - book.received_time_ms > threshold }));
    const fresh = state.status.books.filter(bookValid).length;
    if (byId("api-error").hidden) {
      put("metric-fresh", `${fresh} / ${state.status.books.length}`);
      put("metric-fresh-note", state.status.books.length ? `${state.status.books.length - fresh} stale or invalid` : "Waiting for validated snapshots");
    }
    renderMarkets();
  }

  async function poll() {
    if (state.busy) return;
    state.busy = true;
    try {
      const response = await fetch("/api/v1/status", { cache: "no-store", signal: AbortSignal.timeout(7000) });
      if (!response.ok) throw new Error(`Local API returned HTTP ${response.status}`);
      const snapshot = await response.json();
      render(snapshot);
      byId("api-error").hidden = true;
      byId("api-indicator").className = "indicator ok";
      put("api-state", "Local API connected");
    } catch (error) {
      byId("api-error").hidden = false;
      put("api-error", `Local API unavailable. Displayed market data is stale. ${text(error.message, "Connection failed")}`);
      byId("api-indicator").className = "indicator error";
      put("api-state", "Local API disconnected");
      state.sample = null;
      put("metric-throughput", "—");
      put("metric-connected", "—");
      put("metric-connections-note", "Connectivity status unavailable");
      put("metric-fresh", "0 verified");
      put("metric-fresh-note", "API disconnected; all displayed books stale");
      if (state.status) {
        state.status.books = (state.status.books || []).map((book) => ({ ...book, stale: true }));
        state.status.exchanges = (state.status.exchanges || []).map((exchange) => ({ ...exchange, status: "unknown" }));
        state.status.now_ms = state.serverNow + Math.max(0, performance.now() - state.observedAt);
        renderExchanges(state.status.exchanges);
        renderMarkets();
      }
    } finally {
      state.busy = false;
      setTimeout(poll, 2000);
    }
  }

  byId("exchange-filter").addEventListener("change", (event) => { state.exchange = event.target.value; renderMarkets(); });
  byId("market-search").addEventListener("input", (event) => { state.search = event.target.value.trim().toLowerCase(); renderMarkets(); });
  const clock = () => { put("local-clock", new Date().toLocaleTimeString()); freshnessTick(); };
  clock();
  setInterval(clock, 1000);
  poll();
})();
