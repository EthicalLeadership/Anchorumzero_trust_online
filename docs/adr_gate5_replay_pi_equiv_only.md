# ADR: Gate 5 L3 Replay Uses Only π_O / ≡_O (No Structural Snapshot Truth)

- **Status:** Accepted
- **Date:** 2026-05-21
- **Applies to:** Gate 5 (BIOK) — Executor identity layer (L3 replay)

## Context

Gate 5 defines a **bounded invariance** model:

- Semantic meaning is defined over a **projection operator**: **π_O**  
- Semantic identity during replay is defined by an **equivalence relation** over projections: **≡_O**
- The goal is invariance under **bounded representational variation**, not structural byte-for-byte equality

A structural (“raw”) comparison of persisted artifacts (e.g., snapshot dictionary structural equality) is *not* the semantic truth system and is explicitly category-invalid under bounded invariance.

## Decision

**Replay semantic truth MUST be determined only by π_O / ≡_O.**

Concretely:

- Replay MUST not treat representational drift (e.g., list vs tuple serialization, stable JSON reshaping, ordering normalization) as a replay correctness failure *if π_O is preserved*.
- Replay may still validate **operational integrity** (event ids, ordering, outbox identity) but MUST not use structural snapshot equality as a semantic verdict.
- If π_O equivalence fails, replay MUST fail (semantic divergence).

## What changed (implementation)

- Updated `src/blackstar/application/semantics_replay_interpreter.py`:
  - Removed the structural snapshot mismatch failure condition:
    - `if dict(snapshot_data) != derived_snapshot: failures.append("Snapshot mismatch")`
  - Replay success is now governed by:
    - `EQUIV_O.equivalent(committed_envelope, replayed_envelope)`

## Enforcement (regression / CI)

- Added `tests/test_gate5_invariants.py` to assert that replay succeeds under representational drift that preserves π_O.
- Verified with:
  - `pytest -q` (green)
  - `pytest -q tests/test_arch_enforcement.py tests/test_execution_contract_enforcement.py tests/test_semantics_boundary_enforcement.py`

## Consequences

Positive:

- Aligns replay correctness with Gate 5’s bounded invariance definition.
- Prevents brittle failures caused by allowed representational variations.
- Maintains clean separation of concerns:
  - semantic truth = π_O / ≡_O
  - structural differences are diagnostic, not correctness-fatal

Negative / Operational:

- Structural drift will no longer directly fail replay as “semantic mismatch”.
  - Systems relying on structural equality must shift those checks to observability/logging or artifact-level diagnostics.

## Non-goals

- Replay is not a structural schema migration tool.
- Replay is not required to enforce serialization format stability beyond what is necessary to re-derive π_O.
