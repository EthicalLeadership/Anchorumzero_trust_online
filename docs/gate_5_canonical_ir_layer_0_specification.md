# Gate 5 BIOK: Layer 0 Canonical IR Boundary — Architecture Specification

**Status:** Locked (2026-05-20)  
**Version:** 1.0 (Post-audit hardening)  
**Revision:** Canonical IR boundary enforcement (moved from runtime guards to representation boundary)

---

## Executive Summary

This specification documents the structural shift from **runtime enforcement** (late-stage constraints) to **canonical IR enforcement** (representation-time unbypassability).

### The Core Invariant

> **No structured semantic object exists in the system before it passes canonical schema enforcement.**

This means:

1. **Forbidden semantic states are structurally unrepresentable** (not just rejected)
2. **Deserialization is the enforcement boundary** (not executor-time guards)
3. **Type system prevents invalid state construction** (not procedural validation)
4. **Replay uses version-pinned IR deserialization** (ensures deterministic equivalence)

---

## Layers (Minimal Change Model)

### Layer 0: Canonical IR Boundary (NEW — CRITICAL)

**Purpose:** First canonical representation; make forbidden semantic states unrepresentable.

**Key Principles:**

- Deserialization converts untrusted input to canonical IR type
- Forbidden fields (legal_conclusions, liability, wrongdoing_confirmed) are checked and rejected
- Forbidden interpretation language (e.g., "establishes liability") is rejected
- Type system enforces only representable semantic statements

**Semantic Statement Types:**

```
SemanticStatement = Union[
    FactStatement,                      # Verifiable facts only
    ClassificationStatement,            # Routing/classification decisions
    EvidenceInterpretationStatement,   # Evidence-bounded interpretation ("may indicate", not legal conclusion)
    HypothesisStatement,               # Speculative claims subject to verification
]
```

**What is NOT representable:**

- ProhibitedLegalClaim (unrepresentable type)
- Legal conclusions
- Liability determinations
- Wrongdoing confirmations

**Invariant Enforced:**

> Evidence interpretation is bounded to forms like "may indicate", "could support if...". Legal conclusions ("confirms wrongdoing", "establishes liability") cannot be expressed in the IR.

**Deserialization Contract:**

```
UntrustedPayload → CanonicalSemanticIR | CanonicalIRDeserializationError

Properties:
  - Deterministic (same input → same output or same error)
  - Version-pinned (reasoning_version_id embedded)
  - Fail-closed (invalid input → exception, no partial IR)
  - No side effects before IR is constructed
```

---

### Layer 1: Reasoning Guard (Pure Reject-Only)

**Purpose:** Classification boundary enforcement (no mutation, no transformation).

**Changed Responsibility:**

- **BEFORE (Layer 0+1 merged):** Text-based downgrade + rejection = mixed semantics + constraint enforcement
- **NOW (Layer 0 separate):** Only classification or rejection; no transformation

**If transformation becomes necessary in future:**

Must be explicit IR → IR pipeline before version pinning:

```
IR_input → normalize() → IR_normalized → version_pin() → semantics_commit()
```

With strict rules:

1. Transformation completes before identity is computed
2. Each step produces well-formed IR
3. Guard version pins the normalized form

---

### Layer 2: Executor (Deterministic Execution)

**Purpose:** Execute command over canonical IR only.

**Pre-commit Guard Sequence:**

1. Canonical IR deserialization (new, critical)
2. Envelope schema validation
3. Step-wise admissibility check
4. Evaluator metadata variant check
5. **Then:** Artifact derivation (no side effects before this point)

**Fail-Closed:**

- All validation before T2 commit
- No partial artifact emission on failure
- No logs/traces before invariance commit (executor side-effect quarantine)

---

### Layer 3: Observability Kernel (Gate 5 BIOK)

**Purpose:** Observable envelope projection + equivalence.

**Core Primitives:**

- π_O (ProjectionOperator): project IR to observable
- ≡_O (EquivalenceRelation): evaluator-invariant equivalence

**Properties:**

- No transformation (projection only)
- Version-pinned (canonical_ir_version, reasoning_version_id included)
- Semantic-neutral metadata partitioning

---

### Layer 4: Replay (Version-Pinned Re-execution)

**Purpose:** Deterministic re-execution with version pinning.

**Key Change:**

- Replay uses **same reasoning_version_id** as original execution
- Canonical IR deserialization uses pinned version
- Guard evolution does not break replay equivalence

**Replay Equivalence Model:**

```
committed_envelope ≡_O replayed_envelope
  iff: π_O(committed) = π_O(replayed)
  AND: reasoning_version_id_committed = reasoning_version_id_replayed
```

---

## Critical Invariants

### Invariant 1: Representation Boundary First

> Enforcement is only as strong as the earliest canonical representation.

**This means:**

- Deserialization is the real boundary (not executor-time validation)
- Invalid states must be unrepresentable (not just rejected)
- No alternate ingestion paths can bypass canonical IR

### Invariant 2: No Observable Emission Before Invariance Commit

> No logs, traces, observability hooks, or partial artifacts before T2 commit.

