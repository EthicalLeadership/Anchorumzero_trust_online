# Blackstar Semantic Closure Spec (v0)
This document closes the remaining correctness gaps required to make the implemented execution backbone *fully deterministic and replay-correct*.

Scope:
- Deterministic execution kernel semantics (Priority 1–5)
- Event/provenance schema closure
- Snapshot + replay algorithm
- Side effects via committed outbox (outbox delivery correctness)
- Concurrency/ordering model
- Identity + trust + deterministic authorization boundaries
- Error/invariant model completeness

Non-scope:
- Distribution scale beyond a single logical ordering domain (org, case)
- Real adapters (GPU/NVML/NATS/ANCHORUM) beyond mockable integration points

---

## 0. Terminology (must be consistent)
- **Command**: an authenticated request to execute a state transition (e.g., generate dossier).
- **Command lifecycle**: T1 (read-only) then T2 (durable commit).
- **T2 commit**: atomic write of snapshot + events + outbox + usage + idempotency mapping.
- **Event**: append-only record describing a committed state transition.
- **Snapshot**: immutable persisted materialization used for reconstruction/projection rebuild.
- **Outbox**: committed side-effect intents created in the same T2 commit.
- **Projection**: derived read model, rebuildable from events + snapshots.
- **Causality ID**: ties events to the originating command.
- **Logical time**: a replay-reconstructable sequence number (not wall-clock).

---

## 1. Global Invariants Engine (missing in code, required)
### 1.1 Required invariants (global, always-enforced)
1. **Tenant isolation**: all reads/writes are scoped by `organization_id`.
2. **Per-(org,case) linearizability**: committed commands for a given `(org,case)` define a single total order.
3. **State machine correctness**: case lifecycle transitions must follow the declared state machine.
4. **Idempotency correctness**:
   - duplicate commands must not create duplicate snapshots/events/outbox/usage
   - duplicates must return the original successful result
5. **Success-event honesty**:
   - events of type `*_SUCCEEDED` may be emitted only if the T2 commit succeeded
6. **Schema closure**:
   - every stored event/snapshot must include a schema/version identifier and be replayable under that identifier

### 1.2 Where invariants must live
- **Authoritative enforcement** must be in the Core Plane (kernel/application orchestration).
- Projection/ingress plane must never relax invariants.

---

## 2. State Transition Model Closure (missing in code)
### 2.1 State machine definition
Declare a *single authoritative* case state machine:
- States: `created`, `active`, `generating`, `versioned`, `archived`
- Allowed transitions:
  - `created -> active`
  - `active -> generating`
  - `generating -> versioned`
  - `versioned -> active`
  - `active -> archived`
  - `versioned -> archived`

### 2.2 Required rule for command semantics
A “generate dossier” command must define exactly which transition(s) occur.
Two options (choose one explicitly in implementation):
- **Option A: multi-step transition with events**
  - generate causes `active -> generating -> versioned -> active` in one T2 commit (events for each sub-step)
- **Option B: single-step transition model**
  - generate maps directly `active -> active` but still logs intermediate conceptual states in events metadata

**Current implementation risk**:
- `CorePlaneGenerateDossierExecutor` only uses a simplified `case_next_state` and commits `case_next_state=active` directly in Phase 0.
- This must be replaced with a declared transition script for the generate command.

### 2.3 Replay requirement
Replay must validate transitions using the same transition script, guaranteeing:
- impossible transitions never appear in committed history
- deterministic reconstruction of case state sequence

---

## 3. Event Schema Closure (missing in code)
### 3.1 Event versioning
Add to every event record:
- `event_schema_version` (string or int)
- `event_type` and payload normalization rules

Rule:
- event payload serialization must be canonical (use the single source of truth canonical JSON encoding)

### 3.2 Event immutability and normalization
For each stored event:
- payload is stored exactly in normalized form (no later re-encoding ambiguity)
- event id is computed deterministically from:
  - `(organization_id, case_id, causality_id, event_type, event_seq_or_index, logical_time)`
- logical time comes from committed ordering (see Section 6)

**Current gap**:
- `AuditEvent` model in `src/blackstar/domain/semantics_models.py` does not include schema version and lacks normalization contract.

---

## 4. Snapshot Semantics Closure (missing in code)
### 4.1 Snapshot completeness rule
Each committed dossier version snapshot must contain:
- immutable canonical dossier JSON data (full snapshot)
- metadata sufficient for replay:
  - `engine_version`
  - `policy_version`
  - `input_fingerprint`
  - `input_hash` (or equivalent canonical digest)
  - `version_number` + `version_id`

### 4.2 Snapshot vs events divergence rules
Replay validity rule:
- Either snapshot is treated as the materialized truth
- Or snapshot is treated as a verification artifact whose content must match replayed compute output

Pick and document, then test.

**Current gap**:
- snapshot persistence is delegated to `ITransactionalPersistence`, but the semantics and divergence policy are not specified.

---

## 5. Outbox Delivery Correctness Model (missing in code)
### 5.1 Outbox commit and handler semantics
Outbox entries created in T2 must be the only allowed basis for side effects.

