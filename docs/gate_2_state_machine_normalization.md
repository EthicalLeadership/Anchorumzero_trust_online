# Blackstar Integration Gate 2: Trace-Constrained Execution Kernel (TCEK)

Status: Approved
Date: 2026-05-19
Depends on: Gate 1 Approved and Gate 1.1 Approved
Scope: Define execution correctness by trace validity while preserving Gate 1.1 semantic locks

## 0. Core Principle

The system is defined by the validity of execution traces, not by state transitions.

Formally:

System correctness = Valid(tau)

Everything else is supporting structure.

## 1. Purpose

This gate replaces state-machine-first reasoning with trace-validity-first reasoning.
It defines the canonical execution semantics for Blackstar without altering Gate 1.1 rules for execution identity, ordering, commit finality, idempotency, replay strictness, or outbox finality.

Gate 2 semantic freeze constraint:

- Gate 2 may define trace constraints, state labels, adjacency structure, terminal behavior, and policy-governed movement rules.
- Gate 2 may not redefine Gate 1.1 models for execution identity, ordering, commit finality, idempotency, replay strictness, or outbox finality.

## 2. State Space (S)

Finite and immutable:

S = {
INIT,
VALIDATE,
PLAN,
ROUTE,
EXECUTE,
VERIFY,
COMMIT,
ARCHIVE,
FAILED
}

Constraint:

- states are labels only
- no semantic meaning is defined at state declaration level
- no ordering is implied by state membership alone
- states are projection labels over traces, not execution drivers

## 3. Transition Relation (T)

A structural constraint graph:

T subseteq S x S

This relation defines only which adjacent steps are structurally allowed.

Normative inversion:

- T is a projection constraint over Valid(tau), not a generative primitive
- trace validity is not derived from T alone; T is one component within Valid(tau)

T does not define:

- execution correctness
- completeness
- determinism

It is only a syntactic adjacency constraint.

## 4. Execution Trace (tau)

An execution is a finite sequence:

tau = (s0, s1, ..., sn)
where for all i: (si, s(i+1)) is in T

This condition is necessary but not sufficient for validity.

## 5. Failure State Semantics

FAILED is an absorbing terminal state.

Formally:

(s = FAILED) implies no outgoing transitions allowed in valid traces

Failure is defined as entry into FAILED terminating trace construction.

## 6. Terminal States

Two terminal conditions exist.

### 6.1 Success Terminal

ARCHIVE

### 6.2 Failure Terminal

FAILED

Constraint:

- once either terminal state is reached, execution ends

## 7. COMMIT and ARCHIVE Semantics

These are not transitions.
They are trace boundary conditions.

Boundary model selection for Gate 2:

- Gate 2 adopts the hybrid boundary model
- COMMIT and ARCHIVE remain state labels in S for trace representation
- COMMIT and ARCHIVE do not behave as ordinary execution-driving states
- their semantics are defined by boundary rules, not by state membership alone
- COMMIT is a logical barrier label within a trace, not an execution driver
- ARCHIVE is a terminal projection sink for successful traces, not an execution driver

### 7.1 COMMIT

A trace is allowed to enter COMMIT only if:

preconditions(COMMIT, tau) = true

COMMIT means all required invariants have been satisfied up to that point.
It does not mean completion.

### 7.2 ARCHIVE

ARCHIVE is the final closure of a valid successful trace.

A successful trace is valid only if:

last(tau) = ARCHIVE

## 8. Validity Function

This is the kernel definition:

Valid(tau) iff
  Structural(tau) and
  OrderConstraints(tau) and
  FailureRules(tau) and
  BoundaryRules(tau) and
  PolicyRules(tau)

### 8.1 Structural Validity

Structural(tau):
for all i in [0, n-1], (si, s(i+1)) is in T

Meaning:

- the trace must follow allowed adjacency

### 8.2 Order Constraints

Primary success path:

