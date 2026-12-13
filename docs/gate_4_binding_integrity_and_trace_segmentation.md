# Blackstar Integration Gate 4: Observational Closure Kernel (OCK)

Status: Approved (2026-05-19)
Date: 2026-05-19
Depends on: Gate 1 Approved, Gate 1.1 Approved, Gate 2 Approved, Gate 3 Approved
Scope: Replace equivalence-based and trace-identity-based reasoning with observational projection semantics to make FSM reconstruction impossible from system observables

## 0. Core Principle

The system does not operate on histories or equivalence classes.
The system operates on observable projections only.

Primitive object:

O(h) = (piE(h), piC(h), piP(h))

Where:

- piE is the execution observable
- piC is the case observable
- piP is the policy observable

The system never sees h directly.
The system sees only O(h).

Kernel invariant:

For all admissible transformations T:

O(T(h)) = O(h)

This is the only invariant that matters.
No equivalence class.
No normalization.
No quotient construction.

## 1. Purpose

Gate 4 does not add execution capabilities.
Gate 4 eliminates the remaining ambiguity vectors identified in the Gate 3 audit by grounding all system semantics in observable projections rather than histories, traces, equivalence classes, or state identities.

Gate 4 semantic freeze constraint:

- Gate 4 may define observable projection rules, admissible transformation invariants, terminality stability conditions, and verification theorem obligations
- Gate 4 may not redefine Gate 1.1 identity/ordering/replay/commit semantics
- Gate 4 may not redefine Gate 2 Valid(tau) or state label demotions
- Gate 4 may not redefine Gate 3 contract binding families or admissibility formulation
- Gate 4 may not reintroduce state identity, canonical history selection, normalization layers, or quotient construction

## 2. Observable Projection Model

### 2.1 The Three Observables

For any hidden execution h, define the observable triple:

O(h) = (piE(h), piC(h), piP(h))

Where:

- piE(h): execution observable — the projection of execution-relevant behavior visible to the kernel
- piC(h): case observable — the projection of case-lifecycle behavior visible to domain reporting
- piP(h): policy observable — the projection of policy-evaluation behavior visible to policy engines

### 2.2 Observability Restriction

System semantics are defined only over O(h).

The system has no access to h and makes no commitments about h.

Constraints:

1. no kernel rule may reference h directly
2. no binding rule may reference h directly
3. no policy rule may reference h directly
4. all correctness conditions are stated in terms of O(h)

### 2.3 Observational Indistinguishability (meta-property only)

Define:

h1 indistinguishable-from h2 iff O(h1) = O(h2)

This relation is a meta-property only.
It is not used operationally.
It is not used to select representatives.
It is not used to construct quotient classes.
It is defined here only to make explicit that the system cannot distinguish h1 from h2 when their observables are equal.

## 3. Transformation Invariance Rule

A transformation T is admissible iff it:

1. preserves all observable projections: O(T(h)) = O(h)
2. introduces no new observable distinctions not already present in O(h)
3. does not depend on representative ordering over histories
4. does not require canonical reconstruction of hidden execution structure

This definition is exhaustive. A component that smuggles normalization logic into transformation selection while satisfying the invariant formula produces a transformation that is not admissible under this definition.

For any admissible transformation T:

O(T(h)) = O(h)

This is the primary kernel correctness condition for Gate 4.

Consequences:

1. internal realizations of the same contract (e.g. Option A vs Option B from earlier gate discussions) are not kernel-distinguishable if they produce equal observables
2. the system does not merge, collapse, or compare internal realizations
3. the system simply has no predicate that refers to their distinction
4. this is stronger than equivalence: the system is structurally incapable of expressing the distinction, not merely treating them as equal

## 4. Resolution of Option A and Option B

Option A and Option B from prior gates are now resolved under OCK.

Let T_A(h) and T_B(h) be the two internal realizations.

Under transformation invariance:

O(T_A(h)) = O(h)
O(T_B(h)) = O(h)

Therefore:

- T_A and T_B are not objects in the system
- they are indistinguishable transformations under the observable constraint
- no merge, collapse, or selection is required
- no normalization layer is required
- the system has no observable predicate that refers to their internal distinction

No implementation component may select, derive, or privilege a canonical representative history for semantic interpretation.

This closes the open decision without choosing A or B.

## 5. Terminality as Observational Stability

Terminality is not a state label.
Terminality is the stability of observables under admissible extension.

An admissible extension is any augmentation of hidden execution history that does not alter observable projections. This definition ties terminality directly to OCK-2: an extension is admissible only if it is itself an admissible transformation. Extensions that are append-only, concurrent, policy-delayed, replay-generated, or observationally silent are all governed by the same condition. An extension that would alter O(h) is not admissible and does not threaten observational stability.

Archive terminality:

ARCHIVE(h) is true iff O(h) is stable under all admissible extensions.

Meaning:

- no admissible transformation T applied after ARCHIVE changes O(h)
- if O(T(h)) != O(h) for some admissible T, then ARCHIVE has not been reached

Failed terminality:

FAILED(h) is true iff O(h) is stable under all admissible extensions and piE(h) signals absorbing failure.

Constraints:

1. terminality cannot be determined by state label alone
2. terminality is determined by observational stability alone
3. a state label of ARCHIVE or FAILED without observational stability is not a valid terminal condition

## 6. Policy Evaluation Under OCK

Policy evaluation is defined over piP(h) only.

P(c, piP(h_prefix)) -> {ALLOW, QUARANTINE, FAIL}

Constraints:

1. policy evaluation observes only c and piP(h_prefix)
2. piP(h_prefix) is derived from O(h_prefix), not from h_prefix directly
3. policy evaluation may not inspect any part of O(h) outside the declared prefix projection
4. identical c and identical piP(h_prefix) must yield identical policy outcomes

Policy observable invariant (representation-insensitivity):

piP(h) must be representation-insensitive: it must not expose hidden execution ordering beyond what is declared in the observable model, and must not vary across observationally indistinguishable histories.

Formally: if O(h1) = O(h2) then piP(h1) = piP(h2).

This invariant prevents policy timing from becoming a hidden witness to execution ordering and blocks policy evaluation from functioning as a covert FSM reconstruction channel.

Consequence:

- policy cannot reconstruct h
- policy cannot reconstruct hidden delta semantics
- policy cannot observe future execution labels outside the prefix projection
- policy timing cannot leak hidden execution ordering beyond declared observables

## 7. Binding Layer Correction Under OCK

The three binding layers from Gate 3 are preserved but re-grounded in observational terms.

### 7.1 Semantic Layer

SemanticBinding(c, h) operates over piE(h) and piC(h).

Constraint: semantic binding may not reference h or piP(h) directly.

### 7.2 Operational Layer

OperationalBinding(c, h) operates over piE(h) and piP(h).

Constraint: operational binding may not reference h directly or infer internal state from piC(h).

### 7.3 Verification Layer

VerificationBinding(c, h) operates over piE(h) at boundary conditions.

Constraint: verification binding may not reference h directly or retroactively alter admissibility of piC(h) projections.

### 7.4 Layer Soundness Condition

BindingLayerSound(c, h) is true iff:

1. each layer references only its declared observable components
2. no layer cross-references the hidden execution h
3. no layer uses observational indistinguishability as an operational construct
4. no layer elevates reconstructed delta reasoning into authoritative semantics

## 8. Anti-Regression Enforcement

The following are forbidden under Gate 4:

1. referencing h or internal execution history directly in any rule or predicate
2. constructing quotient classes or normalization representatives over h
3. using observational indistinguishability operationally rather than as a meta-property
4. defining terminality by state label rather than by observational stability
5. policy evaluation observing outside the declared prefix projection
6. any binding layer referencing hidden execution h or bypassing its declared observable scope
7. reconstructed delta reasoning being elevated to authoritative kernel truth

## 9. Minimal Verification Theorem Set

Gate 4 is not complete without the following proof obligations.

Theorem OCK-1 (Observability restriction):
All system correctness conditions can be stated and verified using only O(h) and its projections.

Theorem OCK-2 (Transformation invariance):
For any admissible transformation T, O(T(h)) = O(h).

Theorem OCK-3 (Option indistinguishability):
For any two admissible internal realizations R1 and R2 of the same contract, O(R1(h)) = O(R2(h)).

Theorem OCK-4 (Terminality as stability):
ARCHIVE(h) is true iff O(h) is stable under all admissible extensions.

Theorem OCK-5 (Policy prefix confinement):
P(c, piP(h_prefix)) is deterministic and depends only on c and piP(h_prefix).

Theorem OCK-6 (Layer soundness):
Each binding layer operates exclusively within its declared observable component set.

Theorem OCK-7 (FSM non-identifiability):
No FSM, delta function, or state-transition system reconstructed from observable projections may uniquely identify hidden execution structure. Observable projections do not expose sufficient information to identify, compare, or optimize against hidden execution realizations. This prohibition applies regardless of whether such a reconstruction is claimed to be non-authoritative: identifiability itself recreates hidden semantic coupling.

## 10. Open Decisions

1. Define the exact projection rules for piE, piC, and piP from kernel artifacts
2. Define whether piP(h_prefix) is materialized explicitly or derived on demand from event_seq and policy checkpoints
3. Define the canonical notation for layer composition in Gate 5 and beyond
4. Define whether observational stability is tested at commit boundary only or continuously

## 11. Signoff Section

Status: Approved and closed (2026-05-20)

Gate 4 is closed under observational semantics with no remaining canonicalization path.
Classification: representation-invariant observational constraint kernel over hidden execution space.

Verified closures:

- admissibility is not a loophole: constraints define transformation space before invariance applies
- canonical representative selection is structurally impossible: no semantic slot exists where a
  representative could be referenced
- extension semantics are properly aligned: extension = syntactic growth under invariant closure
- policy projection leakage is sealed: piP(h1) = piP(h2) whenever O(h1) = O(h2)

Residual risk flagged for Gate 5:

- admissibility must not accumulate state, introspect hidden structure, or evolve into a secondary FSM
