# Dossier Generation API — Scope And Boundaries

This document states exactly what exists today for the dossier-generation
surface, what was added to expose it, and what is deliberately still missing.
It is the reference for anyone deciding whether this service is safe to wire
into a real deployment.

---

## 1. Already implemented (unchanged by this work): the deterministic core

These are pre-existing and are **not** modified by the API surface:

| Component | Location | Role |
| --- | --- | --- |
| `CorePlaneGenerateDossierExecutor` | `src/blackstar/application/semantics_executor.py` | The only execution path. Owns the T1/T2 lifecycle. |
| `derive_generate_artifacts()` | `src/blackstar/domain/semantics/derivations.py` | The **single source of truth** for snapshot, audit events, and outbox entries. |
| Canonical IR boundary | `src/blackstar/domain/semantics/canonical_ir.py`, `ir_deserialization.py` | Makes prohibited semantic states structurally unrepresentable. |
| CBI-0 governance chain | `src/blackstar/application/cbi_0_*` | Non-optional on the live execution path. |
| Gate-5 observability checks | `src/blackstar/domain/semantics/observability.py` | `π_O` projection and `≡_O` equivalence enforced **pre-commit**. |

Invariants enforced by architecture tests (`tests/test_execution_contract_enforcement.py`):

- No `AuditEvent(...)` / `OutboxEntry(...)` constructor call outside `derivations.py`.
- `commit_generate_t2(...)` is invoked from exactly one place: `semantics_executor.py`.
- `derive_generate_artifacts(...)` is called from exactly one place: `semantics_executor.py`.
- The replay interpreter never invokes the T2 commit boundary.

---

## 2. Added: the service and persistence adapters

### 2.1 Transport-agnostic service

`src/blackstar/application/dossier_generate_service.py`

- `DossierGenerateRequest` — the inbound DTO. `timestamp_ns` is optional.
- `DossierGenerateService.generate(...)` — maps a request (or an execution
  envelope) onto a `GenerateDossierCommand` and delegates to the executor.
  It introduces **no** artifact construction, no identity derivation, and no
  additional persistence.
- `derive_timestamp_ns_deterministically(...)` — SHA-256 based, wall-clock free.
  Two identical requests therefore derive identical `version_id`s, which is what
  makes replay and idempotency meaningful.

### 2.2 In-memory port adapters

`src/blackstar/application/in_memory_dossier_adapters.py`

| Port | Adapter | Notes |
| --- | --- | --- |
| `IAuthzProvider` | `AllowAllAuthzProvider` | Dev/smoke only. Allows everything. |
| `ICaseStore` | `InMemoryCaseStore` | Case state + monotonic `get_next_version_number`. |
| `IIdempotencyStore` | `InMemoryIdempotencyStore` | Keyed by `input_fingerprint`. |
| `ITransactionalPersistence` | `InMemoryTransactionalPersistence` | Single atomic T2 method: snapshot + events + outbox + usage deltas + idempotency record. |

`InMemoryTransactionalPersistence.commit_generate_t2()` is the atomic unit of
work. On failure it raises before mutating anything, so no partial
"committed" state is ever user-visible.

### 2.3 HTTP transport

`src/blackstar/interfaces/http/`

- `app.py` — `create_app()` builds the FastAPI app and mounts the v1 router.
- `main.py` — `uvicorn` entrypoint (`blackstar.interfaces.http.main:app`).
- `v1/dossiers.py` — `POST /v1/dossiers/generate`.
- `v1/error_mapping.py` — the single place where domain failures become HTTP.

FastAPI, Starlette, httpx and uvicorn **are installed** in `.venv`
(`.venv/lib/python3.10/site-packages`), so the HTTP surface is live, not
speculative. The import guards remain only so the module stays importable if
the optional web stack is ever absent; in that case `router` is `None`.

#### Request contract

The route is a plain `dict` payload, so no Pydantic model is required:

```json
{
  "organization_id": "org_1",
  "case_id": "case_1",
  "actor_id": "actor_api_key_1",
  "input_fingerprint": "fp_1",
  "engine_version": "engine_vA",
  "policy_version": "policy_v1",
  "input_payload": { "raw": "messy legal notes" },
  "causality_id": "cmd-1",
  "request_id": "req-1",
  "timestamp_ns": null,
  "vertical": "legal"
}
```

- `request_id` and `timestamp_ns` are optional.
- `timestamp_ns: null` (or omitted) means "derive it deterministically".
- `vertical` is optional. When present **and** `BLACKSTAR_LOCAL_MODEL_MANIFEST`
  is configured, the request is routed to the vertical-specific inference
  policy. Otherwise it falls back to the deterministic in-process policy.

