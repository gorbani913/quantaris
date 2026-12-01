# Coding standards

Use typed Python interfaces and small cohesive modules. Domain code has no network/storage side effects. Validate external input at the adapter boundary and again where domain invariants matter. Avoid broad exception swallowing; classify retryable, malformed, restricted and fatal errors without exposing raw sensitive payloads.

Parse financial strings to finite Decimal; reject float inputs, nonfinite values and invalid signs. Serialize exact strings. Apply book batches atomically; state must remain invalid after a continuity failure until valid recovery. Never infer a universal sequence protocol.

Use monotonic time for durations, UTC for provenance and bounded collections for samples/history. Cancel collectors and close sockets/database on shutdown. Do not mutate shared state across await boundaries without a coherent ownership model.

Run ruff, behavioral tests and security checks. Comments explain protocol rationale and invariants; do not add tests that merely mirror implementation. Use clear names, documented units and explicit optional metadata.
