# Current research status

**Dated snapshot: 2026-12-17, Europe/Berlin.** Canonical current status entry point, not live monitoring. See [Active Roadmap](ACTIVE_ROADMAP.md) and [FSA research contract](FSA_FISHER_AWARE_SUBSPACE_ASSIMILATION.md). Technical results, native behavior, scientific qualification and admission are separate. No new architecture gate or production admission in this documentation revision.

## Repository state

| Line | Exact reference | Verified state |
|---|---|---|
| Integrated main | dev350 merge [332b45a](https://github.com/Griggelor/VibeWeights/commit/332b45a266cc96518df23a46f6d25963a75064e6); documentation overlay [c834974](https://github.com/Griggelor/VibeWeights/commit/c8349749a6c5ea8abaa1ac562927cf0053639a9b) | Main read live, unchanged at review; [post-overlay CPU 49880924655](https://github.com/Griggelor/VibeWeights/actions/runs/49880924655) all four PASS |
| Social / P0 research | dev674 [PR855](https://github.com/Griggelor/VibeWeights/pull/855), head 7d9642a5249c0621bf636c6df164c57ecbb5df49 | [Focused](https://github.com/Griggelor/VibeWeights/actions/runs/50025097364) and [full CPU](https://github.com/Griggelor/VibeWeights/actions/runs/50025097503) PASS; both actual native runtime arms in progress [50025097547](https://github.com/Griggelor/VibeWeights/actions/runs/50025097547) |
| ESA research | ESA2l [PR853](https://github.com/Griggelor/VibeWeights/pull/853), head c3d2bc138f7777b1c78bfbbcd86f0440cb503392 | [Full CPU 50025232225](https://github.com/Griggelor/VibeWeights/actions/runs/50025232225) and [actual gradient/refusal 50025232375](https://github.com/Griggelor/VibeWeights/actions/runs/50025232375) PASS; first failed import-only run50024053710 preserved |
| FSA | [New research contract](FSA_FISHER_AWARE_SUBSPACE_ASSIMILATION.md), paper arXiv:2612.24751v1 | Proposal only; no implementation, fit, native KL or semantic result |
| Package metadata | 0.8.0.dev28 | Not research milestone or new release |

Both frontiers are stacked candidates, not main. The development-number gap is not a count of approved PRs. Main reconciliation must use exact predecessor/combined-base CI; no bulk merge, no silent historical gate waiver. Earlier snapshot: [2026-12-16 exact docs](https://github.com/Griggelor/VibeWeights/blob/c8349749a6c5ea8abaa1ac562927cf0053639a9b/docs/CURRENT_RESEARCH_STATUS.md).

## Architecture and objective boundary

Unchanged user-directed population-first architecture: [population](https://github.com/Griggelor/VibeWeights/blob/aca08b6ca0cd3c504521634b86246c7efa5972b7/docs/POPULATION_FIRST_LEARNING_ARCHITECTURE.md), [conversation](https://github.com/Griggelor/VibeWeights/blob/aca08b6ca0cd3c504521634b86246c7efa5972b7/docs/EVOLUTIONARY_CONVERSATIONAL_LEARNING.md), [open birth](https://github.com/Griggelor/VibeWeights/blob/aca08b6ca0cd3c504521634b86246c7efa5972b7/docs/OPEN_EVOLUTIONARY_BIRTH_AND_SOCIAL_MATURATION.md), [world model](https://github.com/Griggelor/VibeWeights/blob/aca08b6ca0cd3c504521634b86246c7efa5972b7/docs/EVOLUTIONARY_WORLD_MODEL.md), [four recurrence levels](https://github.com/Griggelor/VibeWeights/blob/aca08b6ca0cd3c504521634b86246c7efa5972b7/docs/RECURSIVE_EVOLUTIONARY_REASONING.md). One shared environment and KnowledgeLedger, local voluntary overlapping organization, no central cognitive router, technical scheduling and independent verification permitted. Immutable parents, additive reconstructable lineage; distinct birth, maturation, responsibility, selection; protect rare collective competence. LGM optional, not permanent teacher/controller.

| Objective | Current boundary |
|---|---|
| Environment | Bounded CPU/native components and scoped cooperation; unified application, real GPU/UMA, dynamic organization and four-loop application qualification open. |
| Bootstrap intelligence | Actual isolated semantic acquisition improved, not independently qualified with all scope, contrast and retention controls. |
| Assimilation | Numeric streaming/factor representation and source-withheld protocol; both original actual pairs correctly refused, no qualified semantic pooling, foreign/heterogeneous lasting transfer open. |
| Research | Traceable scoped observation, provenance and revisions plus local typed evidence experiments; autonomous research not established. |
| Curiosity | Bounded local initiative mechanisms; general autonomous discovery and repeated improvement not established. |

Full K1/K2, L1/L2, DL1–4, ABA and target device acceptance remain open. Verified scoped facts may be immediately accessible through ledger without waiting for weight consolidation. No new global score, global Top-K or universal gate on experimental birth.

## Parametric learning and retention

Each acquisition score is out of 4 and controls out of 5 (conditional, unknown, wrong scope, two retention) in ESA sources. Free generation, not closed choice. ESA1a vs ESA2a different fictional scopes/prompts/values, not isolated causal comparison; objective variants matched to their own ESA2a task, not independent fresh holdout replication. All gates negative.

| Source / evidence | Parent acquisition -> child | Parent controls -> child | Finding |
|---|---:|---:|---|
| ESA1a Capsule/Lantern [PR819](https://github.com/Griggelor/VibeWeights/pull/819) | 0->0 / 0->0 | 4->5 / 4->4 | >96% CE decrease, no acquisition. Direct factors no rescue. |
| ESA2a Capsule [PR831](https://github.com/Griggelor/VibeWeights/pull/831) | 1->2 | 4->2 | Overgeneralization, conditional/scope losses; 1 paired win. |
| ESA2a Lantern [PR831](https://github.com/Griggelor/VibeWeights/pull/831) | 0->4 | 3->3 | All four new acquisition tasks; unknown/wrong scope still fail. |
| ESA2i Capsule, first-answer contrast [PR848](https://github.com/Griggelor/VibeWeights/pull/848) | 1->0 | 4->4 | One paired loss. Both unknown/scope pass, conditional fails. Baseline objective1.989073 ->2.175068 (worse), first contrast2.409849->4.507372, full CE1.386610->1.048225 (merged1.052721). No source qualification. |
| ESA2j Lantern, balanced sequence [PR849](https://github.com/Griggelor/VibeWeights/pull/849) | 0->2 | 3->4 | Two application wins; recall fails, wrong scope fails. Objective .977324->.313906, native merged CE .281116. No source qualification. |
| ESA2k shared fit [PR851](https://github.com/Griggelor/VibeWeights/pull/851) | same 0 / 2 | same 4 / 4 | Same original held answers as respective objective variants; Lantern same child/factor hashes, Capsule different left/child hashes and later training trajectory; original Cold exact per host. Cause not isolated, no cross-host exact fit equivalence. CPU collection repair passed all four. |

The initial ESA2g NameError occurred during report creation, after optimizer code; last persisted FITTING status does not establish zero actual optimizer work. No usable held/child result. Separate corrected run preserved. New objectives have their own original full native gradient probes; these passed, which is not an optimization-stability guarantee. Both objectives show large initial step loss excursions (Capsule 1.989->14.865, Lantern .977->27.115). Diagnose step length, cap, per-stratum loss/gradient and same-host/host-controlled trajectories before proposing more weights. No held-selected checkpoint or retrospective gate.

Dev656 [PR810](https://github.com/Griggelor/VibeWeights/pull/810)/[PR835](https://github.com/Griggelor/VibeWeights/pull/835): paired acquisition 0/4 parent,2/4 contrast,1/4 scope-contrast; conditional8/8,7/8,8/8; retention8/8 each. Scope direction capture .011/.0847 -> ~1 in two worlds but poorer semantic acquisition. Exact original material audit passed, no simple geometry proxy for competence. ESA1h [PR830](https://github.com/Griggelor/VibeWeights/pull/830) fixed candidate sequence score diagnostic (length bias retained): Unknown highest in all four original acquisition rows across three routes. ESA2d [PR834](https://github.com/Griggelor/VibeWeights/pull/834) deleting Unknown instruction rescues no acquisition, reduces abstention/termination. ESA2h [PR846](https://github.com/Griggelor/VibeWeights/pull/846) original new Capsule: 4/4 expected first-token ranks1 but only2/4 complete acquisition, conditional correct first token but wrong continuation, unknown/scope rank2/3. Direct factor and merged free answers identical; scope and sequence failure separate. Exact stored tensors checked; cross-host log_softmax not bit-identical (max reported local scalar difference6.58e-5).

## Gradient and material research

| Work | Bounded evidence |
|---|---|
| ESA0/0b/0c [815](https://github.com/Griggelor/VibeWeights/pull/815)–[817](https://github.com/Griggelor/VibeWeights/pull/817) | Matched byte/order synthetic controls; shared compatible low-rank groups compress, independent groups may not. Actual Phi-shaped 3072x8192 factors, shared rank4 twelve tasks 722432 vs4325760 bytes (~83% saving), no native semantic result. |
| ESA0d/1c/1e/1f/1g [818](https://github.com/Griggelor/VibeWeights/pull/818)–[826](https://github.com/Griggelor/VibeWeights/pull/826) | BF16 intended-vs-actual material, exact parent rounding, direct factor vs native merge, attribution, deferred accumulation and FP32 late-tail. Small changes erased by weight, activation and logit rounding; deferred net-zero histories restore parent bits, small synthetic updates preserved better. No general FP32 route or semantic adoption. |
| ESA2c [833](https://github.com/Griggelor/VibeWeights/pull/833) | Two actual practice rows, full-forward FP64 VJP ~14–15x vs full native, relative errors .00046–.00056. |
| ESA2e [836](https://github.com/Griggelor/VibeWeights/pull/836) | Full original ESA1a Capsule 13 rows, original rank4 basis/cache. 12.51–13.82x, errors .00031247–.00031274. |
| ESA2l [853](https://github.com/Griggelor/VibeWeights/pull/853) | Full actual ESA2a Lantern 13 rows/basis. Full native zero/nonzero2015.104/1920.419s; independent VJP255.462/253.739s (7.888/7.568x); cached16.773/16.705s. VJP relative L2 .00017418/.00019551, cos .9999999855/.9999999816. Exact selected logits/CE, candidate cold exact, not full reference cold. Local nine tensor identities and gradients verified; cosine differences only FP64 rounding (~2e-16). Actual same-parent pair audit and prepare SOURCE_BLOCKED; no snapshots. |

Do not extrapolate two full-source basis checks to a new objective, rank, layer, Fisher or full trajectory. Next independent objective-specific reference and matched trajectory before runtime speedup. FP32/64 references, BF16 native, Q8 preferred where functionally qualified; no Q4 mandate.

## Social learning, evidence and deterministic publication

| Work | Bounded evidence |
|---|---|
| dev660 [814](https://github.com/Griggelor/VibeWeights/pull/814), dev664 [837](https://github.com/Griggelor/VibeWeights/pull/837) | Sign-stratified vs SGD held receiver4/8 vs2/8, group0/8 vs1/8, helpful publication0/4 both. All 16 cross-role score pairs reversed; threshold alone cannot repair. Lexical sketch dominates public practice feature separation (~89–95%), not a causal held proof. Strict original audits sometimes refused. |
| dev665/666 [838](https://github.com/Griggelor/VibeWeights/pull/838), [839](https://github.com/Griggelor/VibeWeights/pull/839) | First activation scalar delta1.49e-8, exact weight; subsequent stratified publication 2 weight bit mismatches (max7.11e-15). Same on two AMD hosts with 1/2 threads; thread count not sufficient explanation. No historical tolerance. |
| dev667–670 [841](https://github.com/Griggelor/VibeWeights/pull/841), [843](https://github.com/Griggelor/VibeWeights/pull/843), [845](https://github.com/Griggelor/VibeWeights/pull/845), [847](https://github.com/Griggelor/VibeWeights/pull/847) | Exact rational RNE binary32 reference, LF fix, Bareiss and dyadic Gram. 5 dense test cases + 8 actual public practice transitions identical Linux/Windows. 48x130 whole fit ~4x vs rational (Linux .976->.243s, Windows .782->.194s). No native target throughput claim. |
| dev663/671 [828](https://github.com/Griggelor/VibeWeights/pull/828), [850](https://github.com/Griggelor/VibeWeights/pull/850) | 405 native calls, all six strict original histories verified. Short/expanded/reverse held group8/16 all; receiver5/16,4/16,13/16; reverse conflict receiver8/8 but group0/8, eight actual public source contradictions. Compute54/48/96 held calls; exposure varies, not causal order-only. Historical cold is NOT native regeneration. |
| dev672 [852](https://github.com/Griggelor/VibeWeights/pull/852) | 48 actual calls +48 independent native cold, neutral vs evidence-aware reconsideration5/8->6/8 epistemic controls, equal-conflict0/2 both. |
| dev673 [854](https://github.com/Griggelor/VibeWeights/pull/854) | Fresh typed local evidence status, 48 native +48 cold. Instruction-only 8/12 -> local status11/12; equal-conflict0/2->2/2; report-only0/2->2/2; wrong-scope2/2->1/2; helpful/asymmetric/missing unchanged2/2. Synthetic stipulated tiers, no learned trust, no authentication, no selected answer or release. New wrong-scope regression must be addressed on fresh cases. |
| dev674 [855](https://github.com/Griggelor/VibeWeights/pull/855) | Optional actual SocialPopulation canonical publication, neutral-start session profile and exact score/fit/replay. Full CPU and focused PASS, actual native two-world comparison still active. Other heads/features remain legacy, no general population cross-platform claim or default change. |

Prior context, reception, membership, adaptive recurrence, Theta and older audit findings preserved at [previous exact status](https://github.com/Griggelor/VibeWeights/blob/c8349749a6c5ea8abaa1ac562927cf0053639a9b/docs/CURRENT_RESEARCH_STATUS.md). Do not reopen negative experiments without new hypotheses. Voluntary membership, four recurrence levels and native collective utility not qualified. No private withheld grading or historic private material pooling.

## Newly read original evidence (2026-12-17)

All eight ZIPs below downloaded, provider SHA256 and ZIP CRC checked; original cold/report identities checked where present. Four objective archives: actual left/right/child tensor hashes and factor file hash, pinned license/notice checked against reports. Gradient archive: all nine actual tensor hashes, tensor file hash, local relative errors/cosines checked. Dev673: original cold binding and reported paired counts read, not independent native rerun in this review. Pair audit: matching records and no material files. This is scoped independent original readback, not general source/semantic admission or a new strict independent fit audit.

| Artifact / run | ZIP SHA256 | Report SHA256 |
|---|---|---|
| 17106635734 / [50015526904](https://github.com/Griggelor/VibeWeights/actions/runs/50015526904) ESA2i | 2fdbf2b41ab606c33a5d0cdf72a0612ee5a70150524721c1e2e0d5e018eb3981 | 7d3c2736fb9806edf5c773021d1c4bc94b0998e81be9a49ff282140ea1784b86 |
| 17104187276 / [50016189179](https://github.com/Griggelor/VibeWeights/actions/runs/50016189179) ESA2j | eb490ea47e7c0bea6ee32e593666d72f7cc6244fde51e521d5ab82b09e7763e0 | ec2e2c106b23a1ae2a7cae70398b1c81d8e6cb35e041096196df7185715ba1fe |
| 17103703649 / [50017023446](https://github.com/Griggelor/VibeWeights/actions/runs/50017023446) ESA2k Capsule | a52ee1b91f9c11830f11b2433d03e740d9d0cd90764eb6bc35dd2c5be763a77e | f15aa6de9541db4af1b205271d23122bb7cd2f6959d4aac1b1d1747d58ea52ca |
| 17103218615 / [50017023406](https://github.com/Griggelor/VibeWeights/actions/runs/50017023406) ESA2k Lantern | 65c6290dda346c6406cf6b6255c1d3988d3f737355b1153f2483aeb3f092a988 | 6032ef758ac47fd675f077c1933f56b6a991add6262a8ebf5bdda888baf21bf0 |
| 17107884717 / [50025232375](https://github.com/Griggelor/VibeWeights/actions/runs/50025232375) ESA2l gradient | 810c2dc0ca40f9ee17681e505d0196354c80328b3cb1429abd32a6c450a752b0 | 5da1c9e1b5757192bd1dbc519236588995874d73f015ac1b38be6d6691d6cef9 |
| 17102292236 / same run ESA2l refusal | 5894aa26aa39d4dd2eb15bb7049ededc5aa7cc42c041b16578c32ba2fef0b8d8 | audit 36086bf1e2e6889f3725bf8dcc79f5f6d6c09465689dc96bfcc7e0ff2de80ce6; refusal 1fa47939bbf8496f7f8dd4cb2243e4a6c33325d802aeb72db397077006eccd2c |
| 17104375437 / [50024383396](https://github.com/Griggelor/VibeWeights/actions/runs/50024383396) dev673 dotted | d7727565348d8e790b87295f9960acfd2b233c01d6a91e31ad32236bf5948bd4 | b0c20e091975a0b3fe381d90b85d832e9a067840bcb5d3beac25bad2964adc64 |
| 17104640109 / same run dev673 ribbed | b5ed3db4efb329aee4438604d1a96521313a69a8d20a563b777f318d89b01155 | 00e1df88c6a96ca82f19f2be2a41b9e5f4f023beadf00b9989392119fd3c7780 |

Capsule original vs refactored child: 5387bb1ce8449ee38ab081e6770ab21b7ca753b267ff34e21b2bb0626b4237b0 vs bb3eb8bee3425f5a1a4021a09a565525e01ce7c4656fe7572088f3f2c85d9ebc; same right factor, different left. Lantern both child72ef9759e76f4ac85bbb43c1f3ddcce64430e874784b1ca54ed85d53ce29fccd. Preserve original variants. Not known whether host arithmetic, refactor or other cause; isolate same-host matched comparison before claiming equivalence.

## Platform, integration and archival

- Windows 11 / AMD Strix Halo 96 GiB target GPU/UMA. No physical target acceptance or GPU throughput claim; actual 8B LAPE target qualification remains open. See [hardware contract](TARGET_WINDOWS_STRIX_HALO.md), [device suite](TARGET_DEVICE_SUITE.md). Python3.12/3.13 Linux+Windows CI; PyTorch NumPy safetensors, Transformers4.57.1 pinned in native experiments.
- Exact original archive candidates [829](https://github.com/Griggelor/VibeWeights/pull/829) and [844](https://github.com/Griggelor/VibeWeights/pull/844) verify 14+7 original ZIPs, not yet durable main-only publication. Newly completed results above and other completed audited social/numerical originals need durable authorized archive pins. No redistribution of private material or full source model, no publication without authority. Earlier archive reconciliations [804](https://github.com/Griggelor/VibeWeights/pull/804), [813](https://github.com/Griggelor/VibeWeights/pull/813) remain candidate work; preserve previous draft archives and exact negative evidence.
- Reconcile main dev350 and research stacks by exact predecessor and dependency map (old dev351 Theta strict failure not waived; distinguish independent verified archives and alternate profile). Do not bulk merge. Main remains integrated dev350; documentation-only PR targets exact current main; recheck base before merge. No package bump or release.
- This is a prioritized thematic review, not exhaustive re-audit of every open historical PR. Earlier full status and respective dev records retain historical evidence. See [previous snapshot](https://github.com/Griggelor/VibeWeights/blob/c8349749a6c5ea8abaa1ac562927cf0053639a9b/docs/CURRENT_RESEARCH_STATUS.md) and [development journal](DEVELOPMENT_LOG.md).

At next work session refresh exact heads, current jobs and artifact expiration before decisions. Keep canonical status as a replacement snapshot, not growing a second live status. Roadmap describes priorities and dependencies; FSA contract is separate. All scientific and production gates remain unchanged.
