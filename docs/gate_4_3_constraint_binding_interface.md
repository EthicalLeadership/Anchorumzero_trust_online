# Blackstar Integration Gate 4.3: Constraint Binding Interface (CBI-0)

Status: Draft for approval
Date: 2026-05-20
Depends on: Gate 4 Approved, Gate 4.1 Approved, Gate 4.2 (PRR-0) Approved
Scope: Define the minimal executable binding surface that converts the constraint lineage
(BIOK, Gate 4.1, Gate 4.2 PRR-0) into runtime-enforceable hooks without creating a new semantic
authority layer.

## 0. Core Problem

The constraint lattice is currently strong in specification and weak in operational closure.

State as of Gate 4.2:

- BIOK is runtime-hard: canonical IR construction is fail-closed; forbidden states are
  structurally unrepresentable; legal output boundary validation is an executed check.
- Gate 4.1 projection contracts are partially enforced at the interface level.
- Gate 4.2 PRR-0 registry and overlap semantics are specification-first.
- Composition guards over terminal agent outputs are documented but not bound.

Without CBI-0, the failure mode is:

> spec-layer inflation without enforcement closure

Each formal constraint layer describes the correct behavior but does not bind it to a concrete
enforcement moment. This causes the constraint lattice to become advisory rather than invariant-
preserving under system evolution.

CBI-0 closes this gap.

The purpose of CBI-0 is NOT to add new semantic rules.
Its purpose is:

1. define exactly where each constraint becomes executable
2. attach BIOK, Gate 4.1, and Gate 4.2 rules to concrete runtime hooks
3. make spec/runtime equivalence auditable
4. prevent silent divergence between declared and actual behavior

## 1. Purpose

CBI-0 is a binding interface layer, not a semantic authority.

CBI-0 semantic freeze constraint:

- CBI-0 may define binding hooks, failure surfaces, enforcement moments, and audit evidence
  structures that connect existing constraint specs to runtime behavior
- CBI-0 may not redefine canonical IR validity or BIOK structural rules (owned by BIOK)
- CBI-0 may not redefine projection contract semantics (owned by Gate 4.1)
- CBI-0 may not redefine projection descriptor structure, overlap computation, or overlap classes
  (owned by Gate 4.2 PRR-0)
- CBI-0 may not introduce new agent types, arbitration policies, composition algebra, or
  second-agent routing semantics

## 2. Constraint Chain

The binding chain CBI-0 closes is:

```text
BIOK (structural IR validity)
    → Gate 4.1 (projection contract stability)
    → Gate 4.2 (projection registry + overlap classification)
    → Gate 4.3 CBI-0 (enforcement binding layer)         ← this document
    → ACL-0 (composition algebra, future)
```

Each layer adds constraint. CBI-0 converts those constraints into executable obligations.

## 3. Must Have Requirements

### M1. Projection Enforcement Hook

For every admitted agent A at any execution moment:

```text
actual_ir_field_access(A, execution) ⊆ declared_projection(A, version)
```

If an agent accesses any CanonicalSemanticIR field outside its declared scope, execution MUST
fail immediately.

Enforcement moment: per-execution, before artifact derivation.
Failure mode: BIOK-adjacent structural observability violation; no partial output.

### M2. Registry Validation Hook

Before any multi-agent orchestration execution begins:

```text
for all A in active_agents:
    ProjectionDescriptor(A, version) exists in registry
    and
    for all B in active_agents where A != B:
        Classification(A, B) exists in registry
        and Classification(A, B) is consistent with Overlap(pi_A, pi_B)
```

If any descriptor is missing or any required overlap classification is absent or inconsistent,
startup MUST fail.

Enforcement moment: startup or pre-execution orchestration initialization.
Single-agent exception: with one agent, pairwise overlap classification is vacuously satisfied.
Descriptor presence and projection integrity still apply.
Failure mode: registry validation error; system does not proceed to agent execution.

### M3. Composition Guard Hook

Terminal agent output MUST NOT re-enter canonical IR space without an explicit re-validation bridge.

```text
for all agent output O and any subsequent canonical IR construction:
    O may not be treated as a CanonicalSemanticIR without explicit re-validation
    O may not be silently chained as input to another agent as if it were canonical IR
```

This hook is active in single-agent mode. Legal Agent v1 output is terminal by construction;
the composition guard prevents future implicit re-entry.

