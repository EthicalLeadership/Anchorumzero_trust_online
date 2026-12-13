# Blackstar — Execution Semantics / Policy / Consistency / Side Effects / Trust (Formal)

This document defines the **machine-stable semantics** required before any production deployment.
It is intentionally implementation-agnostic and should constrain:
- command lifecycle
- transaction boundaries
- failure semantics
- projection semantics
- acknowledgement (ack) semantics
- policy model
- consistency model
- side-effect model
- identity + trust model

> Terminology:
> - **Command**: an authenticated request that intends to change system state (e.g., `POST /v1/dossiers/generate`).
> - **Event**: an append-only log record describing a committed state transition.
> - **Snapshot**: an immutable persisted materialization of a dossier version (and exports are immutable snapshots).
> - **Outbox**: durable queue of side effects to be executed after commit.
> - **Projection**: read model derived from events/snapshots (may be eventually consistent).
> - **Causality ID**: correlation/causality identifier included in events for reconstruction.

---

## 1) Priority 1 — Execution Semantics

### 1.1 Command lifecycle (normative)

For any command `C`, the system must execute a lifecycle in this order:

1. **Receive**
   - Validate request envelope (syntax, required fields, content-type).
   - Extract:
     - `organization_id`
     - `case_id`
     - actor identity (actor_id / key id)
     - `idempotency_fingerprint` (derived from input + engine_version + policy_version; or client-supplied idempotency key)
     - declared `request_type` (e.g., generate dossier)

2. **Deterministic idempotency check (no side effects yet)**
   - Determine the canonical `idempotency_fingerprint`.
   - Check storage for an existing *successful* result associated with that fingerprint.
   - If found:
     - return the original successful result **without duplicating events/snapshots/usage**.

3. **Authorization**
   - Enforce role-based authorization for the action against the tenant scope:
     - actor is bound to `organization_id`
     - permissions are checked before any persistent mutation

4. **State transition validation**
   - Load the current case state (scoped by `organization_id` + `case_id`).
   - Validate that the requested transition is allowed by the case lifecycle state machine.
   - If forbidden:
     - reject with a deterministic error code
     - no mutation performed

5. **Engine + policy execution (pure compute)**
   - Compute deterministic outputs:
     - canonical dossier sections
     - canonical snapshot payload
   - Must not perform irreversible side effects.

6. **Atomic persistence commit (transaction boundary)**
   - Persist (atomically) within a single durable commit:
     - idempotency success record (or link)
     - new dossier version snapshot (or durable reference to immutable snapshot)
     - audit events (append-only)
     - outbox entries for any side effects triggered by this command
     - usage counter increments (org-scoped)
   - **No success is acknowledged until this commit is durable.**

7. **Post-commit phase**
   - Acknowledge command result to caller with:
     - dossier version identifier
     - execution status
     - generation metadata including `engine_version` and `policy_version`
   - Projections may update asynchronously (see 1.5).

> **Synchronous vs asynchronous execution:**
> - Default: synchronous if compute completes within request budget.
> - If async:
>   - the first response is `202 Accepted` with a job identifier **after** the *requested* state change and outbox creation commit.
>   - final dossier version availability is exposed by querying job status / version timeline.

---

### 1.2 Transaction boundaries (normative)

A command must define transaction boundaries as:

- **T1 (Idempotency + Validation only)**  
  Allowed to read storage only. No mutation.
- **T2 (Durable commit)**  
  Must include **all** of the following:
  1) immutable snapshot creation (or persistence of snapshot reference that points to already-durable immutable content)
  2) append-only event records for committed outcomes
  3) outbox records for side effects (if any)
  4) org-scoped usage counter increments
  5) idempotency success mapping (so retries return the original result)

**Atomicity requirement:** if any element of T2 fails, the command must be treated as failed and must not return “success”.

---

### 1.3 Failure semantics (normative)

Define failure classes:

1. **Validation failure**
   - Deterministic input envelope errors.
   - No mutation.
   - Response: `4xx` with stable error code.

2. **AuthN/AuthZ failure**
   - Invalid API key / insufficient permissions.
   - No mutation.
   - Response: `401/403` with stable error code.

3. **Rate limit failure**
   - Quota/burst exceeded (org-scoped).
   - No mutation.
   - Response: `429` (optionally include retry-after).

4. **Illegal state transition**
   - Forbidden by case state machine.
   - No mutation.
   - Response: `409 Conflict` with stable error code.

5. **Engine failure (deterministic compute failure or timeout)**
   - No durable snapshot commit.
   - Failure event may be emitted if and only if it is written in the same durable mechanism intended by the platform.
   - Response: `5xx` with stable failure classification.

6. **Storage commit failure (durability failure)**
   - Fail-closed.
   - No success response.
   - Must not emit success events.
   - Retries are permitted but must not duplicate snapshots/events.

**Rule:** “Success” is returned only if the T2 commit is durable and corresponding success events are written within that same durable commit.

---

### 1.4 Projection semantics (normative)

Projections (read models) are derived from:
- immutable dossier snapshots
- append-only audit events

Projection rules:

- Projections are allowed to be **eventually consistent**.
- Projections must be **rebuildable** from the event log + immutable snapshots.
- Event ordering for a given projection must respect:
  - total order per `(organization_id, case_id)`
  - monotonic ordering by event sequence numbers (or event_id in insertion order)

