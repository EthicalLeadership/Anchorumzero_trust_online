# Plan: Legal Agent v1 — Safe Reasoning Layer on BIOK

**Status:** Planning (ready for implementation)  
**Complexity:** Intermediate (Phase 1 — confidence scoring + rule graphs)  
**Integration:** Maps to existing domain/ and application/ structure  

---

## TL;DR

Design a legal reasoning module that:

1. **Consumes Canonical IR** (read-only from BIOK)
2. **Implements 4-stage reasoning pipeline** (fact binding → rule mapping → inference → output)
3. **Produces structured legal output** (interpretations, risk scores, conditional conclusions)
4. **Never mutates BIOK or influences constraints** (fail-closed: rejection, not correction)
5. **Fits cleanly into existing module hierarchy** without coupling

---

## Steps

### Step 1: Define Legal Agent Domain Models

**Location:** `/src/blackstar/domain/legal_agent/`

**Create:**

- `legal_models.py` — Core legal domain types
  - `LegalFact` (normalized fact from IR)
  - `ApplicableRule` (statute/rule matched to facts)
  - `InferenceNode` (reasoning step with confidence)
  - `LegalArgument` (chain of reasoning)
  - `LegalIssue` (question to be resolved)

- `legal_knowledge.py` — Legal rule database interface
  - `RuleRegistry` (statute, precedent, policy lookup)
  - `JurisdictionFilter` (scope constraints)
  - `RuleApplicability` (confidence scoring per rule)

### Step 2: Define Legal Agent Output Schema

**Location:** Extend `/src/blackstar/domain/semantics_models.py`

**Add:**

- `LegalAnalysisOutput` (frozen dataclass)
  - `issues_identified: tuple[LegalIssue, ...]`
  - `applicable_rules: tuple[ApplicableRule, ...]`
  - `supporting_evidence: tuple[str, ...]` (reference to IR fact IDs)
  - `inference_chain: tuple[InferenceNode, ...]`
  - `confidence_scores: dict[str, float]` (per conclusion)
  - `uncertainty_flags: tuple[str, ...]` (missing info, conflicting rules, etc.)
  - `reasoning_version: str` (pinned for audit)
  - `prohibited_conclusions: tuple[()]` (always empty — enforced by BIOK)

### Step 3: Design Legal Agent Pipeline (4-Stage Model)

**Location:** `/src/blackstar/application/legal_reasoning_engine.py`

**Stage 1: Fact Binding Layer**

```
Input: CanonicalIR (immutable)
Output: LegalFact[] (normalized, type-checked)

Responsibility:
- Convert IR facts/entities to legal primitives
- Extract relevant context (timeline, parties, documents)
- Validate all facts exist in IR (no inference at this stage)
```

**Stage 2: Rule Mapping Layer**

```
Input: LegalFact[]
Output: ApplicableRule[] (with applicability scores)

Responsibility:
- Query RuleRegistry for matching statutes/precedents
- Filter by jurisdiction
- Score confidence per rule (0.0-1.0)
- No reasoning yet (just rule activation)
```

**Stage 3: Reasoning Engine**

```
Input: ApplicableRule[], LegalFact[]
Output: InferenceNode[] (inference graph)

Responsibility:
- Apply rules to facts
- Handle rule conflicts (preference order)
- Generate supporting arguments
- Compute confidence propagation
- Identify gaps/uncertainties
```

**Stage 4: Output Generator**

```
Input: InferenceNode[] graph
Output: LegalAnalysisOutput (structured)

Responsibility:
- Synthesize inference graph into conclusions
- Format as structured output
- Mark uncertainty/confidence
- Ensure no prohibited semantic states
- Serialize for BIOK validation
```

### Step 4: Define BIOK-Agent Interface Contract

**Location:** New file `/src/blackstar/interface/legal_agent_ports.py`

**Input Port (from BIOK to Agent):**

```python
class ICanonicalIRConsumer(Protocol):
    """Legal Agent safely consumes Canonical IR."""
    def analyze(
        self,
        canonical_ir: CanonicalSemanticIR,
        case_id: str,
        organization_id: str,
    ) -> LegalAnalysisOutput:
        """
        Analyze case using Canonical IR.
        
        Contract:
        - canonical_ir is immutable; agent cannot modify it
        - output must be LegalAnalysisOutput (validates against schema)
        - no side effects on BIOK state
        """
```

**Output Validation (BIOK validates Legal Agent output):**

```python
def validate_legal_analysis_output(output: LegalAnalysisOutput) -> None:
    """
    BIOK enforces structural safety on Legal Agent output.
    
    Checks:
    - prohibited_conclusions is empty (always)
    - no forbidden keys in serialized output
    - confidence scores are valid floats [0.0, 1.0]
    - evidence references exist in original IR
    - reasoning_version matches BIOK version
    """
```

### Step 5: Integrate Legal Agent into Executor

**Location:** Modify `/src/blackstar/application/semantics_executor.py`

**New Orchestration:**

```
1. [BIOK] Deserialize input → Canonical IR
2. [BIOK] Validate IR contract
3. [Legal Agent] Call legal_agent.analyze(canonical_ir)
4. [Legal Agent] Return LegalAnalysisOutput
5. [BIOK] Validate legal output at boundary (no mutations, no prohibited states)
6. [Executor] Derive artifacts from both IR + legal analysis
7. [Executor] Commit T2 (atomic)
```

