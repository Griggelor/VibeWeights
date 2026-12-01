# Durable research checkpoint archive

Actions artifacts expire after 90 days. The explicitly pinned dev83, dev84 and both dev86 archives are retained as exact original ZIP bytes, with outer SHA256, inner checkpoint SHA256, all member digests and complete experiment status verified. No native third-party pretrained tensors are included in these checkpoint archives; reconstruction still needs the pinned model revision.

The workflow verifies downloads on pull requests with read-only permissions. Only a merged main push or main manual dispatch may create a **draft** prerelease in the same repository (research-checkpoints-dev86), not a public application release. Existing assets cannot be overwritten: matching byte length, digest where supplied and actual download SHA256 are required. A partial failure can resume with already verified assets; mismatch fails closed. The archive-manifest.json records IDs, run IDs and byte digests. Draft remains unpublished; repository maintainers control publication. The archived bytes no longer depend on Actions artifact retention after successful verified upload, but GitHub repository availability and deliberate deletion remain external risks.

No release asset is claimed to exist until the archival workflow succeeds. To extend this scheme, use a new reviewed pin list and tag for subsequent checkpoints. Keep the historical pin list and existing draft assets unchanged. This archive is separate from evolutionary selection and application release versioning.


## Actual main verification — 30.11.2026

Archive: main workflow46504227176 successful, draft release ID463894925, all five actual uploaded assets (four original archives plus manifest) downloaded and verified; not published. dev83/84/86 no longer dependent on expiring Actions artifacts. dev88 archives must still be added separately before expiry 2027-02-28.

