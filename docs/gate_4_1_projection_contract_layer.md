# Blackstar Integration Gate 4.1: Projection Contract Layer (PCL)

Status: Draft for approval
Date: 2026-05-19
Depends on: Gate 1 Approved, Gate 1.1 Approved, Gate 2 Approved, Gate 3 Approved, Gate 4 Approved
Scope: Formalize the Projection Contract Layer to give observable surfaces explicit governance, preventing observables themselves from becoming an unconstrained semantic authority surface

## 0. Core Problem

Gate 4 established that system semantics operate only over observable projections:

O(h) = (piE(h), piC(h), piP(h))

This shift eliminates hidden FSM authority from histories and traces.
But it introduces a new risk: observables themselves can become a hidden semantic authority surface.

Without explicit projection contracts:

- replay correctness becomes projection-version dependent
- determinism becomes implementation-sensitive
- admissible transformations become undefined semantic mutation points
- auditability loses falsifiability

The Projection Contract Layer (PCL) seals this risk.

The purpose of the PCL is NOT to canonicalize histories.
Its purpose is:

1. define stable observable surfaces
2. constrain semantic drift
3. preserve replay determinism
4. preserve audit falsifiability
5. prevent hidden FSM reintroduction through projection behavior

## 1. Purpose

Gate 4.1 does not add execution capabilities.
Gate 4.1 governs the construction, versioning, and validation of observable projections to ensure that
projection behavior is itself deterministic, auditable, and FSM-resistant.

Gate 4.1 semantic freeze constraint:

- Gate 4.1 may define projection contracts, serialization rules, transformation registries, observable
  equivalence semantics, and replay validation constraints
- Gate 4.1 may not redefine the three projection components piE, piC, piP or their semantic roles
- Gate 4.1 may not redefine Gate 4 OCK invariants OCK-1 through OCK-7
- Gate 4.1 may not redefine Gate 1.1 identity/ordering/replay/commit semantics
- Gate 4.1 may not reintroduce state-driven execution, canonical history selection, or quotient
  construction

## 2. Must Have Requirements

### M1. Observable-Only Semantic Authority

Kernel semantic validity MUST be defined only over observable projections:

O(h) = (piE(h), piC(h), piP(h))

Where:

- piE: execution observable projection
- piC: case observable projection
- piP: policy observable projection

Raw histories MUST NOT be semantic authorities.

### M2. Operational History Preservation

Histories MUST still exist as operational artifacts for:

- append-only evidence
- replay execution
- causality proofs
- deterministic reconstruction
- auditability
- outbox derivation

Formal rule:

Histories are operational artifacts.
Observables define semantic admissibility.

These two roles are strictly non-overlapping. No mechanism may elevate a history to semantic
authority status.

### M3. Projection Contract Stability

Each projection MUST define:

- schema
- serialization rules
- version compatibility policy
- deterministic field ordering
- admissible omission rules
- forbidden entropy sources

Projection behavior MUST be replay-stable.

### M4. Observable Completeness

Projection contracts MUST expose sufficient information to detect:

- replay divergence
- policy divergence
- causality divergence
- illegal state materialization
- unauthorized mutation

A projection that hides semantically relevant divergence is invalid.

### M5. Admissible Transformation Registry

All admissible transformations MUST be explicitly declared.

Transformation categories:

- projection-local reordering
- metadata elision
- serialization normalization
- replay compaction
- archive compaction
- policy snapshot freezing

Undeclared transformations are forbidden.

### M6. Observable Preservation Constraint

All admissible transformations MUST preserve observable invariants:

For all admissible T:

O(T(h)) = O(h)

This rule defines semantic admissibility and is co-equal with OCK-2 from Gate 4.

### M7. Projection Version Governance

Projection schemas MUST include:

- projection_version
- compatibility_class
- migration policy
- replay support window

Replay MUST declare the projection contract version used.

### M8. Deterministic Projection Construction

Projection construction MUST be deterministic for a fixed:

- input history
- engine version
- policy version
- projection version

Forbidden inputs:

- wall-clock time
- unordered map iteration
- network-derived metadata
- hidden runtime entropy

### M9. ARCHIVE Stability Semantics

ARCHIVE MUST be defined as:

ARCHIVE(h) iff O(h) remains stable under all admissible extensions.

This definition is consistent with Gate 4 OCK-4 (terminality as closure stability) and is the
operational decidability form of that theorem.

Operational refinement:

ARCHIVE(h) iff O(h) remains invariant under all admissible extensions within declared replay
support horizon H.

The replay support horizon H MUST be explicitly declared by the projection contract set.

ARCHIVE is NOT:

- a transition
- a workflow state
- a commit operation

ARCHIVE is a projection-stability condition.

### M10. Projection Isolation

Projection implementations MUST NOT:

