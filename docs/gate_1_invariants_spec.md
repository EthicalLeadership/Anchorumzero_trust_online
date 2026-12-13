# Blackstar Integration Gate 1: Invariants Specification

Status: Approved
Date: 2026-05-19
Scope: Deterministic governance kernel integration (audit mode, no implementation requirements in this document)

Gate 1.1 semantic closure dependency:

- See docs/gate_1_1_semantic_closure_patch.md for execution identity, ordering, replay strictness, and commit finality locks required before Gate 2 signoff.

## 1. Purpose

This document defines the non-negotiable invariants for integrating Dossier Molson semantics into the Blackstar core runtime. It also defines the small set of adapter-level variability that is allowed without violating core determinism.

This gate is passed only when all invariants are testable and approved.

## 2. Integration Objective

Blackstar core must act as a deterministic execution and governance kernel where:

- command execution is replayable
- persistent evidence is append-only and verifiable
- policy enforcement is fail-closed
- domain-specific behavior is injected through adapters, not hardcoded in core

## 3. Non-Negotiable Invariants

### I1. Deterministic Command Semantics

For a fixed tuple:

- organization_id
- case_id
- input_fingerprint
- engine_version
- policy_version
- causality_id
- command payload

the committed semantic outputs must be deterministic:

- snapshot payload (or canonical reference)
- event set and event ordering
- outbox intent set
- command result identity

No hidden entropy sources are permitted in core decisions.

### I2. Fail-Closed Commit Semantics

Success can be acknowledged only after durable atomic commit of T2 content:

- snapshot
- events
- outbox entries
- usage deltas
- idempotency success mapping

If any T2 sub-write fails, success ack is forbidden.

### I3. Idempotency Correctness

Duplicate command intents (same idempotency fingerprint) must:

- not produce additional snapshots/events/outbox/usage writes
- return the original successful result

Idempotency lookup must happen before durable mutation.

### I4. State-Machine Safety

Command execution must obey a declared transition contract.
Illegal transitions must be rejected deterministically with stable error codes and no mutation.

### I5. Replay Equivalence

Given committed artifacts, replay must re-derive equivalent canonical outcomes and identity constraints:

- snapshot equivalence policy is explicit (exact match or declared normalization-equivalent)
- event identities and sequences validate
- outbox identity derivation validates

### I6. Event/Evidence Append-Only Integrity

Committed events and evidence records are immutable after commit.
Any mutation semantics must be represented as new events, never in-place edits.

### I7. Causality Traceability

Every committed event must include a causality link to its originating command.
Auditors must be able to answer:

- what this command changed
- which events belong to this command

### I8. Tenant Isolation

All reads/writes and derived outputs must remain organization-scoped.
Cross-tenant leakage or cross-tenant ordering assumptions are forbidden.

### I9. Outbox Truth Boundary

External side effects must derive only from committed outbox entries.
Core correctness must never depend on side-effect completion.

### I10. Stable Error Taxonomy

Core failures must use stable error codes for:

- validation
- authorization
- forbidden transition
- engine failure
- storage commit failure
- idempotency failure class

Error classification must not change across retries for the same deterministic failure condition.

## 4. Allowed Variability (Adapter Plane)

The following are allowed to vary per domain adapter, without violating core invariants:

1. Requested event type naming
2. Generated event type naming
3. Outbox side_effect_type naming
4. Outbox payload shape
5. Domain-specific metadata fields in event payloads

Constraints on allowed variability:

- variability cannot alter commit atomicity rules
- variability cannot alter idempotency behavior
- variability cannot break replay identity derivation rules
- variability cannot bypass authorization/state validation path

## 5. Explicitly Forbidden Variability

1. Bypassing T1 idempotency check
2. Returning success before durable T2 commit
3. Writing side effects outside committed outbox intents
4. Using wall-clock or external network calls as hidden decision inputs in core deterministic path
5. Mutating committed events/snapshots in place
6. Allowing adapter overrides to disable core state transition validation

## 6. Conformance Requirements for Later Gates

This gate defines requirements that later gates must formalize and test:

- Gate 2: transition script completeness and forbidden-transition proofs
- Gate 3: task contract schema freeze and versioning
- Gate 4: adapter boundary enforcement suite
- Gate 5: replay and evidence compliance matrix
- Gate 6: storage/indexing/retention behavior under scale

## 7. Acceptance Checklist (Gate 1)

Gate 1 is approved when all are true:

1. Invariants I1-I10 are accepted as normative
2. Allowed variability list is accepted as exhaustive for this integration wave
3. Forbidden variability list is accepted as hard policy
4. Later gate dependencies are accepted

## 8. Open Decisions Deferred to Gate 2+

1. Exact transition script shape for generate command
2. Logical sequence allocation rules (event_seq and ordering source)
3. Snapshot divergence policy details
4. Event schema version migration policy
5. Outbox handler idempotency key exact tuple

## 9. Signoff Section

Requested approver decision for Gate 1:

- Approved as-is (2026-05-19)
