# Build Truth Map — Blackstar / AlphaStrong

> **Purpose:** File-by-file reality classification. Engineering reference only — not a design doc.  
> **Baseline:** 199 tests passing, 0 failures (`PYTHONPATH=src pytest -q`).  
> **Legend:** 🟢 REAL — fully implemented + tested. 🟡 HYBRID — structurally present, behaviorally incomplete. 🔴 CONCEPTUAL — interface exists, real adapter is fake/absent.

---

## 1. Source File Classification

### Domain Layer

| File | Status | Justification |
|------|--------|---------------|
| `domain/semantics/canonical_ir.py` | 🟢 REAL | Frozen dataclass lattice (`FactStatement`, `ClassificationStatement`, `EvidenceInterpretationStatement`, `HypothesisStatement`). 16 tests in `test_canonical_ir.py`. `ProhibitedLegalClaim` structurally absent by design. |
| `domain/semantics/ir_deserialization.py` | 🟢 REAL | `deserialize_to_canonical_ir()` enforces hard IR boundary. 13 tests in `test_semantics_boundary_enforcement.py` prove adversarial input rejection. |
| `domain/semantics/derivations.py` | 🟢 REAL | `derive_generate_artifacts()` deterministic kernel. Output is `DossierSnapshot + AuditEvent sequence`. Tested through `test_semantics_backbone.py`. |
| `domain/semantics/observability.py` | 🟢 REAL | `PI_O` (input fingerprint), `EQUIV_O` (structural equivalence), `ObservableEnvelope`. Tested in `test_semantics_observability_kernel.py` (9 tests). |
| `domain/semantics/projection_descriptor.py` | 🟢 REAL | CBI-0 domain vocabulary. `IRField`, `SensitivityClass`, `OverlapClass`, `ProjectionDescriptor`, `OverlapClassification`, `BindingAuditRecord`. 71 tests across `test_cbi_projection_binding.py`. |
| `domain/semantics/reasoning_guard.py` | 🟢 REAL | BIOK-plane claim gate. `assert_no_prohibited_legal_claim()`. 3 tests in `test_reasoning_guard.py`. |
| `domain/semantics/domain_adapters.py` | 🟡 HYBRID | IR → domain object adapters. Used by legal engine. No isolated tests; covered implicitly by `test_legal_agent_pipeline.py`. |
| `domain/legal_agent/legal_models.py` | 🟢 REAL | `LegalAnalysisOutput` terminal domain object. Tested throughout legal pipeline tests. |
| `domain/legal_agent/projection_registry.py` | 🟢 REAL | `LEGAL_AGENT_V1_DESCRIPTOR`, `StaticProjectionRegistry`. Single-agent scope. 15 tests in `test_cbi_projection_binding.py::TestLegalAgentV1Descriptor`, 16 in `::TestStaticProjectionRegistry`. |
| `domain/legal_agent/rule_registry.py` | 🟡 HYBRID | Rule lookup used by legal engine. No dedicated tests — covered by pipeline integration only. |
| `domain/semantics_models.py` | 🟡 HYBRID | Legacy shared models. Partially superseded by `canonical_ir.py`. Unclear boundary. Risk: semantic authority could re-enter here. |
| `domain/gearbox_config.py` | 🟢 REAL | Gearbox domain config. 9 tests in `test_gearbox.py`. |
| `domain/gearbox_policy.py` | 🟢 REAL | Policy dataclass. Tested via gearbox tests. |
| `domain/gearbox_state.py` | 🟢 REAL | Mutable gearbox state. Tested via gearbox tests. |
| `domain/provenance_model.py` | 🟡 HYBRID | Provenance data model. Declared but no provenance pipeline is active. |

### Interface Layer (Ports)