- reconstruct hidden FSM semantics
- infer undeclared transitions
- derive hidden ordering semantics
- synthesize semantic state from implementation details

Projection logic is observational only.

## 3. Should Have Requirements

### S1. Projection Hashing

Each projection SHOULD produce a projection_hash computed over canonical serialized observable
payloads.

### S2. Replay Observable Diffing

Replay tooling SHOULD support:

- projection-level diffing
- policy observable diffing
- causality observable diffing

### S3. Transformation Proof Metadata

Admissible transformations SHOULD emit:

- transformation_id
- transformation_class
- projection_impact_set

### S4. Projection Capability Discovery

Projection registries SHOULD expose:

- supported versions
- compatibility windows
- replay guarantees
- deprecated fields

## 4. Could Have Requirements

### C1. Formal Verification Harness

Projection invariance MAY be machine-verified.

### C2. Projection Equivalence Testing

Alternative projection implementations MAY be tested for observational equivalence.

## 5. Semantic Axioms

### A1. Observable Equivalence Defines Semantic Equivalence

Two executions are semantically equivalent iff their observables are equivalent under the active
projection contract set.

Operational histories alone MUST NOT define semantic identity.

### A2. Operational Histories Are Non-Authoritative

Operational histories exist for: replay, auditability, causality reconstruction, evidence
preservation, and outbox derivation.

They MUST NOT independently define semantic admissibility.

### A3. Admissible Transformations Preserve Observable Equivalence

All admissible transformations MUST preserve observable equivalence.

Any transformation that changes semantic observables is invalid.

### A4. Projection Contracts Define Observable Construction

All observable construction behavior MUST be defined exclusively through declared projection
contracts.

No hidden runtime behavior may alter observable semantics.

### A5. Hidden Runtime State Is Semantically Forbidden

Semantic interpretation MUST NOT depend on:

- wall-clock timing
- process-local state
- runtime traversal topology
- non-deterministic iteration
- undeclared policy context
- external mutable services

## 6. Canonical Observable Equivalence

Two observables O1 and O2 are semantically equivalent iff:

1. their canonical serialized forms are byte-equivalent
2. all admissible normalization transforms produce equivalent envelopes
3. no semantically relevant divergence exists between execution observables, case observables, or
   policy observables
4. projection-version compatibility constraints are satisfied

Observable equivalence evaluation MUST be deterministic.

## 7. Canonical Observable Serialization

### Serialization Rules

All observable serialization MUST obey:

- UTF-8 encoding only
- deterministic key ordering
- stable collection ordering
- explicit null semantics
- timezone normalization to UTC
- canonical timestamp precision
- deterministic integer representation
- deterministic floating-point normalization
- Unicode NFC normalization

### Forbidden Serialization Semantics

The following are forbidden:

- NaN semantic ambiguity
- Infinity semantic ambiguity
- locale-sensitive formatting
- runtime-dependent encoding
- implicit timezone conversion
- implementation-defined map ordering

### Canonical Hashing

Projection hashes MUST be computed over canonical serialized envelopes only.

Hash inputs MUST NOT depend on:

- runtime memory layout
- insertion ordering
- serialization library implementation details

## 8. Observable Completeness Semantics

A divergence is semantically relevant iff it can alter:

- admissibility decisions
- replay equivalence
- policy evaluation
- causality interpretation
- archive stability
- externally observable behavior

Projection contracts that omit semantically relevant divergence are invalid.

## 9. Policy Observability Constraint

Any policy input capable of influencing admissibility MUST appear within piP.

Hidden policy inputs are forbidden.

This includes:

- policy timing context
- authorization material
- policy snapshots
- rule-set identifiers
- policy-derived capability flags

Policy execution MUST remain replay-observable.

This constraint is the PCL operationalization of the representation-insensitivity invariant established
in Gate 4, Section 6: if O(h1) = O(h2) then piP(h1) = piP(h2).

## 10. Replay Engine Semantic Constraints

Replay engines are operational infrastructure, not semantic authorities.

Equivalent replay engines MUST produce equivalent observables.

Replay engine upgrades MUST NOT alter:

- observable equivalence
- admissibility outcomes
- archive stability
- causality observables

If replay behavior changes semantic observables, the replay engine is non-conformant.

## 11. ARCHIVE Decidability Semantics

ARCHIVE stability MUST be operationally decidable.

Therefore ARCHIVE is defined over:

- admissible extension classes
- bounded replay-support horizons
- frozen policy domains

Formal operational definition:

ARCHIVE(h) iff O(h) remains invariant under all admissible extensions within support horizon H.

The replay-support horizon H MUST be explicitly declared by the projection contract set.

## 12. Projection Isolation Enforcement

Projection implementations MUST NOT:

- infer hidden lifecycle phases
- derive undeclared workflow states
- reconstruct implicit FSMs
- synthesize transition categories
- depend on replay traversal topology
- infer semantics from event ordering patterns unless explicitly declared