Delivery guarantees must be specified:
- **At-least-once** outbox delivery with idempotent handlers (recommended)
- **Exactly-once** is not feasible without consensus; must not be claimed.

### 5.2 Outbox idempotency key
Handlers must be idempotent over:
- `(organization_id, causality_id, side_effect_type, version_id)`

### 5.3 Side-effect ordering
For a given `(org,case)`:
- side effects related to the same version must be applied in outbox order
- ordering is replay-verified using logical time / event_seq

### 5.4 No-success-lies integration rule
If T2 commit fails:
- no outbox entry exists
- side effect execution must never run for that causality_id

---

## 6. Replay Algorithm Specification (missing in code)
### 6.1 Replay inputs
Replay is defined by:
- list of committed snapshots (per case, per version)
- list of committed events (append-only)
- event schema versioning rules
- policy execution rules and engine execution rules

### 6.2 Replay steps (normative)
1. Reconstruct case aggregate state by replaying committed events in `(org,case)` order.
2. For each dossier version, materialize:
   - snapshot data (authoritative by completeness rule)
   - optionally verify snapshot matches canonical compute output deterministically
3. Rebuild projections by applying deterministic projection functions over the same event stream.

### 6.3 Determinism contract
Given identical:
- input payload (via canonical hashing/fingerprint)
- `engine_version` and `policy_version`
- case context as reconstructed at replay time
-> replay must produce identical canonical dossier JSON and event stream (modulo derived projection ordering).

---

## 7. Consistency / Concurrency Model (partially defined, missing closure)
### 7.1 Ordering guarantee
- The system must enforce single-writer ordering per `(org,case)`:
  - via locking or version sequencing
- Concurrency policy must be deterministic:
  - duplicates return existing result, not race between two different commits

### 7.2 Isolation level (determinism-safe)
For the in-memory Phase 1 implementation:
- treat each T2 commit as fully isolated by a single-threaded per-case executor
- specify that concurrent generates for the same `(org,case)` must serialize or resolve by idempotency mapping

### 7.3 Logical time
All committed entities must carry replay-reconstructable logical time:
- use `event_seq` or `logical_order_seq` allocated inside the T2 commit

**Current gap**:
- executor currently uses wall clock only (`timestamp_ns=int(time.time_ns())`) and lacks logical sequence.

---

## 8. Identity + Trust Determinism (missing in code)
### 8.1 Identity model
Every command must include:
- `actor_id`
- `organization_id`
- optional `role` or authorization context

### 8.2 Deterministic authorization
Authorization must be deterministic given:
- actor identity
- roles/policies
- command intent
- policy_version / authorization policy version

No network calls permitted in authorization evaluation for Core Plane determinism.

### 8.3 Cryptographic trust boundaries
For provenance ingestion/signatures:
- define a trust root set of verification keys
- verify Ed25519 signatures during governance ingestion
- define key rotation semantics (versioned verification keys)

---

## 9. Error Model Closure (missing in code)
### 9.1 Stable error schema
Every failure must return:
- `StableErrorCode`
- stable human-readable message (or message key)
- no nondeterministic text

### 9.2 Retry vs abort classification
Define:
- retryable failures (timeouts, transient compute, transient storage unavailability)
- non-retryable failures (validation/auth/state transition violations)
- duplicate semantics classification (idempotency duplicates are non-retryable; they return original result)

---

## 10. Engineering-to-spec mapping (what to change next)
This section lists the concrete reconciliation needed between current implementation and the closure spec.

### 10.1 Current implementation (what exists)
- `src/blackstar/application/semantics_executor.py`:
  - implements T1/T2 skeleton, idempotency lookup, authz pre-mutation, state transition validation, events + outbox commit
- `src/blackstar/domain/semantics_models.py`:
  - provides command/result/event/outbox models
- `tests/test_semantics_backbone.py`:
  - tests idempotency duplicate suppression, forbidden transitions, fail-closed, causality in events

### 10.2 Must address
1. State transition script for generate command must match declared state machine (Section 2)
2. Event schema versioning + canonical normalization rules (Section 3)
3. Snapshot completeness/divergence policy and replay verification algorithm (Section 4, Section 6)
4. Outbox delivery correctness semantics + idempotent handler model tests (Section 5)
5. Logical time / sequencing model for replay determinism (Section 6, Section 7)
6. Concurrency serialization rules per `(org,case)` (Section 7)
7. Deterministic authorization model inputs + trust-root verification rules (Section 8)
8. Add tests for the above invariants (Section 1–9)

---

## 11. Acceptance criteria for “semantic closure v0”
The kernel is semantically closed when:
1. Replay correctness is machine-testable:
   - replay(state_before) == state_after for any committed command trace
2. Outbox correctness:
   - side effects never run without committed outbox
   - retries do not duplicate
3. Schema/versioning:
   - events/snapshots include schema version and replay under that version succeeds
4. Concurrency:
   - concurrent duplicates resolve deterministically
5. Invariants:
   - global invariants are enforced and violations are impossible in committed history
