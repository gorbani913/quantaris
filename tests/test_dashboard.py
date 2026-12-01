"""Exercise the shipped dashboard against status responses in a minimal DOM.

These deterministic UI behavior checks do not substitute for browser layout QA.
Node is used without a frontend dependency installation.
"""

import json
from pathlib import Path
import re
import shutil
import subprocess
import unittest


STATIC = Path(__file__).resolve().parents[1] / "src" / "quantaris" / "static"


@unittest.skipUnless(shutil.which("node"), "Node is required for dashboard DOM behavior checks")
class DashboardTests(unittest.TestCase):
    def test_status_rendering_failure_recovery_precision_and_untrusted_text(self):
        ids = re.findall(r'id="([^"]+)"', (STATIC / "index.html").read_text(encoding="utf-8"))
        harness = r"""
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
class Node {
  constructor(tag) { this.tagName = tag; this.children = []; this.listeners = {}; this.hidden = false; this._text = ''; }
  set textContent(value) { this._text = String(value); this.children = []; }
  get textContent() { return this._text + this.children.map(child => child.textContent).join(''); }
  set innerHTML(value) { throw new Error('Untrusted HTML insertion is forbidden'); }
  append(...children) { this.children.push(...children); }
  replaceChildren(...children) { this._text = ''; this.children = children; }
  setAttribute(key, value) { this[key] = value; }
  addEventListener(event, handler) { this.listeners[event] = handler; }
}
const ids = IDS;
const nodes = Object.fromEntries(ids.map(id => [id, new Node('div')]));
global.document = { getElementById: id => { assert.ok(nodes[id], `Unknown DOM target ${id}`); return nodes[id]; }, createElement: tag => new Node(tag) };
const scheduled = [];
const intervals = [];
let monotonic = 0;
Object.defineProperty(global, 'performance', {value: {now: () => monotonic}, configurable: true});
global.setTimeout = fn => { scheduled.push(fn); return scheduled.length; };
global.setInterval = fn => { intervals.push(fn); return intervals.length; };
const price = '9007199254740993.000000000000000001';
const hostile = '<img src=x onerror=alert(1)>';
const fixture = {mode:'MARKET_DATA_ONLY',live_trading_enabled:false,source:'fixture',started_at_ms:1000,now_ms:3000,
 exchanges:[{exchange:'coinbase',status:'connected',markets_count:12,messages:10,errors:0,reconnects:0,rest_latency_ms:10.5,ws_connect_latency_ms:20,latency:{p95_ms:0.1}}],
 books:[{exchange:'coinbase',symbol:hostile,bids:[[price,'0.000000000000000003']],asks:[['9007199254740994.00','1']],valid:true,stale:false,received_time_ms:2900,sequence:4}],
 resources:{cpu_percent:2,memory_bytes:1048576,storage_bytes:4096},alerts:[hostile]};
let response = fixture;
let failure = false;
let hold = false;
let release = null;
const requests = [];
global.fetch = async (url, options) => { requests.push({url,options}); if(failure) throw new Error('Network offline'); if(hold) await new Promise(resolve=>{release=resolve;}); return {ok:true,json:async()=>JSON.parse(JSON.stringify(response))}; };
const settle = async () => { for(let i=0;i<10;i++) await Promise.resolve(); };
vm.runInThisContext(fs.readFileSync(JS_PATH, 'utf8'));
(async () => {
 await settle();
 assert.equal(requests[0].url, '/api/v1/status');
 assert.equal(requests[0].options.cache, 'no-store');
 assert.equal(nodes['fixture-warning'].hidden, false);
 assert.equal(nodes['source-badge'].textContent, 'SYNTHETIC FIXTURE DATA');
 assert.equal(nodes['metric-connected'].textContent, '1 / 1');
 assert.equal(nodes['metric-fresh'].textContent, '1 / 1');
 assert.ok(nodes['metric-connections-note'].textContent.includes('Synthetic local fixture'));
 assert.equal(nodes['metric-throughput'].textContent, '—');
 assert.ok(nodes['market-rows'].textContent.includes(price), 'exact decimal string must survive rendering');
 assert.ok(nodes['market-rows'].textContent.includes(hostile), 'hostile symbol must remain literal text');
 assert.equal(nodes['alerts-list'].children[0].textContent, hostile);
 assert.equal(nodes['depth-bids'].children[0].children[1].textContent, '0.000000000000000003');
 hold=true; scheduled.shift()(); await settle();
 monotonic=6000; intervals[0]();
 assert.equal(nodes['depth-status'].textContent, 'STALE', 'a hung poll must not retain fresh status');
 assert.equal(nodes['metric-fresh'].textContent, '0 / 1');
 hold=false; release(); await settle();
 assert.equal(nodes['depth-status'].textContent, 'FRESH', 'new server observation restores freshness');
 nodes['market-search'].listeners.input({target:{value:'UNMATCHED'}});
 assert.ok(nodes['market-rows'].textContent.includes('No order books match'));
 assert.equal(nodes['depth-status'].textContent,'NO SELECTION');
 nodes['market-search'].listeners.input({target:{value:''}});
 assert.equal(nodes['depth-status'].textContent, 'FRESH');
 response = {...fixture, source:'public', now_ms:5000, exchanges:[{...fixture.exchanges[0],messages:20}]};
 scheduled.shift()(); await settle();
 assert.equal(nodes['fixture-warning'].hidden, true);
 assert.equal(nodes['source-badge'].textContent, 'PUBLIC MARKET DATA');
 assert.equal(nodes['metric-throughput'].textContent, '5');
 failure=true;
 scheduled.shift()(); await settle();
 assert.equal(nodes['api-error'].hidden, false);
 assert.equal(nodes['api-indicator'].className, 'indicator error');
 assert.equal(nodes['metric-throughput'].textContent, '—');
 assert.equal(nodes['metric-connected'].textContent, '—');
 assert.equal(nodes['metric-fresh'].textContent, '0 verified');
 assert.equal(nodes['depth-status'].textContent, 'STALE');
 assert.ok(nodes['exchange-grid'].textContent.includes('UNKNOWN'));
 failure=false;
 response={...fixture,mode:'LIVE_TRADING',live_trading_enabled:true};
 scheduled.shift()(); await settle();
 assert.ok(nodes['alerts-list'].textContent.includes('SAFETY CONTRACT VIOLATION'));
 assert.equal(nodes['api-error'].hidden,true);
 assert.equal(nodes['depth-status'].textContent,'FRESH');
 console.log('Dashboard status, filtering, precision, text safety, disconnect and recovery checks passed');
})().catch(error => { console.error(error); process.exitCode=1; });
"""
        harness = harness.replace("IDS", json.dumps(ids)).replace("JS_PATH", json.dumps(str(STATIC / "app.js")))
        result = subprocess.run(
            [shutil.which("node"), "-e", harness],
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=20,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