| File | Status | Justification |
|------|--------|---------------|
| `interface/constraint_binding_ports.py` | 🟢 REAL | 4 `runtime_checkable` Protocols + 3 error types. All protocols have concrete implementations. `isinstance` checks verified. |
| `interface/semantics_ports.py` | 🟢 REAL | `ISemanticExecutor`, `IReplayInterpreter`, transaction boundary protocols. Used by executor and replay. |
| `interface/orchestration_ports.py` | 🟢 REAL | `IAuthzProvider`, `ICaseStore`, `IIdempotencyStore`, `ITransactionalPersistence`. Real protocol shape; all implementations are in-memory only. |
| `interface/legal_agent_ports.py` | 🟡 HYBRID | `ILegalAgent` Protocol. One concrete impl (`LegalReasoningEngine`). No multi-agent surface exercised. |
| `interface/gearbox_port.py` | 🟢 REAL | `IGearboxPolicy`. Tested. |
| `interface/thermal_types.py` | 🟢 REAL | Thermal event types. Tested. |
| `interface/provenance_port.py` | 🔴 CONCEPTUAL | `IProvenanceSink` port. Only fake/no-op impl exists (`ZarcProvenanceSink` skeleton). |

### Application Layer

| File | Status | Justification |
|------|--------|---------------|
| `application/semantics_executor.py` | 🟢 REAL | `CorePlaneGenerateDossierExecutor`. CBI governance checkpoint wired after IR boundary. M2+M1+M4 enforced on every live execution. 7 tests in `test_semantics_backbone.py`. |
| `application/semantics_replay_interpreter.py` | 🟢 REAL | `CorePlaneReplayInterpreter`. CBI governance checkpoint wired. `governance_trace` field on `ReplayEquivalenceResult`. 2 tests in `test_semantics_backbone_replay.py`. |
| `application/cbi_0_orchestrated_executor.py` | 🟢 REAL | `enforce_cbi0_runtime_chain_for_legal_ir()` shared helper. `CBI0OrchestratedExecutor`. `infer_accessed_ir_fields_for_legal_agent_v1()`. 4 tests in `test_cbi_0_runtime_chain.py`. |
| `application/cbi_0_projection_access_monitor.py` | 🟢 REAL | Concrete M1. `ProjectionAccessMonitor`. `declare()` + `validate_access()`. Raises `ProjectionBindingError` on undeclared field access. |
| `application/cbi_0_projection_registry_validator.py` | 🟢 REAL | Concrete M2. `ProjectionRegistryValidator`. Validates descriptor completeness + pairwise overlap consistency. 10 tests in `test_cbi_0_enforcement.py`. |
| `application/cbi_0_composition_guard.py` | 🟢 REAL | Concrete M3. `CompositionGuard`. Fingerprint-based terminal state tracking. Re-entry raises `CompositionGuardError`. |
| `application/cbi_0_binding_audit_emitter.py` | 🟡 HYBRID | Concrete M4. `MemoryBindingAuditEmitter`. Emits `BindingAuditRecord`. **Gap:** `runtime_state_repr` is synthetic string — not extracted structural binding state. Functional for single-agent; not sufficient for compliance audit in production. |
| `application/legal_reasoning_engine.py` | 🟢 REAL | `LegalReasoningEngine.analyze(ir, case_id)` → `LegalAnalysisOutput`. Canonical IR → terminal domain object. 23 tests in `test_legal_agent_pipeline.py`. |
| `application/dossier_generate_service.py` | 🟡 HYBRID | `DossierGenerateService`. Orchestrates authz + idempotency + executor. 2 tests in `test_dossier_generate_service.py`. No HTTP surface, no real persistence. |
| `application/in_memory_dossier_adapters.py` | 🔴 CONCEPTUAL | `InMemoryCaseStore`, `InMemoryIdempotencyStore`, `InMemoryTransactionalPersistence`, `AllowAllAuthzProvider`. All implementations are test-only fakes. **Zero production use.** |
| `application/gearbox_evaluate_policy_adapter.py` | 🟢 REAL | Adapter between gearbox and policy domain. Tested. |
| `application/thermal_governor_service.py` | 🟢 REAL | Thermal governor service. 1 test. |

### Kernel, Infrastructure, Bus, Cortex

