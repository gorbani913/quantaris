# Slippage model

Status: deferred quantitative design.

Depth impact is calculated by walking executable bid/ask levels for a proposed size, not multiplying size by last trade or best quote. Fees and venue rounding remain separate. Unavailable depth means infeasible size rather than a filled order at the final observed level.

Latency uncertainty and adverse selection require empirically calibrated reserves from time-aligned datasets. Public-data arrival timing does not measure order execution latency. Estimates must show sample/window and cannot be represented as guaranteed fills.

Later validation compares simulated outcomes with out-of-sample observations, varying liquidity, delays and partial execution. Phase 1 records exact books/times but does not implement this model.