INIT -> VALIDATE -> PLAN -> ROUTE -> EXECUTE -> VERIFY -> COMMIT -> ARCHIVE

Constraint:

For success traces, tau must be a subsequence-preserving traversal of this ordering.

Meaning:

- order cannot be violated
- skipping forward is invalid
- backward jumps are invalid

Failure traces are exempt after entering FAILED.

### 8.3 Failure Rules

If FAILED is in tau, then for all j > i where si = FAILED:
sj = FAILED

Failure is absorbing.

### 8.4 Boundary Rules

COMMIT rule:

COMMIT in tau implies all required invariants are satisfied up to that point.

Additional constraints:

- no valid successful trace may skip COMMIT and enter ARCHIVE directly
- COMMIT may appear at most once in a valid trace

ARCHIVE rule:

ARCHIVE is the final state of tau in all successful traces.

Additional constraints:

- no state may follow ARCHIVE
- ARCHIVE may appear at most once in a valid trace

### 8.5 Policy Rules

Let P be the policy system:

P(tau_prefix) -> {ALLOW, QUARANTINE, FAIL}

Constraints:

- if P returns FAIL, tau must transition to FAILED
- if P returns QUARANTINE, execution halts before COMMIT or ARCHIVE
- policy evaluation must remain deterministic under Gate 1.1 constraints

## 9. Determinism Definition

Determinism is not primitive delta-based transition selection.

Determinism is:

for all tau1, tau2:
if initial conditions are identical and all inputs are identical,
then Valid(tau1) iff tau1 = tau2

Operational reading:

- exactly one valid trace may exist per fixed execution context

## 10. Derived Transition Function

If delta notation is retained, it is derived rather than primitive.

delta(si, context) = s(i+1) such that tau remains Valid

So delta is a projection of Valid(tau), not a kernel primitive.

No derived delta reconstruction principle:

- any reconstruction of state transitions or delta-like movement from traces must remain analytical only
- reconstructed transitions must not be used as a substitute for evaluating Valid(tau)
- no implementation or policy layer may treat reconstructed delta semantics as authoritative kernel truth

## 11. Structural Transition Set for Current Integration Wave

For the current generate_dossier integration wave, the canonical structural adjacency set is:

T_generate = {
(INIT, VALIDATE),
(VALIDATE, PLAN),
(PLAN, ROUTE),
(ROUTE, EXECUTE),
(EXECUTE, VERIFY),
(VERIFY, COMMIT),
(COMMIT, ARCHIVE),
(INIT, FAILED),
(VALIDATE, FAILED),
(PLAN, FAILED),
(ROUTE, FAILED),
(EXECUTE, FAILED),
(VERIFY, FAILED),
(COMMIT, FAILED)
}

Notes:

- FAILED is absorbing; no outgoing edges from FAILED are valid
- ARCHIVE is terminal; no outgoing edges from ARCHIVE are valid
- ROUTE is now explicit in the primary trace model

## 12. Case Lifecycle Projection

Case lifecycle states remain auxiliary business-state projections and are not the primary correctness model for Gate 2.

They may still be derived from valid traces for domain reporting, but system correctness is defined by Valid(tau), not by case-state transition tables.

## 13. Acceptance Obligations

Gate 2 is not complete without proof obligations for:

1. structural adjacency enforcement for T_generate
2. absorbing-terminal behavior of FAILED
3. terminal-success behavior of ARCHIVE
4. mandatory COMMIT-before-ARCHIVE boundary condition
5. rejection of traces with illegal ordering or backward jumps
6. deterministic uniqueness of valid trace per fixed execution context
7. deterministic policy-governed halt behavior for QUARANTINE and FAIL
8. replay audit failure when committed trace violates Valid(tau)

## 14. Supersession Note

The older Gate 2 FSM-style and transition-algebra drafts are superseded for normative use by this TCEK document.
They may be retained only as archival rationale.

## 15. Signoff Section

Requested approver decision for Gate 2:

- Approved as-is (2026-05-19)
