# ADR: Gate 5 Observability Telemetry Distinction (Semantic vs Structural vs Guard)

- **Status:** Accepted
- **Date:** 2026-05-21
- **Applies to:** Gate 5 (BIOK) — operational observability around replay/guard/admissibility

## Context

Gate 5 makes semantic truth depend on **π_O / ≡_O**, not on structural artifact equality.

Therefore, operational telemetry must distinguish between:

1. **Semantic replay failures**: π_O / ≡_O equivalence fails (correctness failure; fail-closed).
2. **Structural drift warnings**: representational differences in persisted snapshots (diagnostic; not semantic truth).
3. **Guard rejection events**: input fails canonical representability or admissibility constraints (fail-closed at the boundary).

Without category separation, operators will misclassify benign representational drift as semantic correctness failure, and vice versa.

## Decision

All observability/telemetry emitted by BIOK-related components MUST use explicit categories:

- **`semantic_replay_failure`**  
  Emitted only when `EQUIV_O.equivalent(...)` is false.
- **`structural_drift_warning`**  
  Emitted when representational differences are detected but π_O equivalence would still hold (diagnostic only).
- **`guard_rejection`**  
  Emitted when canonical IR deserialization rejects forbidden states/fields or when L1 guard rejects forbidden evidence→conclusion language.

## Enforcement guidance (code-alignment)

- **Replay components** MUST treat structural comparisons as non-authoritative:
  - structural drift MUST NOT populate the “semantic_replay_failure” category.
- **Guard components** MUST be fail-closed and populate “guard_rejection”.
- Any logging/metrics added later MUST preserve these category meanings.

## Consequences

- Reduces operator confusion.
- Prevents semantic/structural category drift in dashboards and alerting.
- Maintains Gate 5 separation of concerns operationally (not just conceptually).