Projection behavior MUST remain observational only.

## 13. Projection Failure Semantics

### Invalid Projection Behavior

If projection validation fails:

- observable construction MUST fail closed
- replay validation MUST fail deterministically
- audit artifacts MUST be preserved
- partial semantic acceptance is forbidden

### Hash Mismatch Behavior

Projection hash mismatches MUST:

- invalidate semantic equivalence
- emit deterministic audit failures
- preserve conflicting observables for forensic review

### Version Incompatibility

Projection compatibility violations MUST:

- reject replay equivalence claims
- emit explicit incompatibility classifications
- prevent silent downgrade behavior

## 14. Projection Trust Governance

Projection contracts are governance-controlled artifacts.

The system MUST define:

- projection registration authority
- transformation registration authority
- compatibility approval authority
- replay trust validation
- projection signing requirements

Projection contracts MUST be cryptographically identifiable.

Undeclared projections are forbidden.

## 15. Forbidden Semantic Drift Patterns

The following are invalid under Gate 4.1:

F1. Projection Drift: two equivalent histories producing different observable outputs.

F2. Hidden Ordering Semantics: projection behavior depending on implementation iteration order.

F3. Replay-Sensitive Policy Outcomes: policy observables changing under admissible replay.

F4. Implicit FSM Reconstruction: projection layers inferring undeclared workflow states.

F5. Observable Incompleteness: projection omission hiding causally meaningful divergence.

## 16. Conceptual Architecture

The kernel divides into three layers:

Operational Layer:

- Append-Only Histories
- Replay Engine
- Outbox
- Causality Ledger

Projection Layer:

- Execution Projection piE
- Case Projection piC
- Policy Projection piP

Semantic Validation Layer:

- Observable Validator
- Transformation Registry
- Replay Comparator

Data flow:

Append-Only Histories feed each projection.
Each projection feeds the Observable Validator.
The Transformation Registry and Replay Comparator also feed the Observable Validator.
The Observable Validator is the sole semantic authority surface.

## 17. Normative Interfaces

### Projection Contract

Each projection contract MUST implement the following interface:

```text
ProjectionContract<TInput, TObservable>:
  projectionId: string
  projectionVersion: string
  compatibilityClass: string
  serialize(input: TInput) -> bytes
  project(input: TInput) -> TObservable
  validate(observable: TObservable) -> ValidationResult
  hash(observable: TObservable) -> string
  admissibleTransformations() -> list[TransformationDescriptor]
```

### Observable Envelope

```text
ObservableEnvelope:
  execution: ExecutionObservable
  case: CaseObservable
  policy: PolicyObservable
  projectionVersion: string
  projectionHash: string
```

### Transformation Descriptor

```text
TransformationDescriptor:
  transformationId: string
  transformationClass: one of:
    "serialization"
    "projection-reorder"
    "archive-compaction"
    "metadata-elision"
  preservesObservables: bool
  affectedProjections: list[string]
```

## 18. Replay Validation Algorithm

### Observable Equivalence Preconditions

Observable equivalence MUST be evaluated only after:

1. canonical serialization
2. admissible normalization transforms
3. projection compatibility validation
4. policy observability validation

Semantic comparison prior to canonicalization is forbidden.

### Algorithm

Inputs:

- operational history h
- projection contract version
- replay engine version
- policy version

Output:

- observable equivalence decision

Steps:

1. Load history h
2. Construct observable O(h)
3. Replay h to produce h'
4. Construct observable O(h')
5. Compare observable envelopes
6. Validate admissible transformation constraints
7. Emit deterministic replay verdict

## 19. Implementation Phases

Phase 1 — Projection Registry:

- projection contract registry
- version negotiation
- projection validation interfaces

Phase 2 — Observable Envelope Standardization:

- serialization rules
- deterministic hashing
- field ordering
- canonical replay comparison format

Phase 3 — Transformation Governance:

- admissible transformation registry
- transformation validation pipeline
- observable preservation tests

Phase 4 — Replay Comparator:

- replay observable diff engine
- projection-level validation
- deterministic replay reports

Phase 5 — Projection Audit Harness:

- projection drift tests
- replay equivalence suites
- policy observability tests
- causality divergence tests

## 20. Acceptance Obligations

Gate 4.1 is complete when:

1. replay observables remain deterministic under admissible transformations
2. projection drift is detectable and reproducible
3. hidden FSM reconstruction attempts fail validation
4. policy timing divergence is observable
5. ARCHIVE stability remains invariant under admissible extension
6. observable contracts remain version-governed and replay-safe

Evidence collection MUST include:

- replay comparison artifacts
- projection hashes
- transformation logs
- projection validation reports
- policy observability traces

## 21. Signoff Section

Requested approver decision for Gate 4.1:

- Approve as-is
- Approve with edits
- Reject and revise