**Fail-Closed Rule:**

- If legal analysis fails → exception, no artifacts
- If legal analysis violates output schema → exception, no artifacts
- BIOK does NOT fix or mutate legal output

### Step 6: Design Audit Trail for Legal Reasoning

**Location:** Extend `/src/blackstar/application/semantics_replay_interpreter.py`

**Replay Contract:**

```
1. Replay Canonical IR (version-pinned, deterministic)
2. Replay legal analysis using same legal_agent version
3. Compare: committed_legal_output ≡ replayed_legal_output
4. If divergence → flag as non-deterministic (audit failure)
```

**Invariant:** Legal agent must be deterministic given same IR + same version.

### Step 7: Version Pinning for Legal Reasoning

**Location:** Extend `semantics_models.py`

**Add:**

```python
@dataclass(frozen=True)
class LegalAgentVersion:
    rule_registry_version: str
    inference_engine_version: str
    knowledge_cutoff_date: str  # when rule knowledge was last updated
```

**Requirement:**

- Each `LegalAnalysisOutput` includes `legal_agent_version`
- Replay uses exact same version
- Prevents reasoning drift from evolving rule bases

---

## Relevant Files

### Existing (will extend)

- [semantics_models.py](semantics_models.py) — Add LegalAnalysisOutput, LegalAgentVersion
- [semantics_executor.py](semantics_executor.py) — Add legal agent orchestration step
- [semantics_replay_interpreter.py](semantics_replay_interpreter.py) — Add legal output verification

### New (to create)

- `domain/legal_agent/legal_models.py` — Legal domain types
- `domain/legal_agent/legal_knowledge.py` — Rule registry interface
- `application/legal_reasoning_engine.py` — 4-stage pipeline implementation
- `interface/legal_agent_ports.py` — BIOK-Agent boundary contracts
- `tests/test_legal_agent_pipeline.py` — Stage-by-stage tests
- `tests/test_legal_agent_biok_integration.py` — Boundary validation tests

---

## Verification

### 1. Stage Tests (unit)

- **Fact Binding:** IR → LegalFact[] preserves all facts, validates schema
- **Rule Mapping:** LegalFact[] → ApplicableRule[] finds correct rules, scores confidence
- **Inference:** ApplicableRule[] + LegalFact[] → reasoning graph is sound
- **Output:** LegalAnalysisOutput schema validates, no prohibited conclusions

### 2. Integration Tests

- **BIOK→Agent Interface:** Legal agent receives immutable IR, cannot modify
- **Agent→BIOK Output Validation:** BIOK rejects invalid legal output
- **Atomicity:** Entire legal analysis succeeds or fails; no partial results
- **Determinism:** Same IR + same version → identical output

### 3. Audit Tests

- **Replay Consistency:** Committed output ≡ replayed output (version-pinned)
- **Version Pinning:** Changing rule base changes version_id (prevents silent drift)

---

## Decisions

### Decision 1: Read-Only IR Consumption

**Why:** Prevents contamination of BIOK state. Legal agent is a "reader," not "writer."

### Decision 2: Structured Output Schema

**Why:** Prevents free-text semantic leakage. Output is type-safe and BIOK-validatable.

### Decision 3: Fail-Closed (Not Fail-Safe Correction)

**Why:** If legal analysis violates schema, reject. Don't try to "fix" it. Maintains separation.

### Decision 4: Deterministic Reasoning Engine

**Why:** Enables audit via replay. Probabilistic reasoning would require different model.

### Decision 5: Rule Registry Versioning

**Why:** Legal knowledge evolves; versioning allows replay without drift.

---

## Boundary Clarity

| Responsibility | BIOK | Legal Agent |
|---|---|---|
| **Structure Validity** | ✅ Enforces IR schema | ❌ Assumes valid IR |
| **Legal Reasoning** | ❌ No legal knowledge | ✅ Applies rules to facts |
| **Output Safety** | ✅ Validates legal output schema | ❌ Doesn't enforce IR |
| **Uncertainty Handling** | ❌ No probabilistic logic | ✅ Scores confidence |
| **Audit Trail** | ✅ Replay verification | ✅ Version-pinned reasoning |

---

## Critical Non-Overlaps

### BIOK does NOT

- Reason about law
- Interpret evidence
- Apply rules
- Handle legal uncertainty

### Legal Agent does NOT

- Validate IR structure
- Enforce schema contracts
- Manage observability
- Perform audit verification

---

## Next Steps After Design

1. **Implement Legal Models** (`legal_models.py`)
2. **Implement Rule Registry Interface** (`legal_knowledge.py`)
3. **Implement 4-Stage Pipeline** (`legal_reasoning_engine.py`)
4. **Implement Boundary Contracts** (`legal_agent_ports.py`)
5. **Integrate into Executor** (modify `semantics_executor.py`)
6. **Test Stage-by-Stage** (`test_legal_agent_pipeline.py`)
7. **Test BIOK Integration** (`test_legal_agent_biok_integration.py`)
8. **Test Audit/Replay** (extend replay tests)

---

## Lock Status

This plan defines the clean separation. Once implemented, it establishes:

> **BIOK guarantees structural safety; Legal Agent provides domain reasoning; they remain orthogonal.**