| File | Status | Justification |
|------|--------|---------------|
| `kernel/dfih_bridge.py` | 🟡 HYBRID | DFIH integration bridge. Structural — no runtime DFIH connection. |
| `kernel/provenance.py` | 🟡 HYBRID | Provenance kernel. Provenance events emitted by derivations; no durable sink active. |
| `infrastructure/zarc_provenance_sink.py` | 🔴 CONCEPTUAL | ZARC sink. Skeleton — no real ZARC target. |
| `governance/anchorum_bridge.py` | 🔴 CONCEPTUAL | Anchorum governance bridge. No active connection. |
| `governance/dag_signer.py` | 🔴 CONCEPTUAL | DAG signing. Not wired into any live execution path. |
| `governance/litigation_hold.py` | 🔴 CONCEPTUAL | Litigation hold. Interface only. |
| `bus/nats_broker.py` | 🔴 CONCEPTUAL | NATS integration. 2 tests are structural smoke tests only — no live broker connection. |
| `cortex/pulse_adapter.py` | 🔴 CONCEPTUAL | Pulse adapter. 2 structural tests. No live cortex connection. |
| `shared/canonical.py` | 🟢 REAL | Shared canonical utilities. Used by multiple layers. |
| `shared/stable_ids.py` | 🟢 REAL | Deterministic ID generation. Used throughout derivations. |

---

## 2. Gate-to-Test Proof Map

Each enforcement gate must be traceable to specific tests that would fail if the gate regressed.

### Gate 5 — BIOK (Behavioral Invariance of Observable Kernel)

| Claim | Proved By |
|-------|-----------|
| Observable envelope is structurally correct | `test_semantics_observability_kernel.py` (9 tests) |
| `PI_O` fingerprint changes when input changes | `test_semantics_observability_kernel.py::test_pi_o_changes_on_input_mutation` |
| `EQUIV_O` passes on identical execution | `test_semantics_observability_kernel.py::test_equiv_o_passes_on_identical_execution` |
| Executor emits `BIOK_GATE_PASSED` audit event | `test_semantics_executor_observability_guard.py` (1 test) |
| `reasoning_guard` blocks prohibited legal claims | `test_reasoning_guard.py` (3 tests) |
| BIOK integration with legal agent IR | `test_legal_agent_biok_integration.py` (17 tests) |

### PRR-0 — Projection Registry Overlap (Gate 4.2)

| Claim | Proved By |
|-------|-----------|
| `ProjectionDescriptor` canonical hash is stable | `test_cbi_projection_binding.py::TestProjectionDescriptor` (8 tests) |
| `OverlapClassification` rejects CONFLICT_SENSITIVE without arbitration ref | `test_cbi_projection_binding.py::TestOverlapClassification` (4 tests) |
| `StaticProjectionRegistry` validates pairwise overlap | `test_cbi_projection_binding.py::TestStaticProjectionRegistry` (16 tests) |
| Legal Agent v1 scope matches field access pattern | `test_cbi_projection_binding.py::TestLegalAgentV1Descriptor` (15 tests) |

### CBI-0 — Constraint Binding Interface (Gate 4.3)

| Hook | Claim | Proved By |
|------|-------|-----------|
| M1 | `ProjectionAccessMonitor` raises on undeclared field access | `test_cbi_0_enforcement.py` (10 tests), `test_cbi_projection_binding.py::TestProjectionBindingError` (3 tests) |
| M2 | Empty descriptor set → `RegistryValidationError` on live execution | `test_semantics_backbone.py::test_executor_fails_when_cbi_projection_descriptor_missing` |
| M2 | Empty descriptor set → replay failure with CBI-0 message | `test_semantics_backbone_replay.py::test_replay_interpreter_fails_when_cbi_registry_descriptor_missing` |
| M2 | `ProjectionRegistryValidator` validates descriptor completeness | `test_cbi_0_enforcement.py` (10 tests) |
| M3 | `CompositionGuard` blocks re-entry on same output fingerprint | `test_cbi_projection_binding.py::TestCompositionGuardSemantics` (4 tests) |
| M3 | `CompositionGuardError` is raised correctly | `test_cbi_projection_binding.py::TestCompositionGuardError` (3 tests) |
| M4 | `enforce_cbi0_runtime_chain_for_legal_ir` emits `BindingAuditRecord` with `binding_hook_id="M4"` | `test_cbi_0_runtime_chain.py::test_enforce_cbi0_runtime_chain_for_legal_ir_emits_m4_record` |
| M4 | Missing descriptor at M2 hard-fails before reaching M4 | `test_cbi_0_runtime_chain.py::test_cbi_0_runtime_chain_rejects_missing_descriptor_at_m2` |

