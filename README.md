# VibeWeights

[Learning Lab curriculum and first experiment](docs/LEARNING_LAB_PLAN.md) · Frozen Phi answered Unknown on all 40 trials including 22 determinate cases. No weight update. See #885 and #886.

**A self-organizing, self-learning, self-optimizing and self-scaling neural ecosystem**

Local-first AI research · Decentralized neural experts · Weight-space programming · Continual learning

![Research prototype](https://img.shields.io/badge/status-research%20prototype-orange)
![License](https://img.shields.io/badge/license-Apache%202.0-blue)

Can intelligence grow through self-organization, cooperation and continual evolution of independent neural competencies, rather than repeated training of a single monolithic model?

VibeWeights investigates a persistent population of heterogeneous experts that can learn from ordinary use, exchange knowledge, develop new competencies and reorganize its cooperation. This is a research objective, not a demonstrated general capability or a claim of AGI.

## Current status

Snapshot: **2026-12-18**. The repository has an integrated implementation line and a separate, stacked experimental research line. They are not interchangeable.

| Milestone | State at snapshot |
|---|---|
| Integrated main | dev350 ([exact merge](https://github.com/Griggelor/VibeWeights/commit/332b45a266cc96518df23a46f6d25963a75064e6)); [post-documentation CPU all four PASS](https://github.com/Griggelor/VibeWeights/actions/runs/49880924655) |
| Research frontier | dev676 [PR863](https://github.com/Griggelor/VibeWeights/pull/863), ESA2o [PR868](https://github.com/Griggelor/VibeWeights/pull/868), FSA1b [PR872](https://github.com/Griggelor/VibeWeights/pull/872), LGM2a/b [PR869](https://github.com/Griggelor/VibeWeights/pull/869)/[PR873](https://github.com/Griggelor/VibeWeights/pull/873); bounded technical evidence, ESA2o refused on controls, LGM2a diagnostic complete |
| Python package metadata | `0.8.0.dev28` (not the research milestone or a new release) |
| Scientific qualification | Bounded technical and cooperation results; no general autonomous semantic learning, foreign assimilation or production admission |
| Target hardware | Windows 11 / AMD Strix Halo; physical GPU/UMA acceptance still open |

**Start here:** [current research status](docs/CURRENT_RESEARCH_STATUS.md) for exact commits, measured results, open workflows and failures; [active roadmap](docs/ACTIVE_ROADMAP.md) for the next gates. The research architecture documents linked below are pinned to dev624, not present-day main implementation claims.

## Five development objectives

| Objective | Acceptance criterion |
|---|---|
| 1. Environment | One extensible application environment with dynamic expert cooperation, recurrence, memory, feedback, variants, language and resource management. |
| 2. Bootstrap intelligence | Acquire previously absent competencies and use them on unseen tasks without the authorized teacher. |
| 3. Assimilation | Lasting behavioral, fragment and weight-space transfer across task families, with decreasing dependence on source models. |
| 4. Research | Learn from documentation, publications, observations and experiments with traceable evidence and counterevidence. |
| 5. Curiosity and exploration | Autonomously discover competence gaps and learning questions, and evaluate permitted experiments under controlled budgets. |

The five objectives remain behavioral acceptance gates. A passing fixture, technical parity, falling training loss or larger parameter count alone does not qualify an objective.

## Target architecture

The **population** is the learning system. A bootstrap LLM is a participant, not a permanent central planner.

```mermaid
flowchart TD
    U["Conversation · observation · research"] <--> W["Shared latent workspace / Environment"]
    W <--> A["Expert / private recurrence"]
    W <--> B["Temporary group A"]
    W <--> C["Temporary group B"]
    B <--> C
    A <--> B
    W <--> K["KnowledgeLedger / experience"]
    K --> F["Expert Factory / generator competencies"]
    F --> E["Independent candidate material"]
    E --> W
    W --> V["Evidence and result release"]
    V --> O["External language output"]
```

This is the target architecture, not a statement of completed native integration.

- Decentralized perception, local activation, voluntary and overlapping coalitions; no central cognitive router, fixed hierarchy or global cognitive Top-K. Technical scheduling and resource limits are permitted.
- Four independent recurrence levels: private, group, intergroup and global reflection. Thinking, halting, verification and external language output are distinct.
- One Environment and KnowledgeLedger. Verified scoped facts can become immediately available without waiting for weight consolidation. Evidence, hypotheses, contradictions, corrections and provenance remain distinct.
- Three coupled cycles: fast self-organization, medium-term learning from experience, long-term population evolution.
- Open evolutionary birth: clone, blind or directed mutation, recombination, consolidation, local learning, import and direct generation. Birth, experimental maturation, production responsibility and long-term selection are separate. Collective retention matters; individual general competence is not a universal birth condition.
- Immutable parents, independently reconstructable children, additive lineages and reversible archival. No hidden overwrite of original weights.
- The LLM Generator Model (LGM) is a possible evolving generator competence within the population, not a mandatory central controller.

See the [population-first architecture](https://github.com/Griggelor/VibeWeights/blob/aca08b6ca0cd3c504521634b86246c7efa5972b7/docs/POPULATION_FIRST_LEARNING_ARCHITECTURE.md) for the binding user clarifications of December 13–14.

## Bootstrap and scientific approach

[Adaptive Bootstrap Assimilation](docs/ADAPTIVE_BOOTSTRAP_ASSIMILATION.md) starts from native pretrained competence while developing independent experts and learned latent interfaces. Granite 3.1 1B-A400M is a frozen reference; Phi-4-mini-instruct 3.8B is the prioritized stronger experimental bootstrap. Neither is a newly admitted production replacement. The original fragment-based architecture remains a long-term goal.

Research distinguishes structural reproducibility, actual native execution, semantic competence, causal utility, retention, generalization and operational admission. Experiments preserve source identities, exact material and original negative outcomes, separate practice and held tasks, and use matched controls where applicable. A retrospective assessment never replaces an original score or a historical update.

Current priority: **evolutionary learning from conversation**, scope-sensitive semantic learning, optimization stability, collective evidence handling, retention and controlled integration. [Fisher-aware Subspace Assimilation (FSA)](docs/FSA_FISHER_AWARE_SUBSPACE_ASSIMILATION.md) is a new research proposal for functional drift measurement, not an implemented or qualified merge method. The existing source qualification gates remain in force.

## Quick start — integrated reference implementation

From a checkout of main, using Python 3.12 or 3.13 (the CI reference versions):

```sh
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# Linux: source .venv/bin/activate
python -m pip install -e ".[test]"
python -m pytest -q
python -m vibeweights.chat --journal sessions.sqlite --shots 3 --shot-seed 7
```

A [German memory chat research prototype](https://github.com/Griggelor/VibeWeights/blob/3394e1112a69e2cb1b3ad358944dafdad11fdbd5/docs/MEMORY_CHAT_DE.md) is available on [PR882](https://github.com/Griggelor/VibeWeights/pull/882). Check out that branch to try confirmed fictional facts, corrections and cross-session recall with a controlled grammar.

The reference chat supports a deliberately narrow German arithmetic grammar (e.g. `Ist 42 mindestens 30?`). It is not a general-purpose chatbot. The newer experimental Environment has a separate reference entry point:

```sh
python -m vibeweights.next demo 7
python -m vibeweights.next memory-demo 7 --initialize --remember
python -m vibeweights.next memory-demo -7
```

Optional native fragment dependencies: `python -m pip install -e ".[test,fragments]"`. Model weights are not bundled; experiment-specific pinned weights, dependencies and workflow contracts are required. The optional local model-server bootstrap text bridge is not native latent assimilation. Consult the [previous README quick start](https://github.com/Griggelor/VibeWeights/blob/0e7db05581e992702158a036fb83dbf74baba6e1/README.md#quick-start) for the original reference commands and local API limitations.

## Documentation

| Start with | Scope |
|---|---|
| [Current research status](docs/CURRENT_RESEARCH_STATUS.md) | Single dated status snapshot, exact refs, evidence, blockers |
| [Active roadmap](docs/ACTIVE_ROADMAP.md) | Priorities, dependencies, acceptance gates, integration discipline |
| [Fisher-aware Subspace Assimilation](docs/FSA_FISHER_AWARE_SUBSPACE_ASSIMILATION.md) | Proposed functional drift metrics, matched controls and gated research stages |
| [Population-first architecture](https://github.com/Griggelor/VibeWeights/blob/aca08b6ca0cd3c504521634b86246c7efa5972b7/docs/POPULATION_FIRST_LEARNING_ARCHITECTURE.md) | Current research target and user decisions |
| [Evolutionary conversational learning](https://github.com/Griggelor/VibeWeights/blob/aca08b6ca0cd3c504521634b86246c7efa5972b7/docs/EVOLUTIONARY_CONVERSATIONAL_LEARNING.md) | Semantic learning priority |
| [Recursive evolutionary reasoning](https://github.com/Griggelor/VibeWeights/blob/aca08b6ca0cd3c504521634b86246c7efa5972b7/docs/RECURSIVE_EVOLUTIONARY_REASONING.md) | Four loops, local learning and latest results |
| [Open evolutionary birth](https://github.com/Griggelor/VibeWeights/blob/aca08b6ca0cd3c504521634b86246c7efa5972b7/docs/OPEN_EVOLUTIONARY_BIRTH_AND_SOCIAL_MATURATION.md) | Birth, maturation and selection |
| [Evolutionary world model](https://github.com/Griggelor/VibeWeights/blob/aca08b6ca0cd3c504521634b86246c7efa5972b7/docs/EVOLUTIONARY_WORLD_MODEL.md) | Causality, beliefs and revision |
| [Assimilation target and status](https://github.com/Griggelor/VibeWeights/blob/aca08b6ca0cd3c504521634b86246c7efa5972b7/docs/ASSIMILATION_TARGET_AND_STATUS.md) · [LGM](https://github.com/Griggelor/VibeWeights/blob/aca08b6ca0cd3c504521634b86246c7efa5972b7/docs/LLM_GENERATOR_MODEL.md) | Assimilation and direct expert generation |
| [Memory architecture](docs/MEMORY_ARCHITECTURE_v07.md) · [Knowledge reliability](docs/KNOWLEDGE_RELIABILITY_AND_LANGUAGE.md) | Knowledge, scope, evidence and persistence |
| [Target platform](docs/TARGET_WINDOWS_STRIX_HALO.md) · [Target device suite](docs/TARGET_DEVICE_SUITE.md) | Hardware and physical acceptance |
| [Research foundations](docs/FORSCHUNG_2026-11-26.md) · [Research supplement](docs/FORSCHUNG_ERGAENZUNG_v05.md) | Background and experimental motivation |
| [Development journal](docs/DEVELOPMENT_LOG.md) · [Historical status](docs/status.md) | Historical development record |
| [Original pre-refresh README](https://github.com/Griggelor/VibeWeights/blob/0e7db05581e992702158a036fb83dbf74baba6e1/README.md) · [Historical snapshots](docs/README_HISTORICAL_SNAPSHOTS.md) | Full previous landing page, detailed links and older milestones |

Most detailed project documents are in German. Historical records describe their own time, not live status. The status/roadmap pages link to immutable snapshots and current research evidence.

## Contributions and license

Reproducible counterexamples, independent evaluations and well-scoped alternatives are welcome. Keep technical checks, scientific outcomes and admission distinct. Preserve the exact original evidence and state the limitations of experiments.

Project code, documentation and self-constructed weights are published under the [Apache License 2.0](LICENSE). Imported models and dependencies retain their own licenses. This repository is a research prototype, not a general autonomous learning product.
