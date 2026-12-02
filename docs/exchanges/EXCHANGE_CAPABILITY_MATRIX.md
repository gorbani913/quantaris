# Exchange capability and eligibility matrix

Reviewed 2026-12-01. Classification is for this California/US private personal public-data deployment. Public endpoint operation, account availability, California regulatory status, API permission and commercial redistribution are separate facts. No account/private trading is authorized.

| Venue/entity | US / California assessment | Public implementation and observed spot catalog | Current classification |
| --- | --- | --- | --- |
| Coinbase Advanced | US/CA disclosures; account/asset scope unverified |903 discovered, 897 online; 2 markets depth/ticker/trades verified | Implemented and verified public data only |
| Binance.US | Official supported-states page includes CA; distinct from international Binance |629 discovered, 265 online; 2 markets depth/ticker/trades verified | Implemented and verified public data only |
| Kraken | Official US guide excludes NY/ME; CA not excluded; commercial data permission separate |1437 discovered, 1355 online; 2 markets CRC-validated depth/ticker/trades | Implemented and verified public data only |
| Gemini | Official California availability explicit |349 symbols ->336 spot, 333 online; 2 books/tickers; BTC trade observed, one ETH trade window idle | Implemented and verified public data only; idle sample explicit |
| Bitstamp US_INC | Official US entity catalog and DFPI application-under-review listing; not issued-license/legal/account approval |252 spot, 251 online; 2 markets snapshots/deltas/ticker/trades | Implemented and verified public data only; private terms pending |
| Bitrue | Official Terms section6 excludes US | Offline parser; zero network | Restricted, disabled |
| Crypto.com Exchange | Official US launch and later US retail Exchange notice; current spot restrictions omitUS; CA entity/API terms unresolved | Public schema researched, no adapter/network | Pending eligibility verification/implementation, disabled |
| OKX US | Official OKX INC. US service; CA support notice; regional API hostrequired | US API agreement/docs researched, no adapter | Pending implementation and precise CA public/API terms, disabled |
| OKX global | Official disclosures prohibit US access to foreign affiliate services | No adapter/network | Restricted, disabled; notUSfallback |
| Gate US | Official US terms/licenses list state exclusions withoutCA; API entity details pending | No adapter/network | Pending implementation/public-use terms, disabled |
| Gate global | Official global terms excludeUS | No adapter/network | Restricted, disabled; notUSfallback |
| Bybit | Official service-restricted countries includesUS | No adapter/network | Restricted, disabled |
| KuCoin | Official terms includeUS; US closure/IP restriction notice | No adapter/network | Restricted, disabled |
| MEXC | Official prohibited jurisdiction guidance includesUS | No adapter/network | Restricted, disabled |
| Bitfinex | Official US-person FAQ prohibitsservices/siteuse | No adapter/network | Restricted, disabled |

| Implemented venue | Discovery/REST | Book protocol / recovery | Precision/minimums/volume | Public extra capabilities / fees |
| --- | --- | --- | --- | --- |
| Coinbase | Public products/offset pages | level2 full snapshot+deltas; shared envelope continuity including controls; reconnectsnapshot | Exact tick/lot/minbase/quote volume fields | REST ticker, market_trades; fees unknown |
| Binance.US | exchangeInfo; public RESTdepth | Buffer WS before snapshot, U/u overlapping bridge, duplicate discard, gap rebuild | PRICE_FILTER/LOT_SIZE/MIN_NOTIONAL/NOTIONAL; selected ticker base/quote volumes |24hr ticker, trade WS; public standard 0/0.0002 |
| Kraken | AssetPairs plus aggregate Ticker | v2 depth 100, each-messageCRC32, truncation, replay/source-order safeguards | Metadata aliases+raw asset IDs, exact increments/minimums/basevolume | Ticker, tradeWS; public tier 0.004/0.008 |
| Gemini | Symbols +paced authoritative details, 5mincache | Current core snapshot=-1, 100msinclusiveU/u, nanosecondclock, reconnectsnapshot | Exactincrements/minimumquantity, nativeorder restrictions; selected ticker volumes | Ticker, tradeWS; public tier 0.006/0.012 |
| Bitstamp | Current markets entityUS_INC plusaggregateticker | Periodic authoritative WSsnapshots+diffs; microtimestampordering, no provablecontiguousgaps | ExactUSspotmetadata/minimums/native matching/basevolume | Ticker, live_trades; fees unknown |