**Why this matters:**

- Executor can emit invalid traces even if execution ultimately fails
- Audit guarantees depend on atomic commit
- System must quarantine side effects until validation completes

### Invariant 3: Deterministic Transformation (If Used)

> Transformation and validation are separate concerns.

```
Valid: S → S_normalized (deterministic)
       S_normalized → accept | reject (classification only)

Invalid: S → transform(S) + validate(S)  (interleaved)
```

Interleaving creates paraphrastic leakage.

### Invariant 4: Version-Pinned Reasoning

> Replay uses **exact same guard version** as original execution.

**Consequence:**

- Guard evolution cannot break replay equivalence
- Each envelope includes reasoning_version_id
- Replay enforces version match before comparison

---

## Threat Model & Defense

### Threat 1: Representation Bypass

**Attack:** Embed forbidden semantic state in alternate encoding (JSON string, nested payload, etc.)

**Defense:** Canonical IR deserialization rejects untrusted input at type boundary. Forbidden fields are checked before IR construction completes.

### Threat 2: Paraphrastic Leakage

**Attack:** Rephrase forbidden legal conclusion as "may indicate evidence that could support" to bypass text-based downgrade

**Defense:** Layer 0 moves from text transformation to typed semantic statements. ProhibitedLegalClaim is structurally unrepresentable; no paraphrase can fix it.

### Threat 3: Side-Effect Leakage

**Attack:** System logs/traces emit before validation completes; invalid trace persists even if execution fails

**Defense:** Executor side-effect quarantine: no observable emission before T2 commit. All validation in pre-commit phase.

### Threat 4: Guard Evolution Drift

**Attack:** Guard definition changes; replay applies new guard and produces different projection, breaking equivalence guarantee

**Defense:** Version-pinned reasoning_version_id. Replay uses exact same guard version as original execution.

---

## Implementation Changes (From Prior Architecture)

### Before (Runtime Guards Model)

```
input → executor → reasoning_guard(text transform) → observability → replay(new guard)
```

**Problem:** Guard applied at execution time; replay not pinned.

### After (Canonical IR Model)

```
input → deserialize_to_canonical_ir(Layer 0 boundary)
     → executor(deterministic IR execution)
     → observability(projection only)
     → replay(version-pinned IR deserialization)
```

**Benefit:** Forbidden states unrepresentable at Layer 0; no transformation/validation interleaving; version pinning ensures replay determinism.

---

## Code Changes

### New Modules

| Module | Purpose |
|--------|---------|
| `canonical_ir.py` | Typed semantic IR (Layer 0 definition) |
| `ir_deserialization.py` | Deserialization boundary enforcement |

### Modified Modules

| Module | Change |
|--------|--------|
| `semantics_executor.py` | Pre-commit sequence includes canonical IR deserialization |
| `semantics_replay_interpreter.py` | Uses version-pinned IR deserialization |
| `reasoning_guard.py` | Moved to pure classification (no text mutation) |

### Test Coverage

- `test_canonical_ir.py`: Type safety, forbidden field rejection, version pinning
- `test_reasoning_guard.py`: Executor fail-closed on forbidden IR
- `test_semantics_backbone.py`: Snapshot structure updated to IR format

---

## Global Invariant Statement

> No amount of correlated metadata or alternate encoding is sufficient to convert system routing outputs into legal determinations. Forbidden semantic states (ProhibitedLegalClaim) are **structurally unrepresentable** in canonical IR. Evidence interpretation is **bounded to forms like "may indicate"**. Replay enforcement uses **version-pinned guard definitions** ensuring deterministic equivalence under guard evolution. No observable emission occurs before **atomic invariance commit**.

This invariant holds across all five layers (L0 canonical IR, L1 reasoning guard, L2 executor, L3 observability kernel, L4 replay) and cannot be bypassed at representation boundary, transformation boundary, execution boundary, or audit boundary.

---

## Lock Status

**This specification is locked as of 2026-05-20.**

- No semantic broadening without new gated approval cycle
- Canonical IR boundary is foundational; changes require full re-audit
- Version-pinning is non-negotiable; guard evolution must be explicit
- Fail-closed executor is non-negotiable; partial artifacts forbidden

---

## Next Steps (Out of Scope for This Lock)

Possible future hardening (not in v1.0):

1. **Dual-Hash Invariance Model:** Store pre-guard and post-guard IR hashes; replay compares structural form only
2. **Bytecode Execution:** BIOK as deterministic semantic bytecode instead of IR snapshots
3. **Formal Verification:** Proof that forbidden semantic states are unrepresentable under all input transformations
4. **Multi-Region Audit:** Distributed replay across independent engines to detect guard drift

These are not included in v1.0 lock.

---

## Signoff

**Architecture:** Bounded Invariance Observability Kernel (BIOK) with Layer 0 canonical IR boundary  
**Threat Coverage:** Representation bypass, paraphrastic leakage, side-effect leakage, guard evolution drift  
**Test Status:** 36 passing tests across all layers  
**Audit Status:** Locked (v1.0)