### Replay Determinism

| Claim | Proved By |
|-------|-----------|
| Replay produces `ok=True` on identical command | `test_semantics_backbone_replay.py::test_replay_interpreter_passes_on_identical_execution` |
| Replay `governance_trace` is `("M2", "M1", "M4", "SWEEP")` | `test_semantics_backbone_replay.py` (assertion on `governance_trace`) |
| Replay fails with `CBI-0 replay governance validation failed` when registry empty | `test_semantics_backbone_replay.py::test_replay_interpreter_fails_when_cbi_registry_descriptor_missing` |

### IR Boundary

| Claim | Proved By |
|-------|-----------|
| Adversarial/malformed input rejected before IR construction | `test_semantics_boundary_enforcement.py` (13 tests) |
| IR structure immutable after construction | `test_legal_agent_biok_integration.py::TestIRImmutability` (4 tests) |
| IR deserialization produces typed statement lattice | `test_canonical_ir.py` (16 tests) |

### Architecture Enforcement

| Claim | Proved By |
|-------|-----------|
| No cross-layer import violations | `test_arch_enforcement.py` (4 tests) |
| Contract shape assertions | `test_task_contract.py` (2 tests) |

---

## 3. Phase Gap Analysis

What minimal code is missing per phase before that phase is closed. **Do not start a later phase until the prior phase is closed.**

### Phase 1 — Single-Entrypoint Constitutionalization (CURRENT)

**What's done:** CBI-0 M1/M2/M3/M4 wired into live executor and replay interpreter. Missing-descriptor tests pass.

**What's missing (to close Phase 1):**

1. **Single-entrypoint bypass prevention.** `LegalReasoningEngine.analyze()` can be called directly from any code path outside the governed chain. No runtime enforcement prevents this. Required: either a sentinel that errors when called outside `CBI0OrchestratedExecutor`, or a test that proves no production code calls `legal_reasoning_engine.analyze()` directly. Target file: `tests/test_no_ungoverned_execution_path.py`.

2. **M3 full routing guard.** The current `CompositionGuard` blocks re-entry on the same terminal output object but does not guard routing boundaries (i.e., it cannot prevent `LegalAnalysisOutput` from being passed back into the IR construction path). Required: `CompositionGuard.assert_no_implicit_ir_synthesis()` must be invoked at the orchestration boundary with real type-name assertions. Currently it's wired in `CBI0OrchestratedExecutor` but not in `semantics_executor.py`.

3. **M4 real runtime state extraction.** `MemoryBindingAuditEmitter.emit_equivalence_sweep()` computes `runtime_state_repr` as a synthetic string. For governance audit, this must reflect actual binding state (declared scopes, field access log, overlap classification hash). Required: extract real state from `ProjectionAccessMonitor._declared` at sweep time.

### Phase 2 — Durable Persistence

**What's done:** Nothing. `InMemoryTransactionalPersistence` is a test fake.

**What's missing:**

- Real `ITransactionalPersistence` implementation backed by a durable store.
- `InMemoryIdempotencyStore` replacement.
- `InMemoryCaseStore` replacement.
- Do NOT begin HTTP work until this is real — without durable persistence, HTTP endpoints have no commit semantics.

### Phase 3 — HTTP API Surface

**What's done:** Nothing. No HTTP router exists.

**What's missing:**

