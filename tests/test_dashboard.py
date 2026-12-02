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
global.setTimeout = (fn, ms) => { scheduled.push({fn,ms}); return scheduled.length; };
global.setInterval = fn => { intervals.push(fn); return intervals.length; };
const price = '9007199254740993.000000000000000001';
const hostile = '<img src=x onerror=alert(1)>';
const fixture = {mode:'MARKET_DATA_ONLY',live_trading_enabled:false,source:'fixture',started_at_ms:1000,now_ms:3000,
 exchanges:[{exchange:'coinbase',status:'connected',markets_count:12,messages:10,errors:0,reconnects:0,rest_latency_ms:10.5,ws_connect_latency_ms:20,latency:{p95_ms:0.1}}],
 books:[{exchange:'coinbase',symbol:hostile,bids:[[price,'0.000000000000000003']],asks:[['9007199254740994.00','1']],valid:true,stale:false,received_time_ms:2900,sequence:4,spread_bps:'0.123456789012345678901234567890'}],
 resources:{cpu_percent:2,memory_bytes:1048576,storage_bytes:4096},alerts:[hostile]};
const catalog = {markets:[{exchange:'coinbase',symbol:hostile,base:'BTC',quote:'USD',status:'online',price_increment:'0.01',quantity_increment:'0.00000001',min_quantity:'0.00001',min_notional:'1',volume_24h_base:price,volume_24h_quote:price}, ...Array.from({length:123},(_,i)=>({exchange:'coinbase',symbol:`TOKEN${i}-${i%2?'USD':'USDT'}`,base:`TOKEN${i}`,quote:i%2?'USD':'USDT',status:'online'}))],
 overlaps:[{base_asset_id:'BTC',quote_asset_id:'USD',symbol:'BTC-USD',exchanges:['coinbase','kraken'],count:2},{base_asset_id:'BTC',quote_asset_id:'USDT',symbol:'BTC-USDT',exchanges:['coinbase','kraken'],count:2}],
 selection:{max_markets_per_exchange:4,criteria:'canonical quote-separated public markets',active:[{exchange:'coinbase',symbol:hostile}]},counts:{discovered:124,active:1,overlapping_pairs:2},
 fees:[{exchange:'coinbase',maker_rate:'0.004',taker_rate:'0.006',source_url:'https://www.coinbase.com/fees',verified_at:'2026-12-01',assumption:'Public conservative schedule',account_specific:false},{exchange:hostile,maker_rate:null,taker_rate:null,source_url:'javascript:alert(1)',assumption:hostile,account_specific:false}]};
