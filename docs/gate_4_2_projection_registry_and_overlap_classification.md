# Blackstar Integration Gate 4.2: Projection Registry and Overlap Classification (PRR-0)

Status: Draft for approval
Date: 2026-05-20
Depends on: Gate 4 Approved, Gate 4.1 Approved, Legal Agent v1 Approved, Agent Composition Law v0 (pending formalization)
Scope: Define a canonical, machine-verifiable registry of agent observation scopes over CanonicalSemanticIR so overlap legality becomes structurally enforceable before orchestration executes

## 0. Core Problem

Gate 4.1 formalized stable observable projection contracts for the kernel surface.
But Layer 1 agents still carry an unresolved observability risk: an agent can implicitly observe more
of CanonicalSemanticIR than orchestration believes it observes.

Without a machine-verifiable projection registry:

- agent observation scope remains an informal convention
- overlap between agents is discovered too late
- composition legality is not decidable before execution
- ACL-0 cannot be enforced structurally
- orchestration can become a hidden reinterpretation layer

PRR-0 seals that gap.

The purpose of PRR-0 is NOT to add reasoning logic.
Its purpose is:

1. make each agent projection explicit
2. make overlap structurally computable
3. classify overlap before execution
4. reject illegal overlap configurations at design-time or startup
5. preserve BIOK as structural substrate rather than observability arbiter

## 1. Purpose

PRR-0 converts the conceptual notion of agent projection:

pi_A(IR)

into a declared, canonical, versioned object that can be hashed, compared, and validated.

PRR-0 semantic freeze constraint:

- PRR-0 may define projection descriptors, registry rules, overlap computation, overlap classes,
  integrity checks, and orchestration-facing observability guarantees
- PRR-0 may not redefine CanonicalSemanticIR structure or BIOK validity rules
- PRR-0 may not redefine Gate 4 observable kernel semantics
- PRR-0 may not authorize agent output re-entry into BIOK
- PRR-0 may not create runtime heuristics for hidden field discovery

## 2. Must Have Requirements

### M1. Explicit Projection Declaration

Every Layer 1 agent MUST declare its observable CanonicalSemanticIR slice before execution.

No agent may compute its projection implicitly as an undeclared implementation detail.

Formal rule:

For every agent A admitted into orchestration:

pi_A exists iff ProjectionDescriptor(A, version) exists in the registry.

### M2. Canonical Projection Descriptor

Each agent version MUST register a projection descriptor with the following canonical fields:

```text
ProjectionDescriptor {
    agent_id: AgentID
    version: SemanticVersion
    scope: Set[IRField]
    constraints: Set[Constraint]
    sensitivity_level: SensitivityClass
}
```

The descriptor is a structural object, not documentation prose.

### M3. Canonical IR Field Addressing

Projection scope MUST be defined over canonical structural field addresses rather than raw storage
paths or implementation-specific JSON pointers.

Minimum IR field vocabulary:

```text
IRField ∈ {
    entity_type,
    relation,
    attribute,
    evidence_block,
    inference_node,
    metadata_block
}
```

This vocabulary may expand only by versioned registry evolution.

### M4. Immutable Projection Registry

The projection registry MUST be a global immutable mapping:

```text
pi_registry : AgentID × SemanticVersion → ProjectionDescriptor
```

Registry properties:

- append-only
- versioned
- hash-stable
- startup-validatable

### M5. Typed Overlap Computation

For any two agents A and B, overlap MUST be computed structurally as:

```text
Overlap(A, B) = pi_A.scope ∩ pi_B.scope
```

The result MUST be a typed intersection of IRField addresses.

### M6. Mandatory Overlap Classification

Overlap is not inherently invalid, but every non-empty overlap MUST be classified.

Allowed overlap classes:

```text
OverlapClass ∈ {
    DISJOINT,
    EQUIVALENT,
    DEPENDENT,
    INTERFERENCE_PRONE,
    CONFLICT_SENSITIVE
}
```

If overlap exists and no class is declared, the registry is invalid.

### M7. No Undeclared Overlap

Formal rule:

For all A,B:

If Overlap(A,B) != empty_set
then Classification(A,B) MUST exist in the registry.

Otherwise system startup MUST fail.

### M8. No Implicit Projection Drift

If an agent accesses any CanonicalSemanticIR field outside its declared scope, execution MUST fail
fast as a structural observability violation.

This is not advisory and may not degrade to logging.

### M9. Version Stability

For fixed AgentID and SemanticVersion, the descriptor MUST be immutable:

```text
AgentID + version -> fixed pi_A
```

Runtime mutation of scope, constraints, or sensitivity class is forbidden.

### M10. Orchestration Is Registry-Consumer Only

Layer 2 orchestration may use the registry for routing, grouping, scheduling, and arbitration policy
selection.

Layer 2 may not:

- mutate projection descriptors
- reinterpret declared overlap classes
- widen agent scope dynamically
- repair invalid registry state at runtime

## 3. Should Have Requirements

### S1. Precomputed Overlap Matrix

The system SHOULD maintain a precomputed immutable overlap matrix:

```text
M[A][B] = OverlapClass(pi_A, pi_B)
```

for the active registry version.

### S2. Descriptor Hash Commitment

Each projection descriptor SHOULD have a canonical digest:

```text
H(pi_A) = SHA256(canonical_descriptor_encoding)
```

The digest SHOULD be stored in a registry ledger or equivalent immutable metadata surface.

### S3. Drift Audit Metadata

Projection drift failures SHOULD report:

- agent_id
- declared_version
- declared_scope
- attempted_field_access
- registry_hash

### S4. Safe Parallelization Discovery

The registry SHOULD expose enough information for orchestration to group agents whose overlap class
is DISJOINT or otherwise declared safe for parallel execution.

## 4. Could Have Requirements

### C1. Static Analysis Harness

Agent implementations MAY be statically analyzed against their declared scope before deployment.

### C2. Scope Visualization

Tooling MAY generate an agent overlap graph from registry state for audit and design review.

## 5. Normative Data Model

### 5.1 Projection Descriptor

Normative structure:

```text
ProjectionDescriptor {
    agent_id: AgentID
    version: SemanticVersion
    scope: Set[IRField]
    constraints: Set[Constraint]
    sensitivity_level: SensitivityClass
}
```

Field semantics:

- `agent_id`: globally unique stable identifier for the agent
- `version`: version pin for the declared projection contract
- `scope`: exact set of CanonicalSemanticIR field classes the agent is allowed to observe
- `constraints`: additional structural restrictions such as read-only, evidence-only, or no-derived-output
- `sensitivity_level`: required handling class for the observed field set

### 5.2 IRField

IRField values are structural addresses over canonical semantic space, not storage locations.

This distinction is mandatory.
Projection legality is defined over semantic structure, not implementation layout.

### 5.3 Projection Registry

Normative registry model:

```text
pi_registry : AgentID × SemanticVersion → ProjectionDescriptor
```

The active registry state is valid iff all descriptors are internally valid and all pairwise overlap
classifications are complete and consistent.

## 6. Overlap Computation and Classification

### 6.1 Overlap Function

For two agent descriptors A and B:

```text
Overlap(A, B) = pi_A.scope ∩ pi_B.scope
```

Overlap returns a typed set of IRField values.

### 6.2 Overlap Classes

#### DISJOINT

Rule:

```text
|Overlap(A, B)| = 0
```

Meaning:

The agents share no observable IR fields.

#### EQUIVALENT

Meaning:

The agents observe semantically equivalent field surfaces that may differ in representation path or
implementation shape but are declared equivalent by the active projection contract set.

This class requires an explicit equivalence declaration.

#### DEPENDENT

Meaning:

One agent's scope is a strict subset of another's semantic observation domain:

```text
pi_A ⊂ pi_B
```

This does not imply execution ordering by itself.
It only records observability containment.

#### INTERFERENCE_PRONE

Meaning:

Overlap exists on fields whose interpretation is high-entropy, intermediate, or reasoning-adjacent,
such as:

- inference nodes
- partial evidence interpretations
- intermediate agent reasoning artifacts

This class warns that composition safety cannot be assumed even if no direct conflict is currently
observed.

