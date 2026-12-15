# Current research status

**Dated snapshot: 2026-12-15.** This is the canonical status entry point, not a live workflow monitor. See [active roadmap](ACTIVE_ROADMAP.md) for priorities. No production admission or architecture gate is changed by this documentation refresh.

## Repository state

| Line | Exact reference | Verified technical state |
|---|---|---|
| Integrated main | dev345, [`0e7db05581e992702158a036fb83dbf74baba6e1`](https://github.com/Griggelor/VibeWeights/commit/0e7db05581e992702158a036fb83dbf74baba6e1) | [CPU CI 49169389840](https://github.com/Griggelor/VibeWeights/actions/runs/49169389840) success |
| Experimental frontier | dev624, [`aca08b6ca0cd3c504521634b86246c7efa5972b7`](https://github.com/Griggelor/VibeWeights/commit/aca08b6ca0cd3c504521634b86246c7efa5972b7), [PR #762](https://github.com/Griggelor/VibeWeights/pull/762) | [CPU CI 49619166916](https://github.com/Griggelor/VibeWeights/actions/runs/49619166916) success; not integrated |
| Python distribution | `0.8.0.dev28` in [pyproject.toml](https://github.com/Griggelor/VibeWeights/blob/0e7db05581e992702158a036fb83dbf74baba6e1/pyproject.toml) | Package metadata, not a release of dev345 or dev624 |

The dev624 PR is stacked on dev623, not on main. The 279 difference in development numbers is not a count of merge-ready PRs. Sequential integration, exact combined-base checks and main CI remain required. Do not fast-forward or merge the entire research stack as a substitute for reconciliation. The original research and integrated histories are distinct.

## Current user-directed architecture

The five objectives (Environment, bootstrap intelligence, assimilation, research, curiosity) are unchanged. The population-first direction and evolutionary conversation priority of December 13–14 are authoritative for the research line:
[population-first architecture](https://github.com/Griggelor/VibeWeights/blob/aca08b6ca0cd3c504521634b86246c7efa5972b7/docs/POPULATION_FIRST_LEARNING_ARCHITECTURE.md),
[open birth](https://github.com/Griggelor/VibeWeights/blob/aca08b6ca0cd3c504521634b86246c7efa5972b7/docs/OPEN_EVOLUTIONARY_BIRTH_AND_SOCIAL_MATURATION.md),
[evolutionary conversational learning](https://github.com/Griggelor/VibeWeights/blob/aca08b6ca0cd3c504521634b86246c7efa5972b7/docs/EVOLUTIONARY_CONVERSATIONAL_LEARNING.md),
[world model](https://github.com/Griggelor/VibeWeights/blob/aca08b6ca0cd3c504521634b86246c7efa5972b7/docs/EVOLUTIONARY_WORLD_MODEL.md) and
[recursive reasoning](https://github.com/Griggelor/VibeWeights/blob/aca08b6ca0cd3c504521634b86246c7efa5972b7/docs/RECURSIVE_EVOLUTIONARY_REASONING.md).
These documents are pinned to dev624 so that links work even before integration.

| Objective | Evidence boundary |
|---|---|
| Environment | Technical reference components and bounded native execution exist; unified production application and physical GPU/UMA acceptance open. |
| Bootstrap | Frozen Granite/Phi kernels, technical native parity and bounded learning experiments; reliable new semantic competence with retention and independent transfer not qualified. |
| Assimilation | Native fragment/adapter and additive material experiments; no general lasting foreign assimilation or autonomous adapter-construction qualification. |
| Research | Scoped knowledge, provenance, observations, hypotheses and revisions; autonomous research objective remains open. |
| Curiosity | Bounded local initiative/exploration mechanisms; general autonomous discovery and repeated improvement not established. |

Full K1/K2, L1/L2, DL1–4 and general ABA qualification remain open. No automatic production model switch, universal birth filter or new central controller.

## Latest experiments and independent assessments

The following bounded results are summarized from the [dev624 consolidation](https://github.com/Griggelor/VibeWeights/blob/aca08b6ca0cd3c504521634b86246c7efa5972b7/docs/DEVELOPMENT_CONTINUATION_DEV624.md) and [recursive evidence record](https://github.com/Griggelor/VibeWeights/blob/aca08b6ca0cd3c504521634b86246c7efa5972b7/docs/RECURSIVE_EVOLUTIONARY_REASONING.md). Technical execution success does not imply scientific success.

| Experiment | Recorded result and limit |
|---|---|
| dev592 / dev614 | 64 fit steps, 72 held generations and 72 independent native cold reproductions. No complete new recall pair; contextual contrast 2/4 context pairs vs 0/4 recall-only; retention 2/4 vs 1/4 (parent 4/4). No qualified durable new competence. |
| dev602 | 48 native calls, one verified individual repair from Unknown to correct peer information, one persistent reception update; no held reception gain. |
| dev606 / dev615 | Stratified publication 5/8 vs SGD/parent-only 4/8; recovered one exclusive correct contribution, also one harmful publication. No recall gain or reliable context distinction. |
| dev611 | 96 native calls, four reception updates; individual held correctness 8/8 with peer vs 4/8 without. Learned reception equals always-receive, not an advantage over it; no permanent core assimilation. |
| dev617 | Both worlds refused before fit, zero steps and zero held answers. Correct oxygen response violated the original strict format. Original refusal is retained. |
| dev618 | 96 native generations, four persistent reception updates. Original held receiver scores 3/8 own-only, 6/8 always-receive, 5/8 learned; group 4/8 in all arms. |
| dev621 | Separate retrospective plural-equivalence assessment: 4/8 own-only, 8/8 always-receive, 7/8 learned. Two practice targets and one held target differ; original four updates unchanged. All four conflicting held receivers retain the correct private observation under this retrospective assessment. No hypothetical retraining result. |
| dev622 | Optional unresolved-semantic coverage guard, independent structured two-owner mode. Unclassified or incomplete alternatives preserve evidence but suppress all episode updates. No general truth verifier, new production gate, joint or adaptive-depth qualification. |

The historical Cold replay of social episodes reads recorded material; it is not an independent regeneration of native outputs unless the original experiment explicitly performed one.

## Open workflows and blockers

Direct GitHub Actions snapshot on 2026-12-15:

| Work | State | Evidence |
|---|---|---|
| dev620 semantic parent rehearsal | CPU and focused regression passed; native in progress | [CPU](https://github.com/Griggelor/VibeWeights/actions/runs/49599757610) · [focused](https://github.com/Griggelor/VibeWeights/actions/runs/49599757563) · [native](https://github.com/Griggelor/VibeWeights/actions/runs/49599757782) |
| dev621 original / separate retrospective audit | Passed | [audit](https://github.com/Griggelor/VibeWeights/actions/runs/49618646165) |
| dev622 coverage guard | CPU and focused regression passed; inherited publication/reception audit failed | [CPU](https://github.com/Griggelor/VibeWeights/actions/runs/49618851816) · [focused](https://github.com/Griggelor/VibeWeights/actions/runs/49618852142) · [failed audit](https://github.com/Griggelor/VibeWeights/actions/runs/49618852049) |
| dev623 fresh structured conflict study | CPU and focused regression passed; 96 planned native calls in progress | [CPU](https://github.com/Griggelor/VibeWeights/actions/runs/49619035058) · [focused](https://github.com/Griggelor/VibeWeights/actions/runs/49619034991) · [native](https://github.com/Griggelor/VibeWeights/actions/runs/49619034998) |
| dev624 documentation consolidation | CPU passed | [CPU](https://github.com/Griggelor/VibeWeights/actions/runs/49619166916) |

The dev622 inherited audit fails at `scripts/audit_native_publication_reception.py` with `ContractError: exact replayed publication weight transition` ([job log](https://github.com/Griggelor/VibeWeights/actions/runs/49618852049/job/152808228664)). Root cause is not yet established. Do not conflate this with earlier portable FP32 scalar discrepancies; the weight transition assertion remains exact. Do not weaken pins, hashes, material, causal targets or original scientific gates to make an audit pass.

Dev620 repeats practice anchors under a separately motivated bounded semantic grammar, with the original held cohort and criteria unchanged. Dev623 uses fresh opposed fictional worlds, structured answer classification and the optional coverage guard; no current efficacy claim. Complete, archive and independently assess both before deciding further research variants.

## Platform and evidence obligations

- Windows 11 / AMD Strix Halo, target budget 96 GiB GPU/UMA; physical device and total physical memory acceptance open. CPU CI is not hardware acceptance. See [target platform](TARGET_WINDOWS_STRIX_HALO.md).
- PyTorch, safetensors, NumPy; optional pinned Transformers 4.57.1. CPU matrix Linux/Windows Python 3.12/3.13; FP32/FP64 reference, BF16/FP32 native experiments, Q8 preferred where qualified, Q4 comparison retained.
- Full durable archival of original research artifacts and sequential main integration remain open; artifact links do not establish durable archive completion. Preserve original failures and technical refusals.
- Joint/adaptive semantic learning replay, broader native semantic qualification, heterogeneous transfer and independent durable competency remain research work.

## History and maintenance

This replaces accumulated historical live-status headings. Nothing is regraded or removed from Git history.

- [Complete previous research status](https://github.com/Griggelor/VibeWeights/blob/0e7db05581e992702158a036fb83dbf74baba6e1/docs/CURRENT_RESEARCH_STATUS.md)
- [Complete previous roadmap](https://github.com/Griggelor/VibeWeights/blob/0e7db05581e992702158a036fb83dbf74baba6e1/docs/ACTIVE_ROADMAP.md)
- [Original pre-refresh README](https://github.com/Griggelor/VibeWeights/blob/0e7db05581e992702158a036fb83dbf74baba6e1/README.md)
- [Historical development status](status.md)
- [Development journal](DEVELOPMENT_LOG.md)
- [dev624 handoff](https://github.com/Griggelor/VibeWeights/blob/aca08b6ca0cd3c504521634b86246c7efa5972b7/docs/DEVELOPMENT_CONTINUATION_DEV624.md)

For a new status update: replace the dated snapshot rather than prepend additional "current" pointers; record exact integrated and research refs, run IDs and outcomes, archive state and limitations. Keep old snapshots in Git history, detailed continuation documents, PRs and evidence; update the compact README milestone table and roadmap only when their respective facts change. No package version bump without a separate release decision.