All five use unauthenticated public endpoints only. Rate-limit responses preserve cooldown; timeouts/message/body/queuebounds apply; no raw untrusted response bodies are logged. Reconnection is collector-owned; venue-specific validation raisescontrolled failures. No account balances, orders, cancellations, transfers orwithdrawals are implemented.

Actual dated EXPANSION_CONNECTIVITY_RESULTS.json records2 monitoredmarkets/venue, rawcatalogsymbols, syntactic overlapcounts and per-capability outcomes. Overlap counts(440 Coinbase, 89 Binance.US, 510 Kraken, 156 Gemini, 239 Bitstamp) mean same displayed pair on anothercatalog before independent assetidentity verification; they are not economic equivalence or profitable opportunities. Root catalog additionally performs explicit identity checks and resource-limited subscription selection.

Primary sources:
- [Coinbase disclosures](https://www.coinbase.com/legal/licenses?locale=en),[Binance.US states](https://support.binance.us/en/articles/9842798-list-of-supported-and-unsupported-states-and-regions).
- [Kraken US guide](https://support.kraken.com/in/articles/quick-start-for-clients-in-the-united-states),[Kraken API terms notice](https://docs-legacy.kraken.com/api/docs/guides/global-intro/),[Gemini California](https://www.gemini.com/areas-of-availability/california-us).
- [Bitstamp API](https://www.bitstamp.net/api/),[Robinhood US operations](https://robinhood.com/newsroom/robinhood-completes-acquisition-of-bitstamp/),[DFPI applicant list](https://dfpi.ca.gov/regulated-industries/digital-financial-assets/digital-financial-assets-law-licensee-applications).
- [Bitrue terms](https://support.bitrue.com/hc/en-001/articles/4405473110681-Bitrue-Terms-of-Use).
- [Crypto.com US Exchange launch](https://crypto.com/us/company-news/crypto-com-exchange-set-for-u-s-launch),[US retail notice](https://crypto.com/us/product-news/exchange-instant-usd-deposit-ach-live),[spot restrictions](https://help.crypto.com/en/articles/6320975-spot-trading-geo-restrictions).
- [OKX US disclosures](https://app.okx.com/en-us/help/us-risk-and-compliance-disclosures),[US API agreement](https://www.okx.com/en-us/help/okx-api-agreement),[regional API requirement](https://www.okx.com/docs-v5),[California support](https://www.okx.com/en-us/help).
- [Gate US licenses](https://us.gate.com/en-us/legal/licenses),[US agreement](https://us.gate.com/legal/user-agreement),[global agreement](https://www.gate.com/docs/agreement.pdf).
- [Bybit restriction](https://www.bybit.com/en/help-center/article/Service-Restricted-Countries/trade/spot),[KuCoin terms](https://www.kucoin.com/legal/terms-of-use),[US restrictionnotice](https://www.kucoin.com/announcement/us-ip-access-restrictions-and-guidance-on-asset-withdrawals-for-users-in-the-united-states).
- [MEXC prohibited jurisdictions](https://www.mexc.com/learn/article/mexc-restricted-countries-complete-list-of-prohibited-limited-regions/1?handleDefaultLocale=keep),[Bitfinex US FAQ](https://support.bitfinex.com/hc/en-us/articles/115003461254-U-S-Person-Frequently-Asked-Questions-FAQ).

Individual venue files contain technical source URLs, fee/recovery limits and verification distinctions. Public fees are summarized in PUBLIC_FEE_RESEARCH.md. Current source metadata is not assurance of future legal eligibility; recheck before private/trading/commercial functionality.
