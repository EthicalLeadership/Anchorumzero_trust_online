# Blackstar Integration Gate 2A: Formal State Transition Algebra

Status: Superseded for normative use
Date: 2026-05-19
Depends on: Gate 1 Approved and Gate 1.1 Approved
Scope: Archived rationale document retained after Gate 2 TCEK replacement

## 1. Purpose

This document is retained as archival rationale only.
It is no longer the authoritative Gate 2 specification.
The authoritative Gate 2 source is docs/gate_2_state_machine_normalization.md.

## 3. Algebraic Domains

Case state set C:
C = {created, active, generating, versioned, archived}

Execution state set E:
E = {INIT, VALIDATE, PLAN, EXECUTE, VERIFY, COMMIT, ARCHIVE}

## 4. Transition Relations

Case transition relation Rc (allowed):
Rc = {
(created, active),
(active, generating),
(generating, versioned),
(versioned, active),
(active, archived),
(versioned, archived)
}

Execution transition relation Re for generate command:
Re_generate = {
(INIT, VALIDATE),
(VALIDATE, PLAN),
(PLAN, EXECUTE),
(EXECUTE, VERIFY),
(VERIFY, COMMIT)
}

## 4. Legality Predicate

For any transition pair (x, y):

- legal_case(x, y) is true iff (x, y) is in Rc
- legal_exec_generate(x, y) is true iff (x, y) is in Re_generate

Forbidden transitions are the complement of these relations over their domains.

## 5. Command Movement Contract

For command generate_dossier:

1. Execution path must start at INIT.
2. Execution path must end at COMMIT.
3. Every adjacent pair in the path must satisfy legal_exec_generate.
4. Any deviation is rejected with FORBIDDEN_STATE_TRANSITION or VALIDATION_FAILED, per validation stage.

## 6. Case Transition Script Options

Option A (preferred):
Case movement script S_A = [active, generating, versioned, active]

Option B:
Case terminal script S_B = [active, active]
with mandatory deterministic metadata proving conceptual generated/versioned phases.

Gate 2 requires selecting exactly one option and versioning the selected script.

## 7. Terminal and Absorbing Behavior

Absorbing terminal constraint:
archived is terminal for command generate_dossier in this wave.

Formally:
for all s in C, (archived, s) is not in Rc.

## 8. Rejection Algebra

Rejection condition Rj is true when any of the following holds:

1. current case state does not permit script start
2. execution path contains an illegal adjacent pair
3. execution path missing required start or end markers

If Rj is true, durable mutation is forbidden.

## 9. Replay Compatibility Constraint

Given committed trace T for generate_dossier:

- projection of case-state transitions from T must satisfy selected case script version
- projection of execution-state transitions from T must satisfy Re_generate
- any violation is a replay audit failure

## 10. Test Obligations

1. Prove Rc accepts exactly its declared pairs.
2. Prove Re_generate accepts exactly its declared pairs.
3. Prove archived behaves as absorbing terminal for generate_dossier.
4. Prove invalid execution paths reject pre-commit.
5. Prove replay checks fail when illegal transition pairs are injected.
6. Prove selected case script option is versioned and enforced.

## 11. Open Decisions

1. Select case script option:

- A (preferred)
- B (metadata-constrained)

1. Choose persistence expression for intermediate case movement:

- event-only
- case-store updates plus events

1. Confirm ARCHIVE remains reserved outside generate execution path in this wave.

## 12. Archive Note

This document is superseded for normative use by the Trace-Constrained Execution Kernel specification.
It should not be used as the primary source for implementation or verification decisions.
