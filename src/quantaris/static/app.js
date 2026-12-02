"use strict";

(() => {
  const byId = (id) => document.getElementById(id);
  const state = { status: null, selection: null, exchange: "", search: "", sample: null, busy: false, observedAt: null, serverNow: null, catalog: null, catalogBusy: false, catalogPage: 0, catalogView: "catalog", quote: "", scope: "" };
  const names = { coinbase: "Coinbase", binance_us: "Binance.US", binanceus: "Binance.US", bitrue: "Bitrue", kraken: "Kraken", gemini: "Gemini", bitstamp: "Bitstamp", crypto_com: "Crypto.com" };
  const PAGE_SIZE = 50;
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
  const decimal = (value) => typeof value === "string" && /^[0-9]+(?:\.[0-9]+)?$/.test(value) ? value : "Unavailable";
  const marketMetadata = (book) => state.catalog && state.catalog.markets.find((market) => bookKey(market) === bookKey(book));
  const activeKeys = () => {
    const exchanges = (state.status && state.status.exchanges) || [];
    if (state.status && state.status.source === "public" && exchanges.some((exchange) => Array.isArray(exchange.active_markets))) {
      return new Set(exchanges.flatMap((exchange) => (exchange.active_markets || []).map((symbol) => `${exchange.exchange}:${symbol}`)));
    }
    return new Set(((state.catalog && state.catalog.selection && state.catalog.selection.active) || []).map(bookKey));
  };
  const activeSelectionKnown = () => Boolean(state.catalog || (state.status && state.status.source === "public" && (state.status.exchanges || []).some((exchange) => Array.isArray(exchange.active_markets))));
  const monitoredBooks = (books) => {
    if (!activeSelectionKnown()) return books;
    const active = activeKeys();
    return books.filter((book) => active.has(bookKey(book)));
  };

  function safeSource(url) {
    if (typeof url !== "string") return null;
    try {
      const parsed = new URL(url);
      if (parsed.protocol !== "https:" || parsed.username || parsed.password) return null;
      const link = element("a", "source-link", "Official public source");
      link.href = parsed.href;
      link.target = "_blank";
      link.rel = "noopener noreferrer";
      return link;
    } catch {
      return null;
    }
  }

  function renderExchanges(exchanges) {
    const cards = exchanges.map((exchange) => {
      const connected = exchange.status === "connected";
      const card = element("article", "exchange-card");
      const heading = element("div", "exchange-card-heading");
      const title = element("div");
      const subscribed = state.catalog ? [...activeKeys()].filter((key) => key.startsWith(`${exchange.exchange}:`)).length : null;
      title.append(element("h3", "exchange-name", exchangeName(exchange.exchange)), element("div", "exchange-card-subtitle", `${number(exchange.markets_count)} discovered · ${number(subscribed)} active`));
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
    const signature = exchanges.map((exchange) => exchange.exchange).join("|");
    if (state.exchangeChoices === signature) return;
    state.exchangeChoices = signature;
    if (state.exchange && !exchanges.some((exchange) => exchange.exchange === state.exchange)) state.exchange = "";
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
    const matching = monitoredBooks(snapshot.books || []).filter((book) => (!state.exchange || book.exchange === state.exchange) && text(book.symbol).toLowerCase().includes(state.search) && (!state.quote || ((marketMetadata(book) || {}).quote || text(book.symbol).split("-").at(-1)) === state.quote));
    const books = matching.slice(0, 100);
    if (!books.some((book) => bookKey(book) === state.selection)) state.selection = books.length ? bookKey(books[0]) : null;
    const rows = books.map((book) => {
      const row = element("tr", bookKey(book) === state.selection ? "selected" : "");
      const instrument = element("td");
      const button = element("button", "market-pair", book.symbol);
      button.type = "button";
      button.setAttribute("aria-label", `View order book for ${text(book.symbol)} on ${exchangeName(book.exchange)}`);
      button.setAttribute("aria-pressed", String(bookKey(book) === state.selection));
      button.setAttribute("data-book-key", bookKey(book));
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
    const focusedKey = document.activeElement && document.activeElement.getAttribute && document.activeElement.getAttribute("data-book-key");
    byId("market-rows").replaceChildren(...rows);
    if (focusedKey) {
      const focused = books.findIndex((book) => bookKey(book) === focusedKey);
      if (focused >= 0) rows[focused].children[0].children[0].focus({ preventScroll: true });
    }
    put("market-count", `${books.length} book${books.length === 1 ? "" : "s"} displayed${matching.length > books.length ? ` of ${matching.length}; refine filters` : ""}`);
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
    const metadata = book ? marketMetadata(book) : null;
    const metrics = book && book.metrics ? { ...book, ...book.metrics } : book || {};
    const quote = metadata ? metadata.quote : book ? text(book.symbol).split("-").at(-1) : "quote";
    const base = metadata ? metadata.base : book ? text(book.symbol).split("-")[0] : "base";
    const values = [[`Spread (${quote})`, decimal(metrics.spread)], ["Spread (basis points)", decimal(metrics.spread_bps)], [`Bid depth (${base})`, decimal(metrics.bid_depth_quantity)], [`Ask depth (${base})`, decimal(metrics.ask_depth_quantity)], [`Bid depth value (${quote})`, decimal(metrics.bid_depth_notional)], [`Ask depth value (${quote})`, decimal(metrics.ask_depth_notional)], [`Minimum quantity (${base})`, decimal(metadata && metadata.min_quantity)], [`Minimum notional (${quote})`, decimal(metadata && metadata.min_notional)]];
    byId("depth-metrics").replaceChildren(...values.map(([label, value]) => {
      const row = element("div");
      let shown = bookValid(book || {}) ? value : "Unavailable";
      if (label === "Spread (basis points)" && /^\d+\.\d{7,}$/.test(shown)) {
        const [whole, fraction] = shown.split(".");
        shown = `${whole}.${fraction.slice(0, 6)}…`;
      }
      const amount = element("dd", "", shown);
      if (shown.endsWith("…")) amount.title = `Exact API value: ${value}`;
      row.append(element("dt", "", label), amount);
      return row;
    }));
    if (book) byId("depth-metrics").append(element("p", "depth-scope", `Published depth: ${finite(metrics.depth_levels) ? metrics.depth_levels : "unspecified"} levels. Bounded visible liquidity; no execution or profitability estimate. An ellipsis marks a truncated ratio display; hover for its full API value.`));
  }

  function renderCatalog() {
    if (!state.catalog) return;
    const catalog = state.catalog;
    const active = activeKeys();
    const books = new Map(((state.status && state.status.books) || []).map((book) => [bookKey(book), book]));
    const overlaps = state.catalogView === "overlaps";
    const matches = overlaps ? catalog.overlaps.filter((pair) => (!state.exchange || pair.exchanges.includes(state.exchange)) && text(pair.symbol).toLowerCase().includes(state.search) && (!state.quote || (pair.quote || text(pair.symbol).split("-").at(-1)) === state.quote)) : catalog.markets.filter((market) => (!state.exchange || market.exchange === state.exchange) && text(market.symbol).toLowerCase().includes(state.search) && (!state.quote || market.quote === state.quote) && (!state.scope || (state.scope === "active" ? active.has(bookKey(market)) : !active.has(bookKey(market)))));
    const pages = Math.max(1, Math.ceil(matches.length / PAGE_SIZE));
    state.catalogPage = Math.min(state.catalogPage, pages - 1);
    const slice = matches.slice(state.catalogPage * PAGE_SIZE, (state.catalogPage + 1) * PAGE_SIZE);
    const headings = overlaps ? ["Normalized pair", "Quote asset", "Public venues", "Venue count", "Identity"] : ["Normalized instrument", "Exchange", "Subscription", "Market rules", "24h reported volume"];
    const header = element("tr");
    for (const label of headings) { const cell = element("th", "", label); cell.scope = "col"; header.append(cell); }
    byId("catalog-head").replaceChildren(header);
    const rows = slice.map((item) => {
      const row = element("tr");
      const instrument = element("td");
      instrument.append(element("strong", "catalog-symbol", item.symbol), element("small", "catalog-subtitle", overlaps ? text(item.base_asset_id, "Identity unavailable") : `${text(item.base)} / ${text(item.quote)}`));
      if (!overlaps && item.asset_identity_verified !== true) instrument.append(element("small", "catalog-restrictions", "Cross-venue asset identity unverified"));
      if (overlaps) {
        row.append(instrument, element("td", "", item.quote || text(item.symbol).split("-").at(-1)), element("td", "", item.exchanges.map(exchangeName).join(" · ")), element("td", "", number(item.count)), element("td", "", "Same canonical base + quote"));
      } else {
        const subscription = element("td");
        if (item.selection_reason) subscription.title = text(item.selection_reason);
        const selected = active.has(bookKey(item));
        const book = books.get(bookKey(item));
        subscription.append(selected ? badge(book ? `ACTIVE · ${bookState(book)[0]}` : "ACTIVE · WAITING", book && bookValid(book) ? "ok" : "warning") : badge("DISCOVERED ONLY", "neutral"));
        subscription.append(element("small", "catalog-subtitle", text(item.native_status || item.status, "Market status unknown")));
        if (Array.isArray(item.trading_restrictions) && item.trading_restrictions.length) subscription.append(element("small", "catalog-restrictions", item.trading_restrictions.join(" · ")));
        const rules = element("td", "catalog-rules");
        rules.append(element("span", "", `Price tick ${decimal(item.price_increment)}`), element("span", "", `Qty step ${decimal(item.quantity_increment)}`), element("span", "", `Min qty ${decimal(item.min_quantity)} · Min notional ${decimal(item.min_notional)}`));
        const volumes = element("td", "catalog-rules");
        volumes.append(element("span", "", `${decimal(item.volume_24h_base)} ${text(item.base)}`), element("span", "", `${decimal(item.volume_24h_quote)} ${text(item.quote)}`));
        row.append(instrument, element("td", "", exchangeName(item.exchange)), subscription, rules, volumes);
      }
      return row;
    });
    if (!rows.length) {
      const row = element("tr");
      const cell = element("td", "table-empty", overlaps ? "No shared pairs match these filters. Quote assets and unverified asset identities are kept separate." : "No discovered markets match these filters.");
      cell.colSpan = 5;
      row.append(cell);
      rows.push(row);
    }
    byId("catalog-rows").replaceChildren(...rows);
    put("catalog-count", `${number(matches.length)} matching ${overlaps ? "shared pairs" : "markets"} · ${slice.length} on this page`);
    put("catalog-page", `Page ${state.catalogPage + 1} of ${pages}`);
    byId("catalog-prev").disabled = state.catalogPage === 0;
    byId("catalog-next").disabled = state.catalogPage >= pages - 1;
    for (const view of ["catalog", "overlaps"]) {
      const button = byId(`view-${view}`);
      button.className = `tab ${state.catalogView === view ? "active" : ""}`;
      button.setAttribute("aria-pressed", String(state.catalogView === view));
    }
    byId("catalog-scope").disabled = overlaps;
  }

  function renderFees(fees) {
    byId("fee-grid").replaceChildren(...(fees.length ? fees.map((fee) => {
      const card = element("article", "fee-card panel");
      card.append(element("h3", "", exchangeName(fee.exchange)), element("p", "fee-assumption", text(fee.assumption, "Public schedule; account-specific rates unavailable.")));
      const rates = element("dl", "fee-rates");
      for (const [label, value] of [["Maker decimal rate", fee.maker_rate], ["Taker decimal rate", fee.taker_rate]]) {
        const row = element("div");
        row.append(element("dt", "", label), element("dd", "", decimal(value)));
        rates.append(row);
      }
      card.append(rates, element("p", "section-note", `Verified ${text(fee.verified_at, "date unavailable")} · ${fee.account_specific === true ? "Account-specific evidence reported" : "Not your account fee tier"}`));
      if (fee.limitations) card.append(element("p", "fee-assumption", fee.limitations));
      const source = safeSource(fee.source_url);
      if (source) card.append(source);
      return card;
    }) : [element("div", "empty-state", "Verified public fee references are unavailable.")]));
  }

  function applyCatalog(catalog) {
    if (!catalog || !Array.isArray(catalog.markets) || !Array.isArray(catalog.overlaps)) throw new Error("Catalog response does not match the market-data contract");
    const validMarkets = catalog.markets.every((market) => market &&
      [market.exchange, market.symbol, market.base, market.quote].every((value) => typeof value === "string"));
    const validOverlaps = catalog.overlaps.every((pair) => pair && typeof pair.symbol === "string" &&
      Array.isArray(pair.exchanges) && pair.exchanges.every((value) => typeof value === "string"));
    if (!validMarkets || !validOverlaps || (catalog.selection && !Array.isArray(catalog.selection.active))) {
      throw new Error("Catalog contains invalid instrument or selection records");
    }
    state.catalog = catalog;
    const counts = catalog.counts || {};
    put("metric-markets", number(counts.discovered));
    put("metric-active", number(counts.active));
    put("metric-overlaps", number(counts.overlapping_pairs));
    const selection = catalog.selection || {};
    put("selection-policy", `Server selection: ${text(selection.criteria, "configured public-market policy")} · Maximum ${text(selection.max_markets_per_exchange, "unspecified")} markets per exchange. Selection is read only in this dashboard.`);
    put("metric-active-note", `Up to ${text(selection.max_markets_per_exchange, "configured")} per public venue`);
    const quotes = [...new Set(catalog.markets.map((market) => market.quote).filter((value) => typeof value === "string"))].sort();
    const quoteSignature = quotes.join("|");
    if (state.quoteChoices !== quoteSignature) {
      state.quoteChoices = quoteSignature;
      if (state.quote && !quotes.includes(state.quote)) state.quote = "";
      const options = [element("option", "", "All quote assets")]; options[0].value = "";
      for (const quote of quotes) { const option = element("option", "", quote); option.value = quote; options.push(option); }
      byId("quote-filter").replaceChildren(...options); byId("quote-filter").value = state.quote;
    }
    byId("catalog-error").hidden = true;
    put("catalog-state", "CATALOG LOADED"); byId("catalog-state").className = "badge neutral";
    renderCatalog(); renderFees(Array.isArray(catalog.fees) ? catalog.fees : []);
    if (state.status) { renderExchanges(state.status.exchanges || []); renderMarkets(); }
  }

  function render(snapshot) {
    // Validate before replacing the last trustworthy observation. A successful
    // HTTP response can still carry a malformed body; recovery must retain the
    // old book long enough for the failure path to mark it stale.
    const validLevel = (level) => Array.isArray(level) && level.length === 2 &&
      level.every((value) => typeof value === "string" && value.length <= 100);
    const validBooks = snapshot && Array.isArray(snapshot.books) && snapshot.books.every((book) =>
      book && typeof book.exchange === "string" && typeof book.symbol === "string" &&
      Array.isArray(book.bids) && book.bids.every(validLevel) &&
      Array.isArray(book.asks) && book.asks.every(validLevel) &&
      typeof book.valid === "boolean" && typeof book.stale === "boolean" && finite(book.received_time_ms));
    const validExchanges = snapshot && Array.isArray(snapshot.exchanges) && snapshot.exchanges.every((exchange) =>
      exchange && typeof exchange.exchange === "string" && typeof exchange.status === "string" &&
      (exchange.active_markets === undefined || (Array.isArray(exchange.active_markets) &&
      exchange.active_markets.every((symbol) => typeof symbol === "string"))));
    if (!snapshot || typeof snapshot !== "object" || !finite(snapshot.now_ms) ||
        !finite(snapshot.started_at_ms) || typeof snapshot.mode !== "string" ||
        typeof snapshot.live_trading_enabled !== "boolean" || typeof snapshot.source !== "string" ||
        !validBooks || !validExchanges || !Array.isArray(snapshot.alerts)) {
      throw new Error("Status response does not match the market-data contract");
    }
    state.status = snapshot;
    state.observedAt = performance.now();
    state.serverNow = snapshot.now_ms;
    const exchanges = Array.isArray(snapshot.exchanges) ? snapshot.exchanges : [];
    const books = monitoredBooks(Array.isArray(snapshot.books) ? snapshot.books : []);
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
    if (activeSelectionKnown()) put("metric-active", number(activeKeys().size));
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
    const persistence = snapshot.persistence || {};
    put("resource-events", number(persistence.persisted_events ?? persistence.events_written));
    put("resource-queue", number(persistence.queue_size ?? persistence.queue_depth));
    const uptime = finite(snapshot.now_ms) && finite(snapshot.started_at_ms) ? Math.max(0, (snapshot.now_ms - snapshot.started_at_ms) / 1000) : null;
    put("resource-uptime", uptime === null ? "—" : uptime < 3600 ? `${number(uptime / 60, 1)} min` : `${number(uptime / 3600, 1)} hr`);
    const alerts = Array.isArray(snapshot.alerts) ? [...snapshot.alerts] : [];
    if (snapshot.mode !== "MARKET_DATA_ONLY" || snapshot.live_trading_enabled !== false) alerts.unshift("SAFETY CONTRACT VIOLATION: the API did not confirm market-data-only mode with live trading disabled. Stop the application and inspect its configuration.");
    byId("alerts-list").replaceChildren(...(alerts.length ? alerts.map((alert) => element("li", "", alert)) : [element("li", "muted", "No operational alerts reported.")]));
    put("alerts-count", `${alerts.length} ACTIVE`);
    byId("alerts-count").className = `badge ${alerts.length ? "warning" : "neutral"}`;
    renderExchanges(exchanges);
    renderMarkets();
    renderCatalog();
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
    const monitored = monitoredBooks(state.status.books);
    const fresh = monitored.filter(bookValid).length;
    if (byId("api-error").hidden) {
      put("metric-fresh", `${fresh} / ${monitored.length}`);
      put("metric-fresh-note", monitored.length ? `${monitored.length - fresh} stale or invalid` : "Waiting for validated snapshots");
    }
    renderMarkets();
    renderCatalog();
  }

  async function pollCatalog() {
    if (state.catalogBusy) return;
    state.catalogBusy = true;
    try {
      const response = await fetch("/api/v1/catalog", { cache: "no-store", signal: AbortSignal.timeout(10000) });
      if (!response.ok) throw new Error(`Catalog API returned HTTP ${response.status}`);
      applyCatalog(await response.json());
    } catch (error) {
      byId("catalog-error").hidden = false;
      put("catalog-error", `${state.catalog ? "Showing cached catalog metadata. " : "Catalog unavailable. "}${text(error.message, "Connection failed")}`);
      put("catalog-state", state.catalog ? "CACHED CATALOG" : "CATALOG UNAVAILABLE");
      byId("catalog-state").className = "badge warning";
    } finally {
      state.catalogBusy = false;
      setTimeout(pollCatalog, 15000);
    }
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
        renderCatalog();
      }
    } finally {
      state.busy = false;
      setTimeout(poll, 2000);
    }
  }

  const filterChanged = () => { state.catalogPage = 0; renderMarkets(); renderCatalog(); };
  byId("exchange-filter").addEventListener("change", (event) => { state.exchange = event.target.value; filterChanged(); });
  byId("market-search").addEventListener("input", (event) => { state.search = event.target.value.trim().toLowerCase(); filterChanged(); });
  byId("quote-filter").addEventListener("change", (event) => { state.quote = event.target.value; filterChanged(); });
  byId("catalog-scope").addEventListener("change", (event) => { state.scope = event.target.value; filterChanged(); });
  byId("view-catalog").addEventListener("click", () => { state.catalogView = "catalog"; state.catalogPage = 0; renderCatalog(); });
  byId("view-overlaps").addEventListener("click", () => { state.catalogView = "overlaps"; state.catalogPage = 0; renderCatalog(); });
  byId("catalog-prev").addEventListener("click", () => { state.catalogPage = Math.max(0, state.catalogPage - 1); renderCatalog(); });
  byId("catalog-next").addEventListener("click", () => { state.catalogPage += 1; renderCatalog(); });
  const clock = () => { put("local-clock", new Date().toLocaleTimeString()); freshnessTick(); };
  clock();
  setInterval(clock, 1000);
  poll();
  pollCatalog();
})();
