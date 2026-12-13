# BlackstarOS Two-Plane Architecture Spec (Deterministic Core + Projection Extensions)

## Purpose
Prevent “distributed/AI infrastructure creep” from entering the system of record.  
All replay correctness, causality, and provenance determinism must be owned exclusively by the **Deterministic Execution Kernel (Core Plane)**. Any future FastAPI/Redis/Ray/FAISS integration must live strictly in the **Projection/Ingress Plane** and must never influence state transitions.

---

## Plane 1 — Deterministic Execution Kernel (Core Plane)

### Definition
The Core Plane is the authoritative system-of-record. It owns:
- gear/policy decisions (pure domain logic)
- orchestration invariants (application orchestration)
- event/provenance emission semantics
- deterministic canonicalization + signing + hash-chain rules
- replayable logical time semantics

### Non-negotiable rules
1. **No projection components may be imported by Core Plane**
   - `domain/*`, `application/*`, and `shared/*` must not import:
     - FastAPI
     - Redis
     - Ray
     - FAISS
2. **Domain must be pure**
   - No filesystem/network calls
   - No nondeterministic time unless injected at ports boundary
3. **Provenance determinism is canonical**
   - Single source of truth for canonical JSON + hashing exists in `shared/*`
   - `.zarc` structure/order is stable and verification is deterministic

### Enforced by CI (example)
- Import-graph tests:
  - `domain/*` forbidden imports
  - `application/*` forbidden imports
- Purity tests:
  - no filesystem/network heuristics in `domain/*`
- Canonicalization single-source test:
  - only `shared/canonical.py` defines canonical functions

---

## Plane 2 — Projection/Ingress Extensions (Non-authoritative Plane)

### Definition
This plane provides:
- command ingress (FastAPI)
- caches and derived state projection (Redis)
- parallel execution for *computations that do not affect authoritative ordering* (Ray)
- search/indexing over derived read models (FAISS)

### Hard invariant (critical)
> **NONE of FastAPI/Redis/Ray/FAISS is allowed to influence execution truth.**  
> They may only:
- read data derived from Core Plane outputs
- publish commands that Core Plane consumes
- cache or index Core Plane outcomes

### Allowed direction of dependencies
- Projection/Ingress Plane may depend on:
  - Core Plane interfaces (ports)
  - shared schemas for event/provenance payloads
- Core Plane must never depend on projection implementations.

### Mapping table (if/when expanded)
| Component | Lives in | Allowed role | Forbidden role |
|---|---|---|---|
| FastAPI | Interface + projection/integration | Convert HTTP → Core commands; expose status/health; forward commands | Any logic that decides authoritative state transitions |
| Redis | Infrastructure/projection | Cache derived projections; transient coordination | Influencing ordering, dedupe truth, or replay sequence |
| Ray | Application/projection (optional) | Parallelize pure computations on already-determined inputs | Becoming the authority for causal ordering or state transitions |
| FAISS | Projection/search | Index derived embeddings from Core outputs | Affecting policy decisions or event selection rules |

---

## Execution Truth Boundary (Causality Contract)

### Authority
Only events emitted by the Core Plane are authoritative.

### Derived state
All distributed caches/search indexes are **derived** from:
- `.zarc` entries
- verified replay results
- deterministic application-level events

### Replay contract
- Replay uses Core Plane semantics only
- Projection Plane may lag behind (eventual consistency)
- Replay correctness must not depend on projection availability

---

## CI Guardrail Checklist (recommended)
Add/maintain enforcement tests that:
1. Assert Core Plane import graph does not include FastAPI/Redis/Ray/FAISS modules.
2. Assert Domain purity (no file/network/open).
3. Assert canonicalization single source of truth.
4. Assert ports are used between planes:
   - Core plane publishes events to `IProvenanceSink`
   - Projection plane consumes events from projections/read models (not vice versa)

---

## Current Repo Alignment
This repository currently implements a deterministic single-node governance kernel with:
- domain/application/infrastructure separation via enforced CI tests
- deterministic provenance `.zarc` chain with shared canonicalization
- strict bridge parsing semantics to avoid hidden policy inference

This doc defines the invariant needed to safely expand into FastAPI/Redis/Ray/FAISS **without breaking replay correctness**.
