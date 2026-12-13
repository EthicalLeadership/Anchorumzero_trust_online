# Blackstar Integration Gate 1.1: Semantic Closure Patch (Deterministic Foundation Lock)

Status: Approved
Date: 2026-05-19
Scope: Formal semantic closure of Gate 1 invariants
Intent: Remove ambiguity in determinism, replay, ordering, and identity semantics

## 1. Purpose

This patch defines the missing formal semantics required to make Gate 1 invariants unambiguous and testable.

This patch does not:

- introduce new system behavior
- modify architecture
- add new components

This patch only locks interpretation of existing invariants into deterministic rules.

## 2. Canonical Execution Identity Model (CEIM)

Definition:

execution_id =
SHA256(
  organization_id |
  case_id |
  input_fingerprint |
  policy_version |
  engine_version |
  causality_id
)

Rules:

- execution_id is immutable once derived
- all downstream artifacts must reference execution_id
- idempotency is keyed only on execution_id

Constraint:

- no additional fields may participate in identity resolution

## 3. Deterministic Ordering Model (DOM)

### 3.1 Event Ordering Rule

All events produced within a single execution_id are ordered by:

event_seq = strictly monotonic integer assigned at emission time

Constraints:

- event_seq must start at 0 per execution_id
- event_seq must not be reordered after assignment
- event_seq must be the only ordering primitive for replay

### 3.2 Cross-Execution Ordering

There is no global ordering guarantee across execution_ids.

## 4. Snapshot Semantics Model (SSM)

Definition:
A snapshot is a canonical materialization of system state at commit boundary for a given execution_id.

Equivalence rule:

Strict mode (default):
hash(snapshot_a) == hash(snapshot_b)

Normalized mode (optional, explicit only):
Snapshots may be equivalent if:

- all semantic fields match under declared normalization rules
- ordering differences are ignored only if explicitly declared per field

Constraint:

- normalization rules must be declared outside the kernel (never inside core logic)
- normalized replay mode is non-authoritative for kernel correctness; strict replay mode remains authoritative

## 5. Commit Finality Model (CFM)

Definition:
A commit is final when all of the following are true:

1. snapshot is persisted durably
2. event set is fully persisted
3. outbox entries are persisted
4. idempotency mapping is written
5. execution_id is marked COMPLETE

Rule:

- no success response may be emitted before all five conditions are satisfied

Failure rule:

- if commit is interrupted, system must treat execution_id as FAILED
- partial artifacts must not be treated as valid state
- retry must reuse execution_id or explicitly create a new causality_id

## 6. Idempotency Model (IM)

Definition:
idempotency_key = execution_id

Rules:

- repeated submission with same execution_id must return identical snapshot reference
- repeated submission with same execution_id must return identical event set reference
- repeated submission with same execution_id must return identical outbox reference
- repeated submission must not generate new events or side effects

Constraint:

- idempotency cannot be partially satisfied
- identical means return cached result; different means new execution_id required

## 7. Replay Equivalence Model (REM)

Definition:
Replay is valid if, given stored artifacts (snapshot, event sequence, outbox set), re-execution produces:

computed_execution_trace == stored_execution_trace

Strict rule:
Replay validation must check:

1. event_seq integrity
2. event content integrity
3. snapshot hash equivalence
4. outbox identity equivalence

Constraint:

- replay equivalence is strict only (no normalization unless explicitly enabled per snapshot rule)

## 8. Concurrency Assumption Model (CAM)

Definition:
Within a single execution_id, execution is logically single-threaded.

Rules:

- no parallel event emission ordering assumptions allowed
- event_seq enforces ordering determinism
- concurrency exists only across execution_ids

Constraint:

- any parallelism must be expressed as separate execution_ids

## 9. Outbox Finality Model (OFM)

Definition:
Outbox entries are declarative side-effect intents generated at commit boundary.

Rules:

- outbox entries are immutable once committed
- outbox entries are not executed by kernel
- external system execution is outside kernel responsibility

Finality condition:
Outbox is valid only if:

- associated execution_id is in COMPLETE state
- commit finality model is satisfied

## 10. Forbidden Interpretations (Critical Lock)

The following interpretations are explicitly invalid.

Identity expansion is forbidden:

- execution_id may not include timestamps
- execution_id may not include runtime randomness
- execution_id may not include environment variables

Event reordering is forbidden:

- event_seq may not be recalculated
- event_seq may not be inferred
- event_seq may not be adjusted post-hoc

Snapshot mutation is forbidden:

- snapshots may not be edited in place
- snapshots may not be partially overwritten

Partial idempotency is forbidden:

- system may not return cached snapshot but regenerate events
- system may not reuse events but alter outbox

## 11. Impact of This Patch

After applying Gate 1.1, Gate 1 becomes:

- semantically closed
- replay-defined
- identity-stable
- ordering-deterministic
- commit-atomic

## 12. Effect on Gate 2

Before this patch:

- ambiguous state transitions
- undefined ARCHIVE semantics
- unclear persistence boundaries

After this patch:

- state transitions operate on fixed execution semantics
- ARCHIVE becomes a bounded terminal state without semantic ambiguity
- persistence decisions become deterministic consequences, not design choices

## 13. Final Statement

Gate 1 is formally closed at semantic level sufficient for deterministic system design.

Gate 2 is well-posed and decision-valid.

## 14. Signoff Section

Requested approver decision for Gate 1.1:

- Approved as-is (2026-05-19)
