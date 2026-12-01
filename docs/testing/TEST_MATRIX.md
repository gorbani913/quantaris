# Test matrix

Test names below are observed source locations, not claims of execution. Verification role records revision and results.

| Requirement | Existing test/source anchor | Failure classes |
| --- | --- | --- |
| P1-SAFE | tests/test_runtime.py: test_config_fail_closed, test_environment_mode_cannot_enable_orders | Unsafe mode/config, environment bypass |
| P1-BOOK | tests/test_domain.py: test_invalid_numeric_input, test_precision_property | Nonfinite/float/negative values, exact decimal property |
| P1-BOOK | test_snapshot_delta_duplicate_and_delete, test_invalid_snapshot_fails_closed | Batch application, deletion, duplicates, invalid books |
| P1-BOOK | test_sequence_gap_invalidates_and_snapshot_recovers, test_out_of_order_and_limits | Gap/out-of-order/bounds and recovery |
| P1-ADAPTER/EXCHANGE | tests/test_adapters.py: Coinbase/Binance fixture and mock stream tests | Metadata precision, sequence bridge, malformed events |
| P1-SAFE/EXCHANGE | test_bitrue_restriction_is_enforced_without_any_network | Geographic restriction fail-closed |
| P1-DATA | test_persistence_restart_retention_and_bounds | Reopen durability, cutoff, replay bound |
| P1-OBS/BOOK | test_stale_book_and_duplicate_does_not_refresh | Freshness after duplicates |
| P1-OBS | test_engine_disconnect_reconnect_and_cancel | Recovery/cancellation |
| P1-UI/SAFE | test_read_only_api_contract_and_dashboard | Schema, assets, financial route absence |
| P1-OBS | scripts/benchmark.py and scripts/probe_exchanges.py | Processing vs network measurement |
| P1-ORG/GOV | scripts/validate_docs.py plus actual GitHub checks | Context links, action pins and remote gate evidence |

Browser E2E, uncovered boundaries and scanner scope must be assessed independently; table membership alone does not prove complete coverage.
