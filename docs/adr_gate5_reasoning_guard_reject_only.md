# ADR: Gate 5 L1 Reasoning Guard is Reject-Only (No Transformation)

- **Status:** Accepted
- **Date:** 2026-05-21
- **Applies to:** Gate 5 (BIOK) — Executor formation layer L1

## Context

Gate 5 defines a **layered defense** where the reasoning guard must enforce admissibility/constraint boundaries **without performing semantic transformations**.

The system’s primary threat model includes:

- **Representation bypass / paraphrastic leakage**: transformation-based “downgrades” can re-encode prohibited meaning as seemingly admissible language.
- **Hidden semantic mutation risk**: any rewrite inside the guard creates an implicit semantic correction path that undermines auditability.

## Decision

**The Gate 5 L1 “Reasoning Guard” is reject-only.**

Concretely:

- The guard **must fail-closed** (`ValueError`) when forbidden evidence→conclusion phrasing is detected.
- The guard **must not rewrite or downgrade** interpretation content.
- The guard **must return the input payload unchanged** after validation passes (defensive copy only).

## What changed (implementation)

- Updated `src/blackstar/domain/semantics/reasoning_guard.py`:
  - Removed the downgrade/rewriting transformation logic.
  - Guard now performs validation and raises on forbidden evidence-to-conclusion language.

## Enforcement (regression / CI)

- Updated existing unit test behavior in `tests/test_reasoning_guard.py`.
- Added Gate 5 invariants test coverage in `tests/test_gate5_invariants.py` for related boundary expectations.
- Verified with:
  - `pytest -q` (green)
  - `pytest -q tests/test_arch_enforcement.py tests/test_execution_contract_enforcement.py tests/test_semantics_boundary_enforcement.py`

## Consequences

Positive:

- Eliminates an implicit mutation/correction channel inside the guard.
- Preserves auditability: prohibited meaning is never “re-encoded” into admissible wording.
- Aligns with Gate 5’s “representation bypass elimination” objective.

Negative / Operational:

- Inputs that previously relied on downgrade behavior are now rejected (fail-closed), so upstream producers must emit already-bounded interpretation language.

## Non-goals

- The guard is not responsible for semantic reasoning.
- It is not responsible for normalization pipelines, canonicalization, or replay equivalence—those belong to the Canonical IR boundary and observability kernel.