Enforcement moment: orchestration boundary, post-agent-execution.
Failure mode: composition guard error; the output is rejected from re-entry without explicit bridge.

### M4. Spec/Runtime Equivalence Audit Hook

Declared constraint state (registry, projection contracts) MUST have an auditable correspondence
to bound runtime behavior.

```text
SPEC(pi_registry, projection_contracts) ≡ EXEC(runtime_binding_state)
```

This equivalence is not required to be continuously evaluated at execution time.
It MUST be evaluable on demand for audit and version-change review.

Enforcement moment: audit-time, on-demand, and required at version upgrade.
Failure mode: structured audit record identifying divergence between declared and observed state.

## 4. Should Have Requirements

### S1. Structured Binding Audit Record

Each enforcement failure SHOULD emit a structured record containing:

- agent_id
- declared_version
- binding_hook_id (which of M1-M4 fired)
- declared_scope or declared_registry_state
- observed_violation (what was actually accessed or missing)
- registry_hash at time of violation

### S2. Single-Agent Baseline Documentation

The binding system SHOULD include explicit documentation of which hooks are vacuously satisfied
or reduced in scope when only one agent is registered.

Current single-agent baseline (Legal Agent v1):

- M1 (projection enforcement): fully applicable
- M2 (registry validation): partially applicable (descriptor presence + projection integrity only)
- M3 (composition guard): fully applicable (terminal output re-entry prohibition)
- M4 (audit equivalence): fully applicable

### S3. Hook Registration at Agent Admission

When an agent is admitted to the system, it SHOULD register its binding obligations explicitly
rather than inheriting them implicitly at execution time.

### S4. Startup Validation Report

At system startup, the binding layer SHOULD produce a structured summary of:

- registered agents and their descriptor versions
- overlap matrix state (M2 status)
- composition guard configuration (M3 status)

## 5. Could Have Requirements

### C1. Static Binding Analysis

CBI-0 hooks MAY be statically evaluated against declared projection descriptors before deployment,
without requiring a running system.

### C2. Continuous Audit Mode

The spec/runtime equivalence hook (M4) MAY run continuously in a background audit mode rather
than only on-demand.

## 6. Normative Interface Set

CBI-0 defines four minimal abstract interfaces. These are enforcement surfaces only.
They bind existing constraints — they do not define new semantic rules.

### 6.1 IProjectionAccessMonitor

Purpose: enforce M1 (projection scope enforcement).

Activation: per-agent, per-execution.

Contract:

```text
declare(agent_id, version, descriptor) → registers declared scope
monitor(agent_id, version, field_access) → raises ProjectionBindingError if out of scope
```

### 6.2 IProjectionRegistryValidator

Purpose: enforce M2 (registry completeness and consistency).

Activation: startup or pre-orchestration.

Contract:

```text
validate(registry, active_agent_ids) → raises RegistryValidationError if:
    - any descriptor is missing
    - any required pairwise overlap classification is absent
    - any overlap class is inconsistent with computed scope intersection
```

### 6.3 ICompositionGuard

Purpose: enforce M3 (terminal output non-re-entry).

Activation: orchestration boundary, post-agent-execution.

Contract:

```text
guard(output_object, target_type) → raises CompositionGuardError if:
    output_object is a terminal agent output and target_type is CanonicalSemanticIR
    and no re-validation bridge is registered for this transition
```

### 6.4 IBindingAuditEmitter

Purpose: enforce M4 (spec/runtime equivalence auditability).

Activation: on-demand or at version change.

Contract:

```text
emit_audit(registry, runtime_state) → BindingAuditRecord
    BindingAuditRecord contains:
        - registry_hash
        - runtime_state_hash
        - equivalence_status (EQUIVALENT | DIVERGED)
        - divergence_details (empty if equivalent)
```

## 7. Layer Integration

### 7.1 BIOK (Layer 0)

BIOK remains the authority for canonical IR structural validity.

CBI-0 binds BIOK indirectly: projection enforcement (M1) and composition guard (M3) operate at
the BIOK boundary. CBI-0 does not define or redefine BIOK rules.

### 7.2 Gate 4.1 Projection Contracts

Gate 4.1 defines what stable, replay-safe projections look like.

CBI-0 binds those definitions to enforcement moments. The projection access monitor (M1) is the
executable surface of Gate 4.1's projection isolation requirement.

### 7.3 Gate 4.2 PRR-0

PRR-0 defines the registry data model, overlap computation, and overlap classes.

