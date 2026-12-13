# Blackstar Integration Gate 3: Task Contract -> Trace Binding Specification

Status: Approved
Date: 2026-05-19
Depends on: Gate 1 Approved, Gate 1.1 Approved, Gate 2 Approved
Scope: Bind task contract inputs to trace validity constraints without reintroducing state-driven execution semantics

## 0. Core Principle

Task contracts do not drive execution by state transition selection.
Task contracts constrain which traces may satisfy Valid(tau).

Formally:

ContractValid(c, tau) iff
  ContractShape(c) and
  BindingRules(c, tau) and
  TraceCompatibility(c, tau)

A trace is admissible for a contract only when:

Admissible(c, tau) iff Valid(tau) and ContractValid(c, tau)

## 1. Purpose

This gate defines how an input task contract binds to the Gate 2 Trace-Constrained Execution Kernel.
It does not redefine execution identity, ordering, commit finality, replay strictness, outbox finality, or trace-validity semantics.

Gate 4 dependency note:

- Gate 4 will harden segmentation, mapping directionality, binding-layer normalization, and policy timing semantics without changing Gate 3's contract-to-trace binding principle.

Gate 3 semantic freeze constraint:

- Gate 3 may bind contract fields to validity constraints, policy checkpoints, routing permissions, and output obligations
- Gate 3 may not reintroduce delta semantics or state-machine-first execution logic
- Gate 3 may not treat state labels as execution drivers

## 2. Canonical Task Contract Shape

A task contract c contains the following fields:

- task_id
- intent
- constraints
- inputs
- allowed_tools
- policy_level
- expected_outputs
- replayable

These fields are interpreted only through binding rules.
No field may directly select the next state label.

## 3. Contract Shape Validity

ContractShape(c) is true iff:

1. task_id is present and immutable for the contract instance
2. intent is present and belongs to the declared command family
3. constraints is a finite declared set
4. inputs is canonicalizable
5. allowed_tools is finite and explicit
6. policy_level is declared
7. expected_outputs is finite and explicit
8. replayable is boolean and must be true for deterministic kernel execution in this wave

If ContractShape(c) is false, no admissible trace exists.

## 4. Binding Rule Families

BindingRules(c, tau) is decomposed into:

- IntentBinding(c, tau)
- ConstraintBinding(c, tau)
- ToolBinding(c, tau)
- PolicyBinding(c, tau)
- OutputBinding(c, tau)
- ReplayBinding(c, tau)

Each family constrains Valid(tau) but does not replace it.

## 5. Intent Binding

IntentBinding(c, tau) requires that the contract intent selects the permitted trace family, not the next state.

Example for current wave:

- intent = generate_dossier constrains tau to the generate trace family governed by Gate 2
- intent does not directly compute ROUTE, EXECUTE, VERIFY, COMMIT, or ARCHIVE transitions

Constraint:

- intent determines admissible trace class
- intent does not define delta

## 6. Constraint Binding

ConstraintBinding(c, tau) maps contract constraints into admissibility rules over tau.

Examples:

- deterministic implies tau must satisfy Gate 1.1 identity and replay rules
- fail_closed implies tau may not admit success if commit finality is unsatisfied
- idempotent implies tau must bind to an execution_id with binary idempotency semantics

Constraint binding is monotone:

- adding constraints may shrink the admissible trace set
- adding constraints may never expand trace admissibility beyond Valid(tau)

## 7. Tool Binding

ToolBinding(c, tau) constrains ROUTE and EXECUTE segments by allowed tool set.

Rules:

- if a tool is not listed in allowed_tools, tau may not include a route or execution action requiring that tool
- tool denial invalidates the trace before COMMIT
- tool selection is a policy-constrained admissibility check, not a state-transition generator

## 8. Policy Binding

PolicyBinding(c, tau) binds contract policy_level and policy context to Gate 2 PolicyRules.

Let P(c, tau_prefix) -> {ALLOW, QUARANTINE, FAIL}

Rules:

- ALLOW permits continued trace evaluation
- QUARANTINE prevents tau from reaching COMMIT or ARCHIVE
- FAIL forces tau into FAILED under Gate 2 failure rules

Constraints:

- policy evaluation must be deterministic for fixed contract and fixed prefix context
- policy output shapes admissibility of tau; it does not generate delta

## 9. Output Binding

OutputBinding(c, tau) requires that expected_outputs align with the successful trace boundary.

Rules:

- a successful admissible trace must satisfy the expected output obligations by COMMIT and ARCHIVE boundaries
- if expected_outputs cannot be satisfied, tau is inadmissible as a successful trace
- partial output satisfaction cannot convert an inadmissible trace into an admissible one

## 10. Replay Binding

ReplayBinding(c, tau) requires that replayable contracts remain compatible with Gate 1.1 replay strictness.

Rules:

- if replayable is false, the contract is invalid for the deterministic kernel in this wave
- if replayable is true, admissible traces must preserve strict replay equivalence
- no contract field may weaken strict replay into normalization-authoritative replay

## 11. Contract-to-Trace Determinism

For fixed contract c and fixed execution context x:

there exists at most one admissible successful trace tau
such that Admissible(c, tau, x)

Operational reading:

- contracts narrow admissible traces to one deterministic kernel-valid trace or to no valid trace
- contracts must not permit competing valid traces for the same fixed context

## 12. Quarantine and Fail Semantics

Quarantine and fail are trace outcomes, not external annotations.

Rules:

- QUARANTINE yields halted non-success traces before COMMIT and ARCHIVE
- FAIL yields traces that enter FAILED and remain there
- neither outcome may be reinterpreted as successful completion by projection logic

## 13. Anti-Regression Constraints

The following are forbidden in Gate 3:

1. reconstructing delta from contract fields and treating it as authoritative
2. using state labels as contract execution drivers
3. treating tool routing as a hidden state machine
4. letting policy outputs bypass Valid(tau)
5. binding expected_outputs directly to success without boundary satisfaction
6. weakening Gate 1.1 strict replay through contract-local interpretation

## 14. Acceptance Obligations

Gate 3 is not complete without proof obligations for:

1. contract shape validation rejects malformed contracts before trace evaluation
2. intent binding constrains trace family without defining delta
3. constraint binding monotonically shrinks admissible trace sets
4. tool binding rejects traces requiring tools outside allowed_tools
5. policy binding deterministically produces ALLOW, QUARANTINE, or FAIL outcomes
6. expected_outputs are satisfied only at successful boundary conditions
7. replayable contracts preserve strict replay compatibility
8. no fixed contract/context pair admits more than one valid successful trace
9. no derived delta reconstruction becomes authoritative

## 15. Open Decisions

1. Define the canonical serialization rule for inputs within ContractShape(c)
2. Define the trace-family registry keyed by intent
3. Define the policy context surface available to P(c, tau_prefix)
4. Define whether QUARANTINE is represented as a halted prefix or as a distinct projected outcome record

## 16. Signoff Section

Requested approver decision for Gate 3:

- Approved as-is (2026-05-19)