#### Response contract

```json
{
  "status": "ok",
  "data": {
    "http_status": 200,
    "outbox_ids": ["..."],
    "result": {
      "organization_id": "org_1",
      "case_id": "case_1",
      "version_id": "...",
      "version_number": 1,
      "engine_version": "engine_vA",
      "policy_version": "policy_v1",
      "data": { "...": "canonical IR snapshot" }
    }
  }
}
```

`outbox_ids` is `null` on an idempotent replay. That distinction is meaningful
and is preserved verbatim rather than normalised away.

#### Error contract

Every failure returns `{"detail": {"code": ..., "message": ...}}`. The `code`
is a `StableErrorCode` value, so clients branch on `code`, never on prose.

| Situation | `code` | HTTP status |
| --- | --- | --- |
| Malformed / missing request field | `VALIDATION_FAILED` | `422` |
| Core validation failure | `VALIDATION_FAILED` | `422` |
| Actor not permitted | `UNAUTHORIZED` | `401` |
| Case already generating / versioned / archived | `FORBIDDEN_STATE_TRANSITION` | `409` |
| Rate limited | `RATE_LIMITED` | `429` |
| Engine crashed | `ENGINE_FAILED` | `502` |
| Durable T2 commit failed | `STORAGE_COMMIT_FAILED` | `503` |
| Anything unexpected | `INTERNAL_ERROR` | `500` |

Note the deliberate asymmetry: an **engine** failure is a typed
`SemanticsError(ENGINE_FAILED)` raised by the executor, while a **persistence**
failure propagates the storage exception unchanged. Both fail closed; neither
produces a success response.

---

## 3. Verification

| Test file | What it pins |
| --- | --- |
| `tests/test_semantics_backbone.py` | Executor lifecycle, idempotency, forbidden transitions, CBI-0 failures, task-contract payloads. |
| `tests/test_dossier_generate_service.py` | Service-level idempotency and T2 commit failure. |
| `tests/test_dossier_service_failure_semantics.py` | Forbidden transitions, typed engine failure, authz failure, commit-after-success ordering, deterministic timestamp derivation, envelope mapping. |
| `tests/test_dossiers_vertical_routing.py` | Vertical selection / fallback logic. |
| `tests/interfaces/http/test_dossiers.py` | End-to-end smoke test for the live route. |
| `tests/interfaces/http/test_dossiers_error_mapping.py` | 200 / 422 / 409 / 502 over real HTTP, plus fail-closed assertions. |
| `tests/test_execution_contract_enforcement.py` | Architectural single-sourcing rules. |

Covered semantics:

- **Idempotency** — a repeated `input_fingerprint` returns the original
  `CommandResult`, does not call T2 again, and does not double-count usage.
- **Forbidden transitions** — rejected *before* any durable write.
- **Commit-after-success** — the T2 boundary is unreachable until
  deterministically valid artifacts exist; asserted by sampling the commit
  counter from inside the engine callback.
- **Fail-closed** — engine, authz and persistence failures leave no
  user-visible committed state.

Run:

```bash
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 pytest -q
```

---

## 4. Deliberately still missing

These are out of scope for the current surface and are **not** implemented:

- **Durable storage.** All adapters are in-process and in-memory. State is lost
  on restart, and the adapters are single-process only.
- **Real authorization.** `AllowAllAuthzProvider` permits every actor.
  There is no API-key parsing, no org-scoping, no tenancy isolation.
- **Single-flight locking per `(org_id, case_id)`.** Determinism is enforced by
  the state machine, not by a mutex. Two concurrent in-process requests that
  both observe `active` would both proceed. A real deployment needs either
  optimistic concurrency on the case row or an explicit lock.
- **Read endpoints.** There is no `GET /v1/dossiers/{id}`; generated versions
  are only reachable through the persistence port in-process.
- **PDF / DOCX export.** No rendering layer exists.
- **UI.** `web/lane_ops_console/` is unrelated to this surface.
- **Auth on the HTTP layer.** The route has no dependency that verifies a
  bearer token or API key. `IAuthzProvider` is the correct seam, but the wired
  implementation trusts the request body's `actor_id` verbatim.
- **Observability export.** Metrics and traces are not emitted by this surface.

### Known limitation: `case_id` in execution envelopes

`envelope_to_dossier_request()` reads `case_id` from the envelope when present
and otherwise falls back to `causality_id`. The fallback exists only for
envelopes written before `case_id` was a first-class field. Because case
identity and command identity are different things (one case accumulates many
generate commands), callers **must** send `case_id` explicitly.