#### CONFLICT_SENSITIVE

Meaning:

Overlap exists on decision-affecting semantic material, such as:

- conclusions
- classifications
- derived legal interpretations
- risk outputs

This class requires an explicit arbitration policy declaration under ACL-0 or successor law.

## 7. Validation Rules

### V1. No Undeclared Overlap

For all A,B:

```text
Overlap(A, B) != empty_set -> Classification(A, B) exists
```

Otherwise registry state is invalid.

### V2. No Out-of-Scope Access

If an agent attempts to access any field not in its declared scope, execution MUST fail with a
BIOK-adjacent observability violation.

BIOK remains responsible for field existence and schema validity.
PRR-0 is responsible for scope legality.

### V3. Descriptor Immutability

For fixed `agent_id` and `version`, descriptor content MUST be immutable.

### V4. Pairwise Classification Completeness

For every pair of admitted agents in the active registry version, the overlap class MUST be known.

### V5. Classification Consistency

Declared overlap classes MUST be consistent with the computed overlap set.

Examples:

- `DISJOINT` is invalid if computed overlap is non-empty
- `DEPENDENT` is invalid unless strict subset relation holds
- `CONFLICT_SENSITIVE` is invalid without an arbitration policy reference in the registry metadata

## 8. Integrity Model

### 8.1 Descriptor Hash Commitment

Each descriptor is canonically serialized and hashed:

```text
H(pi_A) = SHA256(structured_descriptor)
```

### 8.2 Registry Validity

Registry validity condition:

```text
RegistryValid iff
for all A,B in ActiveAgents:
    descriptors_valid(A,B)
    and overlap_classified(A,B)
    and classification_consistent(A,B)
```

### 8.3 Drift Detection

If runtime field access violates declared scope, the system MUST fail fast.
No soft downgrade, silent clipping, or post-hoc repair is allowed.

## 9. Layer Integration Boundaries

### 9.1 BIOK (Layer 0)

BIOK responsibilities:

- enforce CanonicalSemanticIR existence and schema correctness
- enforce structural semantic admissibility
- remain domain-agnostic

BIOK does not enforce projection scope legality.

### 9.2 Projection Registry (PRR-0)

Projection Registry responsibilities:

- define each agent view space over CanonicalSemanticIR
- classify overlap legality between agents
- make ACL-0 observability constraints machine-checkable

### 9.3 Agents (Layer 1)

Each agent MUST:

1. declare pi_A
2. operate only within pi_A
3. never access undeclared IR fields

### 9.4 Orchestration (Layer 2)

Orchestration may use PRR-0 for:

- safe parallel execution grouping
- conflict pre-detection
- arbitration policy selection

Orchestration may not create or repair projection semantics.

## 10. Forbidden Operations

The following are invalid by construction:

- implicit projection with no registry entry
- runtime projection expansion
- hidden IR field access outside declared scope
- dynamic overlap reinterpretation
- post-hoc conflict classification after execution starts

## 11. Design Consequence

PRR-0 transforms ACL-0 from a purely formal law into a structurally enforceable constraint system
over agent perception space.

Consequences:

- agents cannot silently observe more than declared
- overlap is known before execution
- unsafe composition becomes a startup or compile-time failure rather than a runtime surprise
- orchestration remains a governed consumer of projection semantics rather than an authority surface

## 12. Open Follow-On Work

PRR-0 does not resolve conflicts.
It only makes observability and overlap legality explicit.

The next missing formal layer is:

- Conflict Resolution Algebra

That layer must define how the system handles conflict without synthesizing new canonical truth,
including:

- arbitration lattice
- precedence partial orders
- non-synthesis resolution rules
- output admissibility after arbitration

## 13. Summary

PRR-0 defines a static semantic type system for observability boundaries across agents.

It converts agent perception from an informal implementation detail into a canonical structural
artifact that can be validated, hashed, compared, and enforced.

This preserves the current architecture line:

- BIOK defines what may structurally exist
- Layer 1 agents interpret valid canonical state
- Layer 2 orchestration consumes declared overlap semantics rather than inventing them
