# Fee model

Status: future design. Phase 1 may describe publicly documented fee capabilities but must not assume a private account tier.

Represent each fee with rate or fixed amount, currency, maker/taker condition, effective date, source and applicability. Apply fees on every executed leg. Discounts requiring token inventory or account eligibility are unknown until verified. Withdrawal/transfer/network fees differ from trading fees.

A fee charged in base affects deliverable quantity; a quote fee affects cost/proceeds; a third-asset fee requires explicit valuation and inventory. Use exact arithmetic and conservative rounding. Missing tier/currency rules cannot be silently treated as zero.

Future tests must cover minimum fees, rebates, tier transitions, precision, third-asset depletion and date/version changes. Implementing profitability calculations belongs to separately authorized Phase 2.