let response = fixture;
let catalogResponse = catalog;
let catalogFailure = false;
let failure = false;
let hold = false;
let release = null;
const requests = [];
global.fetch = async (url, options) => { requests.push({url,options}); if(url==='/api/v1/catalog') { if(catalogFailure) throw new Error('Catalog offline'); return {ok:true,json:async()=>JSON.parse(JSON.stringify(catalogResponse))}; } if(failure) throw new Error('Network offline'); if(hold) await new Promise(resolve=>{release=resolve;}); return {ok:true,json:async()=>JSON.parse(JSON.stringify(response))}; };
const nextStatus = () => { const index=scheduled.findIndex(item=>item.ms===2000); assert.ok(index>=0); scheduled.splice(index,1)[0].fn(); };
const nextCatalog = () => { const index=scheduled.findIndex(item=>item.ms===15000); assert.ok(index>=0); scheduled.splice(index,1)[0].fn(); };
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
 assert.equal(nodes['metric-active'].textContent, '1');
 assert.equal(nodes['metric-overlaps'].textContent, '2');
 assert.equal(nodes['catalog-rows'].children.length, 50, 'catalog DOM must be page bounded');
 assert.ok(nodes['catalog-count'].textContent.includes('124 matching markets'));
 assert.ok(nodes['catalog-rows'].textContent.includes('DISCOVERED ONLY'));
 assert.ok(nodes['catalog-rows'].textContent.includes('ACTIVE'));
 assert.ok(nodes['catalog-rows'].textContent.includes(price), 'metadata decimal strings must retain precision');
 nodes['catalog-next'].listeners.click(); assert.equal(nodes['catalog-page'].textContent,'Page 2 of 3');
 nodes['catalog-next'].listeners.click(); assert.equal(nodes['catalog-rows'].children.length,24);
 nodes['view-overlaps'].listeners.click(); assert.equal(nodes['catalog-rows'].children.length,2);
 nodes['quote-filter'].listeners.change({target:{value:'USDT'}});
 assert.equal(nodes['catalog-rows'].children.length,1); assert.ok(nodes['catalog-rows'].textContent.includes('BTC-USDT'));
 assert.ok(!nodes['catalog-rows'].textContent.includes('BTC-USD\n'));
 nodes['quote-filter'].listeners.change({target:{value:''}});
 nodes['view-catalog'].listeners.click();
 const links = node => (node.tagName==='a'?[node]:[]).concat(node.children.flatMap(links));
 assert.equal(links(nodes['fee-grid']).length,1,'unsafe fee source schemes must never become links');
 assert.equal(links(nodes['fee-grid'])[0].href,'https://www.coinbase.com/fees');
 assert.ok(nodes['fee-grid'].textContent.includes(hostile),'fee assumptions must remain literal text');
 catalogFailure=true; nextCatalog(); await settle();
 assert.equal(nodes['catalog-error'].hidden,false); assert.equal(nodes['catalog-state'].textContent,'CACHED CATALOG');
 assert.equal(nodes['catalog-rows'].children.length,50,'metadata outage must retain explicitly cached catalog');
 catalogFailure=false; catalogResponse={markets:[{exchange:3}],overlaps:[]}; nextCatalog(); await settle();
 assert.equal(nodes['catalog-state'].textContent,'CACHED CATALOG','malformed catalog must not corrupt last valid records');
 catalogResponse=catalog; nextCatalog(); await settle();
 assert.equal(nodes['catalog-error'].hidden,true); assert.equal(nodes['catalog-state'].textContent,'CATALOG LOADED');
 for (const malformed of [null,{...fixture,books:[null]},{...fixture,exchanges:[null]},{...fixture,now_ms:null},{...fixture,books:'invalid'}]) {
   response=malformed; nextStatus(); await settle();
   assert.equal(nodes['api-error'].hidden,false,'malformed HTTP200 status must be a connection/contract failure');
   assert.equal(nodes['depth-status'].textContent,'STALE','malformed status must never retain a FRESH historical book');
   assert.equal(nodes['metric-fresh'].textContent,'0 verified');
   intervals[0](); assert.equal(nodes['depth-status'].textContent,'STALE','timer must not resurrect a failed observation');
   response=fixture; nextStatus(); await settle();
   assert.equal(nodes['depth-status'].textContent,'FRESH','valid status must recover after malformed data');
 }
 assert.ok(nodes['market-rows'].textContent.includes(price), 'exact decimal string must survive rendering');
 assert.ok(nodes['market-rows'].textContent.includes(hostile), 'hostile symbol must remain literal text');
 assert.equal(nodes['alerts-list'].children[0].textContent, hostile);
 assert.equal(nodes['depth-bids'].children[0].children[1].textContent, '0.000000000000000003');
 assert.ok(nodes['depth-metrics'].textContent.includes('0.123456…'));
 assert.equal(nodes['depth-metrics'].children[1].children[1].title, 'Exact API value: 0.123456789012345678901234567890');
 hold=true; nextStatus(); await settle();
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
 nextStatus(); await settle();
 assert.equal(nodes['fixture-warning'].hidden, true);
 assert.equal(nodes['source-badge'].textContent, 'PUBLIC MARKET DATA');
 assert.equal(nodes['metric-throughput'].textContent, '5');
 failure=true;
 nextStatus(); await settle();
 assert.equal(nodes['api-error'].hidden, false);
 assert.equal(nodes['api-indicator'].className, 'indicator error');
 assert.equal(nodes['metric-throughput'].textContent, '—');
 assert.equal(nodes['metric-connected'].textContent, '—');
 assert.equal(nodes['metric-fresh'].textContent, '0 verified');
 assert.equal(nodes['depth-status'].textContent, 'STALE');
 assert.ok(nodes['exchange-grid'].textContent.includes('UNKNOWN'));
 failure=false;
 response={...fixture,mode:'LIVE_TRADING',live_trading_enabled:true};
 nextStatus(); await settle();
 assert.ok(nodes['alerts-list'].textContent.includes('SAFETY CONTRACT VIOLATION'));
 assert.equal(nodes['api-error'].hidden,true);
 assert.equal(nodes['depth-status'].textContent,'FRESH');
 response={...fixture,source:'public',exchanges:[{...fixture.exchanges[0],active_markets:[hostile]}],books:[...fixture.books,{...fixture.books[0],symbol:'RETIRED-USD',valid:false,stale:true,reason:'subscription retired'}]};
 nextStatus(); await settle();
 assert.ok(!nodes['market-rows'].textContent.includes('RETIRED-USD'),'retired history must not be presented as an active subscription');
 assert.equal(nodes['metric-fresh'].textContent,'1 / 1');
 response={...response,exchanges:[{...response.exchanges[0],active_markets:['TOKEN0-USDT']}]};
 nextStatus(); await settle();
 assert.ok(nodes['market-rows'].textContent.includes('No market snapshots received'),'current status subscription selection takes precedence over cached catalog selection');
 assert.equal(nodes['metric-fresh'].textContent,'0 / 0');
 console.log('Dashboard status, filtering, precision, text safety, disconnect and recovery checks passed');
})().catch(error => { console.error(error); process.exitCode=1; });
"""
        harness = harness.replace("IDS", json.dumps(ids)).replace(
            "JS_PATH", json.dumps(str(STATIC / "app.js"))
        )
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
