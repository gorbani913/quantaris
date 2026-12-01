# Backtesting methodology

Status: future research design; Phase 1 event persistence/replay is not a validated strategy backtester.

Retain source/receive time, valid snapshot/delta lineage, fee/filter versions and missing-data flags. Reconstruct only synchronized books. Avoid look-ahead by exposing only information available at simulated decision time, including network/processing delay. Do not infer fills from top-of-book touch alone.

Model depth, queue/partial fills where relevant, rate limits, cancellations, failures, inventory and unmatched exposure. Include fees/rebalancing and distinguish survivorship, selection, parameter-search and timestamp bias.

Use chronological train/validation/out-of-sample periods, fixed reproducible datasets, baselines, sensitivity analysis and capacity limits. Report uncertainty and failed periods. No profitability claim is acceptable without independent methodology and evidence review.