- HTTP router wiring `DossierGenerateService` to an HTTP endpoint.
- Request deserialization → `GenerateDossierCommand` mapping.
- Response serialization from `GenerateDossierEngineResult`.
- Do NOT begin this phase until Phase 2 persistence is proven.

### Phase 4 — External Observability

**What's done:** `ObservableEnvelope`, `PI_O`, `EQUIV_O` are real. No export surface exists.

**What's missing:**

- Read-only projection surface exposing `ObservableEnvelope` to external consumers.
- Metric emission for governance trace (`M2/M1/M4/SWEEP`).
- `MemoryBindingAuditEmitter` replacement with a durable emitter.

### Phase 5 — CI Constitution

**What's done:** Tests run locally. No CI enforcement exists.

**What's missing:**

- CI pipeline that runs `PYTHONPATH=src pytest -q` and fails on any regression.
- Arch enforcement test (`test_arch_enforcement.py`) must run in CI as a hard gate.
- CBI-0 governance tests must run as a required check — no merge if `test_cbi_0_runtime_chain.py` fails.

---

## 4. Anti-Build List

> Do NOT build these. They are either premature, architecturally unsafe, or would create unverifiable surface.

| Item | Why Not Yet |
|------|-------------|
| **ACL-0 multi-agent composition law** | Single-agent governance (Phase 1) is not fully closed. Adding a second agent before the single-entrypoint bypass is eliminated creates ungoverned composition paths. |
| **New agent types** | `LegalReasoningEngine` is the only agent with a `ProjectionDescriptor`. Any new agent type must have its descriptor registered in `StaticProjectionRegistry` and validated by M2 before it runs. Do not create an agent type that lacks a descriptor. |
| **HTTP endpoints before persistence is real** | HTTP commits are meaningless without durable `ITransactionalPersistence`. Any HTTP endpoint built now will silently lose state on process restart. |
| **`semantics_models.py` extension** | This file is a legacy boundary risk. If extended, semantic authority re-enters outside the `canonical_ir.py` lattice. Freeze it or delete it — do not add new types here. |
| **UI / dashboard surface** | No observable API exists yet. Building a UI now creates pressure to expose internal state via non-governed paths. |
| **ZARC / Anchorum / DAG signing wiring** | Infrastructure adapters exist as stubs. Wiring them before the core governance chain is closed creates bypass paths — infrastructure layers that start interpreting meaning (not just passing kernel decisions) break determinism silently. |
| **NATS broker in production paths** | NATS broker tests are structural smoke tests. Wiring NATS into the live executor before persistence is real means outbox entries can be emitted but never committed — split-brain risk. |
| **`dag_signer.py` activation** | DAG signing requires a stable, deterministic output structure. The `DossierSnapshot` shape is still evolving. Sign only after the output schema is frozen. |
| **Litigation hold wiring** | Litigation hold requires a real case store with durable retention semantics. Do not wire until Phase 2 is closed. |

---

## 5. Risk Register

| Risk | Location | Severity | Mitigation |
|------|----------|----------|------------|
| `LegalReasoningEngine.analyze()` callable outside governed chain | `application/legal_reasoning_engine.py` | HIGH | Add sentinel or architectural test proving no ungoverned call path. |
| `semantics_models.py` is a semantic authority leak vector | `domain/semantics_models.py` | HIGH | Freeze file — no new types. All new IR types go in `canonical_ir.py`. |
| `MemoryBindingAuditEmitter` runtime state is synthetic | `application/cbi_0_binding_audit_emitter.py` | MEDIUM | Replace before Phase 4. Current audit records are not compliance-sufficient. |
| All persistence is in-memory (lost on restart) | `application/in_memory_dossier_adapters.py` | HIGH | Phase 2 blocker. Do not expose via HTTP until resolved. |
| `domain_adapters.py` has no isolated tests | `domain/semantics/domain_adapters.py` | MEDIUM | Add isolated tests for adapter correctness before adding new adapters. |
| `rule_registry.py` has no isolated tests | `domain/legal_agent/rule_registry.py` | MEDIUM | Rule changes can silently break `LegalAnalysisOutput` without failing any test. |