**No projection may become authoritative for correctness**; authoritative truth comes from committed snapshots + event log.

---

### 1.5 Acknowledgement (ack) semantics (normative)

Define ack types:

- **`200 OK` (synchronous success)**
  - Must occur only after T2 durable commit completed.
  - Returned dossier version ID is guaranteed to exist durably.

- **`202 Accepted` (asynchronous accepted)**
  - Must occur only after durable creation of:
    - job request record
    - any initial “requested” event(s) (committed)
    - any outbox entries required for job execution
  - Final dossier snapshot availability is not guaranteed until job completion.

- **Failure responses**
  - No snapshot/version ID is returned as “created”.
  - Error codes are deterministic and tied to failure class.

---

## 2) Priority 2 — Policy Model

### 2.1 What policies are
A **policy** is a versioned, deterministic configuration bundle that constrains how commands execute, including but not limited to:

- dossier generation parameters (engine config/prompting config equivalents)
- export/retention gating rules
- rate-limit thresholds (plan-aware)
- governance checks and feature gating

Each policy has:
- `policy_version` (immutable identifier)
- deterministic behavior for a given input + case context

### 2.2 How policies execute
- Policies execute in the engine/pipeline stage during command lifecycle.
- Policy execution must be pure/deterministic:
  - no network calls
  - no time dependence other than explicitly recorded inputs
- Policy decisions must be recorded:
  - in command metadata
  - and associated events

### 2.3 Determinism
- For fixed:
  - input payload
  - engine_version
  - policy_version
  - case context (as of read time)
- the system must generate identical canonical dossier output.

### 2.4 Replay behavior
- Replay must be possible by:
  - re-running policy+engine with the recorded `policy_version`
  - or by persisting canonical outputs as snapshots and replaying from snapshots

The system must never assume a “current policy” when replaying history.

---

## 3) Priority 3 — Consistency Model

### 3.1 Ordering guarantees
- Strong ordering guarantee is required for stateful domains:
  - per `(organization_id, case_id)`, commands are applied in a single total order
- Across different cases:
  - commands may be processed concurrently
- Across different organizations:
  - isolation is absolute; no cross-org ordering is meaningful.

### 3.2 Concurrency guarantees
- Concurrent commands for the same `(org_id, case_id)` must be resolved by:
  - idempotency fingerprint (duplicate suppression), and/or
  - optimistic concurrency with case version sequencing, and/or
  - serialization at the case aggregate level.

### 3.3 Causality semantics
- Every event includes:
  - `causality_id` linking it to its originating command
- Causality reconstruction must allow:
  - “what did this command do?”
  - “what subsequent commands depended on this result?”

---

## 4) Priority 4 — Side Effect Model (mandatory before deployment)

### 4.1 Rule: side effects are not the source of truth
Side effects include:
- exports generated and stored
- external governance actions (vault ingest, litigation hold triggers)
- notifications / messaging publishes
- any external I/O outside the primary durable commit

### 4.2 Outbox pattern (normative)
- External side effects must be triggered from **committed outbox entries**, not from in-memory state.
- The outbox record must include:
  - `organization_id`
  - `case_id`
  - `version_id` (or dossier version binding)
  - event ids / causality id
  - a payload for the side effect

### 4.3 At-least-once delivery with idempotent handlers
- Side effect execution is allowed to be retried.
- Each side-effect handler must be idempotent over:
  - `(organization_id, causality_id, side_effect_type, version_id)`.

### 4.4 No success-event lying
- Never emit “success” for a command if only side-effect execution succeeded but T2 durable commit did not.
- Never emit “side effect created” unless outbox entry was committed.

---

## 5) Priority 5 — Identity + Trust Model

### 5.1 Identity
- Actor identity is derived from auth credentials:
  - MVP: API key → `organization_id`
  - (enterprise: OAuth/SSO) → actor identity + roles
- Every command must carry:
  - actor_id (or key id)
  - organization_id

### 5.2 Authorization trust boundaries
- Authorization is enforced **before** any durable mutation.
- Tenant isolation is enforced by:
  - scoping all reads/writes by `organization_id`
  - rejecting cross-tenant access.

### 5.3 Cryptographic governance trust
For provenance-like artifacts (e.g., `.zarc`):
- Signatures must be verifiable using a trusted public key set.
- Trust model:
  - system has a configured trust root for governance verification keys
  - key rotation is supported via versioned key ids

### 5.4 Ed25519 / DAG signer semantics
- Provenance entries must be:
  - integrity-protected (hash chain)
  - signature-protected (Ed25519)
- Verification must be performed when artifacts are ingested into governance stores.

### 5.5 Key rotation semantics
- Public keys are versioned.
- Verification accepts:
  - any currently trusted public keys (or the public key version recorded in metadata)

---

## Implementation Notes (how this constrains real code)

If you implement `POST /v1/dossiers/generate` and export:
- ensure the API returns 200 only after T2 commit
- implement idempotency fingerprint persistence
- implement outbox for exports/governance integration triggers
- implement per-(org,case) ordering
- record engine_version and policy_version in snapshots/events
- enforce tenant isolation at the repository/query layer