[Main workflow](https://github.com/Griggelor/VibeWeights/actions/runs/46504227176); archive job 142152300616. Existing assets unchanged, no publication. All four CPU jobs successful after integration.


## dev88 archive candidate

dev88 archive PR74 merged 9f8df08e4f887cea12df63b7da71343d1768d4fc after read-only archive run46509155975 successful (both exact ZIPs 23,032,859 + 22,913,532 bytes, verifier2 tests, Linux CPU both successful, Windows matrix still running at merge). Main archive verify job142169775702 successful, draft upload job142172041821 queued at last check; durable dev88 storage not yet confirmed.

[Main workflow](https://github.com/Griggelor/VibeWeights/actions/runs/46509815565); exact pin list [dev88](../evidence/research-checkpoint-archive-dev88-pins.json). Existing dev86 archive unchanged.


## dev88 durable archive confirmed

dev88 durable archive COMPLETE: main run46509815565 jobs142169775702 and142172041821 successful; unpublished draft release463936115, both original checkpoint archives and manifest actual uploaded bytes downloaded and SHA256-verified. CPU archive PR run46509155862 all green; historical dev86 draft unchanged.

[Successful main workflow](https://github.com/Griggelor/VibeWeights/actions/runs/46509815565). Full-material dev93 files are much larger than old portable ZIP budget; dev94 directory checkpoint is separate and does not yet claim durable large-file upload.


## dev90 preservation pending

no_recall_training: artifact 15423489627, outer 6c307d1d51e9a871edf800ff7ec0c02af159992eabe4620c13ee1db3a6cb9a2f, inner 296f9dd43453829255bcb0a6bcd07bd4bb6e3c0f01a62fe0892489f526466a4e, expires2027-02-28. All six final dev90 branches preserved in Actions; durable draft not yet created.

recall_training: artifact 15425255688, outer 66a5ddec302844211f82dc373f7c42bd4b35a3e7bf21427ba9c855e981873887, inner f7b6e44e464b27358afbc8c56a19421c6c130003cf3cd9ab49e524d296da0a33, expires2027-02-28. All six final dev90 branches preserved in Actions; durable draft not yet created.



## dev95 actual evidence / P0 bounded decision — 30.11.2026

PR80 merged b83346d1d433fd957cd8c45677e7d985849505c5. Run46515476599 all six real jobs successful, CPU46515476694 and tiny lifecycle46515476638 successful. First candidate46515301561 failed historical parity because the frozen episode IDs changed coordination hashes; corrected in 4247a27b208467343c36f4f5dca41caf5a1ce2a1. All six histories restored exact dev88 source and historical suite parity; all 192 practice hashes identical across all six jobs. Each reaches2820 episodes, exact restored state after both rounds. Each clone/mutation treatment selected u0 then u1 by the same neutral lottery, same child IDs; four mutated and four exact-clone births total, all independent full weights. No new generation selected a material child as parent in this real run (tiny dev93 did verify such a descendant). Each treatment/history new births evaluated35+32=67 during its birth rounds. Positive verified contributions: no-recall-trained clone3, mutation3; recall-trained clone2, mutation2. No promotion or residency transition; all selection decisions INSUFFICIENT_EXPOSURE_COVERAGE_OR_DEPENDENCIES.

Control / clone / full mutation:
- No-recall training practice143/151/144 of192; final frozen recall67/64/64 and no-recall78/77/77 of112.
- Recall training practice130/140/134 of192; final frozen recall65/65/66 and no-recall79/77/77 of112.
- Full mutation has no replicated net competence gain over clone or control. Additional expert effect in learning is not durable independent improvement. The bounded two-generation exploration is complete; do not extend it solely to optimize these same tasks. Advance active research to P1 LoopedWSP single published constructed kernel after starting preservation of the actual material snapshots. P0 technical lifecycle demonstrated, not full autonomous learning, structural reproduction for material experts, dependency-clearance/application of residency, inherited head mutation, physical GPU acceptance or full goal acceptance. These remain open, not silently waived.

Actual six artifact uploads successful, total 12270820457 bytes, expire 2027-02-28; both rounds' full material SafeTensors and SQLite included. External original nonmaterial experts pinned to durable dev88 archives. Checkpoint digests and complete CI summaries: [evidence](../evidence/v08-material-generations-ci.json). Durable storage of these large artifacts still pending, not merely a recipe or manifest. GitHub release individual asset limit requires bounded parts, exact SHA256 reconstruction, never publish an app release. Preserve all treatments, not choose by held scores.



## P1 start and durable preservation — 30.11.2026

- dev90 durable archive PR81 merged 7cdf1e12986ac5d3b111ef23f9c5b76e754c5d28. Main run46517235555 verified actual downloaded asset bytes, draft release463969116, both original dev90 archives and manifest retained; no publication.
- dev95 large-archive infrastructure PR82 merged c16a8c27c3fe21bcc5bb486dbde244250678f257. Read-only synthetic exact ZIP split/reconstruct/tamper test run46517600835 succeeded, both Linux CPU jobs46517600796 green at last check; Windows still pending at merge. Main run46518065418 verify and draft jobs succeeded, six archival jobs transferring/checking actual bytes (two at a time); not yet durable acceptance. 12,270,820,457 original bytes in six source artifacts; parts <=512 MiB, exact member hashes and reconstruct original outer SHA256, no recipe-only replacement or deletion. See docs/MATERIAL_ARCHIVE.md and evidence/research-checkpoint-archive-dev95-pins.json. All existing lineage artifacts retained.
- P0 bounded decision already documented: dev95 six matched two-generation runs technically successful, no stable improvement vs identical clone/control, all 8 new experts retained; no physical residency/fully autonomous competence growth claim. Active research P1 now starts with one kernel, not Olmicro or more Qwen experiments.
- dev96 PR83 head ce5a80c3a7c5fcbb22db4910de1a7df149674ad9: published LoopedWSP parity, upstream 2752cd9f2d2e1e3e30e6686b3dbc23d8bcab875c, MIT. Pinned exact source Git blobs, independent NumPy FP64 numeric sparse attention and MLP, causal per-loop cache, input cap128 bits, max128 loops and 2M attention pairs. Actual real workflow46517951721 job142198578393 SUCCESS:161/161 independent parity cases correct and exact upstream logits, logical parameters24766 (stored entries8227), source weight file38249 bytes SHA256 1d260717a0d7ddd9866b20aba14b8512b072d290e4564e4989e667700f635e13. Depth sweep 0,1,4,8,16,32,64 exact reference logits; selected 32-bit test at16 loops failed parity (other tested depths succeeded; no monotonic guarantee). Full original 4096-token capacity not tested. No semantic population or GPU/low-precision claim. Artifact15426033235 includes original weights/config/license/report. Binary connector cannot directly fetch NPZ bytes (UTF-8 decode restriction), so original is loaded from pinned public source, not vendored into repository; actual SHA256 recorded and MIT license checked in on branch. CPU46517951543 pending; dev96 not merged yet.

Next: verify dev96 regressions, merge; preserve exact original weights (tiny artifact/pinned upstream) and integrate one numeric core through existing expert ABI with independent task/transport mapping and neutral participation heads; compare matched population without/with constructed core, no topic-based routing, no parity solution in adapter, no forced participation. If the bounded P1 experiment fails, record failure instead of broadening to several models. Keep P0 incomplete elements visible, monitor dev95 archival verification. P2 Olmicro remains deferred.



## P1 continuation — 01.12.2026

- dev95 durable archive COMPLETE: main workflow46518065418 all eight jobs successful, draft release463973635 (not published); all six original 12,270,820,457-byte combined artifacts streamed, verified both material generation checkpoint manifests and actual member hashes, losslessly split into <=512MiB parts, uploaded, actual assets downloaded, exact original ZIP bytes reconstructed and compared. All six treatment histories and both generations with actual material weights retained. See [verified receipts](../evidence/v08-dev95-durable-archive-ci.json) and pins. Main CPU46518380495 green.
- dev96 merged b97bb05cf2f4cae0703bfd3a2cbe6716ceb22993 (PR83): real reference46517951721 161/161 exact logits and oracle answers, CPU46517951543 all four jobs successful. FP64 bounded published parity core is in main; full original context, semantic generality and hardware not accepted.
- dev97 PR84 candidate c86f628a9c0ea38b7fce69e8cccd823b614d9de9. Experimental LoopedPortCore binds original pinned artifact, exact uniform two-token alphabet and transport digest, same mapping on all ports, abstains on incompatible token segments; no task name/goal/port preference/answer in execution. Explicit opt-in admission in existing social population, neutral new heads, unchanged parents. Segment-specific recurrence counters with separate source identity; legacy workload contract preserved. Actual artifact ABI smoke46578517877 in progress, CPU46578517340 Linux 3.12/3.13 success, Windows and broad existing native regressions pending. Technical smoke uses all-active only to check transport and admission, not an emergence claim.
- dev98 PR85 candidate 4254a94b65a817ab4dfa2f5181e4e2b3b5ae9a8d (stacked on dev97). Continue **both actual dev95 no-birth controls** (2820 episodes) with exact dev88 original fragments, independently verify both dev95 material manifests and retention parity. Prespecified control vs additive constructed w0; same 224 mixed binary/text practice tasks, 32 per nonempty mask, seed, recall training policy and frozen latent instruction vectors. 56 fresh mixed tasks with balanced eight label triples per mask and bit lengths9–14 vs practice3–8; 56 prior independent material retention cases, both inference recall settings without shots. Held text reused from dev95 holdout (not used as training), not wholly new linguistic items. Numeric alphabet compatibility is explicitly programmed transport, not autonomous semantic mapping. Oracle sees full group output only; no central competency router, no forced held activation. Verify actual local self-activation, exploratory exposure, positive marginal contributions and joint positive contributions with other cores, paired independent gains/losses and logical recurrent work. Independent selection with dependencies_clear=False, no archival decision applied. Save exact WSP weights/license, original adapters, origin and both final histories in verified ZIP; restore exact states. Real workflow46578787100 (two histories) queued at last check, CPU46578787021 pending. No new competence result or main integration yet.

Next: verify dev97 actual artifact smoke and full regression suite; repair if needed. Confirm dev98 source parity, actual training/held receipts, both checkpoint uploads, same schedules and outcome before merge. If bounded test fails, document and decide whether one justified correction or P2. No further model imports, no claim of general latent ABI. Full autonomous learning, material structural reproduction, applied dependency-cleared selection and physical GPU residency remain open under P0/platform gates.



## dev98 verified result and P1 bounded decision — 01.12.2026

PR85 merged cc6c21f00b8300de9599b59f4c40d36bd3e78eea; recovery run46606635455 both jobs SUCCESS, CPU46606635469 SUCCESS. Initial run46578787100 failed at fixture-name shadowing, second46583858938 completed practice and independent evaluation and sealed both original checkpoints, failed only final restore because closure captured overwritten impulse SHA. Corrected recovery head3c2d28aa6c58a9cf991a59df61522840ab7eae1f recovered exact original artifacts (not retraining), verified all 224 receipts per branch, identical schedule and held hashes across histories, independently reran frozen evaluation, exact restored state. All four final branches have3044 episodes.

Actual control vs constructed:
- No-recall training: practice9 vs123/224, new core119 verified positive contributions,103 jointly positive with another core,191 self-activations,196 evaluations,5 shots. Held mixed no-recall3 vs24/56 (21 gains,0 losses), recall6 vs10 (5 gains,1 loss). Constructed actual held joint-positive24 without recall and7 with recall. Retention before36/33 (no-recall/recall), control13/16, constructed13/18.
- Recall training: practice14 vs94/224, new core85 verified positive contributions,77 jointly positive with another core,189 self-activations,194 evaluations,2 shots. Held mixed no-recall0 vs18/56, recall0 vs14 (18/14 gains,0 losses). Constructed held joint-positive16/13. Retention before37/31, control15/17, constructed17/19.
- Both independent selection recommendations PROTECT_CONTRIBUTION; no residency transition applied. New expert self-activated on all 56 mixed held cases in both histories and recall modes, but also 38 of56 old text tasks despite returning zero; activation discrimination not established. New competence and joint causal contributions replicated, not stable total preservation of existing competencies. Both controls and constructed arms suffered substantial prior text regression; the latter is no worse on aggregate than matched controls, but retention is not accepted. Recall can still harm new mixed scores; all-binary held cases failed despite successful direct core execution, so population coordination remains a bottleneck. No universal latent translation, autonomous semantic skill discovery, full autonomy or hardware acceptance. Explicit uniform two-token format bridge and preconstructed parity weights.
- P1 bounded integration/positive new-competence gate passed; retention/coordination remain open and must not be confused with full goal acceptance. Do not endlessly tune this benchmark. Start P2 only with Olmicro275M final checkpoint, first isolated original reference and recurrent/attention state parity, no automatic remote code, no further model expansion. Keep both dev98 constructed and control histories. Durable archival of two recovered original ZIPs pending; verify original weights and both histories by hashes. Original failed runs remain failed. Full evidence: ../evidence/v08-looped-wsp-population-ci.json.
