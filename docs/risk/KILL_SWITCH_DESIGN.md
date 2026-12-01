# Kill-switch design

Status: future execution design. Phase 1 cannot place orders; normal shutdown stops public collectors and closes persistence.

Before live execution, design a latched fail-closed halt with clear authority, observable reason/time, persisted state and explicit authorized reset. Triggers include operator request, limit breach, stale/disconnected data, unknown order state, reconciliation mismatch and unmatched exposure.

Halting submission and cancelling existing orders are distinct operations; cancellation can fail or leave unknown status and requires reconciliation. Do not promise liquidation or guaranteed cancellation. Startup must read the halt and reconcile before permitting actions.

Test concurrent submission races, repeated activation, cancellation failure, restart persistence and reset authorization. This design does not authorize implementation of financial actions.
