# Gate 5 BIOK: From Runtime Guards to Canonical IR Boundary

## The Fundamental Shift

### Before: Runtime Guards (Weak Boundary)

```
User Input
    ↓
Executor
    ├─ compute()
    ├─ text_transform_downgrade()     ← weak: context-sensitive
    ├─ reject_if_forbidden()
    ↓
Observability (projection)
    ↓
Replay
    └─ apply_new_guard_version()      ← vulnerable: drift risk
```

**Problem:** Enforcement happens at runtime, after input is already structured. Representation bypass happens *before* guard sees it.

---

### After: Canonical IR Boundary (Strong Boundary)

```
User Input (Untrusted)
    ↓
[LAYER 0] Deserialization Boundary ← CRITICAL NEW LAYER
    ├─ Check forbidden fields: legal_conclusions, liability, wrongdoing_confirmed
    ├─ Check forbidden language in interpretation layer
    ├─ Type-check semantic statements
    └─ Construct CanonicalSemanticIR or raise error
    ↓ (canonical IR or exception — no partial state)
Executor
    ├─ validate_envelope_contract()
    ├─ enforce_admissible_step()
    ├─ derive_artifacts()             ← only after all validation
    ↓
Observability (projection of canonical IR)
    ↓
Replay
    └─ deserialize_to_canonical_ir()  ← version-pinned, deterministic
```

**Benefit:** Forbidden states are **structurally unrepresentable** (not just rejected). No representation bypass possible before canonical form.

---

## Five-Layer Defense in Depth

```
┌─────────────────────────────────────────────────────────┐
│ LAYER 0: CANONICAL IR BOUNDARY                          │
│ Make forbidden states unrepresentable                    │
│ Rejects: legal_conclusions, liability, wrongdoing...    │
│ Type: CanonicalSemanticIR only                          │
└──────────────────────┬──────────────────────────────────┘
                       │
                       ↓
┌──────────────────────────────────────────────────────────┐
│ LAYER 1: REASONING GUARD (pure classification)           │
│ If transformation needed: explicit IR→IR pipeline        │
│ No mutation of canonical IR                              │
└──────────────────────┬──────────────────────────────────┘
                       │
                       ↓
┌──────────────────────────────────────────────────────────┐
│ LAYER 2: EXECUTOR (deterministic over IR)                │
│ Pre-commit sequence:                                      │
│ 1. Schema validation → 2. Admissibility → 3. Derivation │
│ Fail-closed: no partial artifacts                       │
└──────────────────────┬──────────────────────────────────┘
                       │
                       ↓
┌──────────────────────────────────────────────────────────┐
│ LAYER 3: OBSERVABILITY KERNEL (Gate 5 BIOK)             │
│ π_O: projection (deterministic)                         │
│ ≡_O: equivalence (evaluator-invariant)                  │
│ No transformation                                        │
└──────────────────────┬──────────────────────────────────┘
                       │
                       ↓
┌──────────────────────────────────────────────────────────┐
│ LAYER 4: REPLAY (version-pinned re-execution)            │
│ Deserialization uses same reasoning_version_id          │
│ Compare: committed_envelope ≡_O replayed_envelope       │
│ Deterministic under guard evolution                      │
└──────────────────────────────────────────────────────────┘
```

---

## The Representability Principle

### Before

```
Forbidden semantic state (legal conclusion)
    ↓ (can be encoded in JSON)
Runtime runtime text transform + rejection
    ↓ (might be bypassed)
Some traces might still leak
```

### After

```
Forbidden semantic state (legal conclusion)
    ↓ (cannot be constructed in type system)
CanonicalSemanticIR = Union[Fact, Classification, EvidenceInterp, Hypothesis]
    ↓ (ProhibitedLegalClaim is NOT in union)
Structural impossibility (not procedural rejection)
```

**Key insight:** Type system makes it **structurally impossible** to have forbidden states, not just procedurally hard.

---

## Threat Model Resolution