CBI-0 binds PRR-0 validation rules to a startup/pre-execution enforcement moment (M2) and makes
the overlap matrix a verifiable runtime artifact rather than a conceptual object.

### 7.4 Agents (Layer 1)

Agents are consumers of CBI-0 enforcement. They do not implement it.

Each agent MUST:

- have a registered descriptor before execution
- operate within declared projection scope
- produce terminal output that cannot re-enter canonical IR without bridge

### 7.5 Orchestration (Layer 2)

Orchestration is bound by M2 (registry must be valid before it executes) and M3 (it may not
silently route terminal outputs back into canonical IR space).

Orchestration may use audit records from M4 to detect version drift.

### 7.6 ACL-0 (future)

CBI-0 is a prerequisite for ACL-0 becoming operationally binding.

ACL-0 defines composition algebra. Without CBI-0, composition rules are declarative but not
executable. With CBI-0, composition constraints become enforceable at orchestration boundaries.

## 8. Grounding Against Legal Agent v1

Legal Agent v1 is the sole empirical grounding case for CBI-0 at this stage.

### M1 Grounding

Legal Agent v1 declared projection scope (from `legal_reasoning_engine._bind_facts()`):

Observed fields:

- statement type discrimination across all statement classes
- `FactStatement`: content, source_id
- `EvidenceInterpretationStatement`: evidence_reference, interpretation
- `HypothesisStatement`: claim
- `ir.statements` (top-level iteration)

Explicitly excluded:

- `ClassificationStatement` field values (type-checked only to skip)
- `FactStatement.statement_type` field value (structural check only)
- `EvidenceInterpretationStatement.bounds`
- `HypothesisStatement.supporting_evidence_ids`
- `ir.version_id`, `ir.reasoning_version_id` (metadata, consumed by executor not agent)

The projection enforcement hook for Legal Agent v1 would bind access to this declared scope.

### M2 Grounding

With one agent, M2 requires only:

- legal_agent_v1 descriptor exists in registry
- descriptor scope is internally consistent

No pairwise overlap classification is required until a second agent is admitted.

### M3 Grounding

`LegalAnalysisOutput` is structurally terminal. It is a frozen dataclass that shares no fields
with `CanonicalSemanticIR`. The composition guard for Legal Agent v1 should verify that no output
field is treated as a semantic IR statement.

### M4 Grounding

Audit equivalence for Legal Agent v1 means:

- the declared projection descriptor matches the empirically observed field access pattern
- no undeclared field access has occurred in test-covered execution paths

## 9. Forbidden Operations

The following are invalid by definition and cannot be authorized by any system component:

- an agent accessing an IR field not in its declared descriptor scope
- orchestration admitting an agent with no registered descriptor
- orchestration admitting a multi-agent pair with undeclared overlap when overlap is non-empty
- any agent output being treated as canonical IR without an explicit re-validation bridge
- any runtime mutation of a registered projection descriptor
- any post-hoc reclassification of an overlap after orchestration has begun

## 10. Spec Drift Risk

The specific failure mode CBI-0 is designed to prevent:

> formal constraint layers accumulate without operational binding, causing the system to be
> correctly specified but incompletely enforced

This failure is silent: tests may pass, specs may be internally consistent, and reasoning may be
sound, but the runtime system can drift away from spec without detection.

CBI-0 makes that drift detectable and fail-fast by introducing explicit enforcement moments for
each constraint type.

## 11. Dependency Ordering

Implementation ordering is enforced by logical dependency:

1. BIOK canonical IR boundary — already implemented and runtime-hard
2. Gate 4.2 PRR-0 projection registry — specification approved; data model to be implemented
3. Gate 4.3 CBI-0 binding interfaces — this document; interfaces to be implemented
4. Gate 5.1 Empirical Projection Profile (Legal Agent v1) — calibration evidence for M1 binding
5. ACL-0 Agent Composition Law — depends on CBI-0 binding interfaces existing
6. Second agent onboarding — depends on CBI-0 M1/M2/M3 being runtime-hard

## 12. Summary

CBI-0 converts the constraint lattice from:

> correctly specified but partially enforced

to:

> correctly specified and operationally bound

It does this by defining four enforcement moments (projection scope, registry validity, composition
boundary, spec/runtime equivalence) and four minimal interface surfaces that attach to those moments.

CBI-0 preserves the clean authority separation of the existing stack. No semantic rules change.
Only enforcement binding is added.
