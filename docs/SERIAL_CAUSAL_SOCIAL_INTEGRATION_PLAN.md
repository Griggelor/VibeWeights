# dev163 planning — causal serial social integration

Status: design proposal, NOT implemented. Prerequisite: merge dev161 and dev162 in order after technical gates and combined main CPU regression. Retain all negative scientific gates.

## Motivation
The dev162 experiment establishes a bounded causal reference for two independent native owners, not autonomous routing. In the existing additive SocialPopulation path, removing a contributor's output vector does not remove a producer's causal effect on a downstream receiver. A producer can supply a necessary intermediate activation while contributing no final vector. Therefore the additive credit approximation must not be used for serial execution.

## First implementation slice
- Add explicit opt-in execution semantics to the existing social runtime, rather than a second centrally routed application. Keep default additive behavior, receipts and identity compatible.
- Use local invitations, participation, offers, grants, typed activation slots and receipts. No global capability-to-owner dispatch or task-label routing. The execution substrate may enforce bounds and compatibility but must not choose scientific owners.
- Pin population, owner material, input, initial local state, protocol and execution scope. Separate probe/held/evaluation runs. Every counterfactual starts from the same initial conditions with isolated state, independent scope, and no learning side effects.
- Evaluate actual full, empty, singleton and leave-one-out membership subsets with fresh native forwards and correct abstention. Deduplicate identical subsets only within one deterministic episode with identical initial state, and account for all real calls. Do not equate subtracting a final vector with removing a serial peer.
- Preflight aggregate counterfactual work, byte and activation budgets; enforce bounds per execution, fail closed without partial release. Maintain provenance for both producing and consuming owners. Restore registry state or reject before publication.
- Update local credit using verified causal contribution, retaining negative evidence and separating necessity in cooperation from independent competence. Do not grant positive competence from a zero final vector or mere participation. Credit policy and thresholds must be explicit, versioned and tested.
- Keep owner identity, receipts, budgets, learning and release atomic. Reject stale, duplicate, mismatched and unconsumed activation grants; no cross-episode state leakage.

## Experiment and acceptance
Unit tests: deterministic subsets, missing producer/receiver abstention, malformed/incompatible grants, budget-minus-one before forward, failure rollback, immutable receipts and old additive regression. Real first reference: reproduce DIRECT/TRAINED serial cases with actual counterfactuals and independently check all releases, membership and native call counts. Next preregister fresh disjoint mixed graph-only, parity-only, serial and neither cases, with unnecessary/harmful third-peer control. Freeze learned heads for held cases; compare selection/cost/causal credit to forced membership and existing credit. Report negative results without adjusting thresholds after observation. Only claim local learned peer selection if the independent held membership and release gates actually pass. Registry/native application integration and hardware acceptance remain separately gated.

## Curriculum follow-up
dev161 supports the size-generalization hypothesis only partially. Larger size 12 remains 12/24 (false positives). Do not promote acquired competence. A next size-generalization experiment requires fresh excluded structures, matched supervision, old competence retention, preregistered held sizes beyond trained sizes where representation supports them, and equal initial/reversed controls. Avoid treating additional exposure to n12 as extrapolation proof.