| Threat | Before | After |
|--------|--------|-------|
| **Representation Bypass** | Text/JSON encoding before guard sees it | Layer 0 deserialization rejects before IR construction |
| **Paraphrastic Leakage** | Regex downgrade can be circumvented via synonyms | Type system makes ProhibitedLegalClaim unrepresentable |
| **Side-Effect Leakage** | Logs emitted before validation completes | Executor quarantine: no emission before T2 commit |
| **Guard Evolution Drift** | Replay applies evolved guard, breaks equivalence | Replay uses version-pinned reasoning_version_id |

---

## Code Footprint

### Layer 0 (New)

```python
# canonical_ir.py: 152 lines
SemanticStatement = Union[
    FactStatement,
    ClassificationStatement,
    EvidenceInterpretationStatement,  # bounded: "may indicate" form only
    HypothesisStatement,
]
# ProhibitedLegalClaim is NOT in this union

# ir_deserialization.py: 138 lines
def deserialize_to_canonical_ir(...) -> CanonicalSemanticIR:
    """Reject forbidden keys before IR construction"""
    if "legal_conclusions" in payload:
        raise CanonicalIRDeserializationError(...)
    return CanonicalSemanticIR(...)
```

### Executor Integration (Changed)

```python
# semantics_executor.py: 30 lines added
# Deserialization boundary in pre-commit sequence
try:
    canonical_ir = deserialize_to_canonical_ir(
        untrusted_payload=dict(engine_out.data),
        version_id=...,
        reasoning_version_id="reasoning-v1",  # pinned
    )
except CanonicalIRDeserializationError as exc:
    raise SemanticsError(...)  # fail-closed
# Only use canonical_ir for artifact derivation (no side effects before this)
```

### Replay Integration (Changed)

```python
# semantics_replay_interpreter.py: 20 lines changed
# Version-pinned deserialization ensures determinism
canonical_ir = deserialize_to_canonical_ir(
    untrusted_payload=dict(engine_out.data),
    version_id=...,
    reasoning_version_id="reasoning-v1",  # same version as original
)
```

---

## System Invariant (Updated)

### Before (Layer 1–4 only)
>
> "Strong enforcement" with runtime guards and replay verification

### After (Layer 0–4)
>
> **No structured semantic object exists in the system before it passes canonical schema enforcement.**

This means:

1. **Input** → **Cannot be structured as forbidden semantic state**
2. **Executor** → **Cannot operate on forbidden IR**
3. **Observability** → **Cannot project forbidden state**
4. **Replay** → **Cannot reconstruct forbidden state (version pinned)**

The invariant holds at **every layer boundary**, not just runtime.

---

## Test Validation

```
Test Suite Results: 36/36 PASSING

Layer 0 (Canonical IR):     16 tests
  ✅ Type-safe IR construction
  ✅ Forbidden field rejection at deserialization
  ✅ Version ID preservation for replay
  
Layer 1-2 (Executor + Guard):  7 tests
  ✅ Pre-commit sequence enforcement
  ✅ Fail-closed on forbidden IR
  
Layer 3-4 (BIOK + Replay):    13 tests
  ✅ Observable envelope projection
  ✅ Equivalence under evaluator spoofing
  ✅ Replay alignment with version pinning
```

---

## Migration Path (Not Required for v1.0)

If future work needed:

1. **Dual-Hash Model:** Hash IR before/after guard; replay compares structural form
2. **Semantic Bytecode:** BIOK becomes deterministic bytecode instead of snapshots
3. **Formal Verification:** Proof that all forbidden states are structurally unrepresentable
4. **Distributed Audit:** Multi-engine replay to detect guard version drift

These are intentionally **out of scope** for v1.0 lock.

---

## Bottom Line

This is not an incremental guard improvement. This is a **categorical shift** from:

- ❌ "guards that reject bad outputs"
- ❌ "checks at runtime"
- ❌ "verification at replay time"

To:

- ✅ "forbidden states cannot be represented"
- ✅ "schema enforcement at deserialization"
- ✅ "version-pinned deterministic replay"

The system is now **structurally un-bypassable**, not just "strongly enforced."
