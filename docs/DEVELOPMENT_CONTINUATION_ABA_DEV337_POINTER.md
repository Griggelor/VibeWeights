# Current continuation — main dev262, ABA dev337, historical recovery measured (09.12.2026)

User-authorized Phi-4-mini-instruct remains prioritized. No production admission. Main cf0fe63916ae6bda45c62995df7b1927fe1c630e, CPU48352020684 SUCCESS. PR344 head23072a7c285e2fc4f7dda709c04e67fd251bb6a8 isolates original invalid historical workflows and prepares archive; CPU48354118656 still pending at snapshot, archive verification48354118769 SUCCESS (not durable main-only storage). Do not merge until exact head qualifies.

## Actual recovery closed
PR340 corrected head52cd4fb64471660e5c1957850de35cb1dfe8673c, actual run48355484121 SUCCESS. Root cause: documented GitHub jobs.<job_id>.env context excludes runner, which was used as runner.temp. Move setup into runner step with RUNNER_TEMP/GITHUB_ENV; empty cache remains fail-closed. Original research scripts byte identical. All three actual jobs executed. [Audit](../evidence/v08-dev258-263-264-recovery-audit.json).
- dev258: held28/48, negative direction0/16, unknown16/16, shuffled15/48, bag17/48, stress7/12; original gate FAIL. 
- dev263: held19/48 (other12, lexical3, operation1, combined3), bag15, context-shuffle3; stress5/16. Original gate FAIL. Mirrored lexical/operation bag collisions12/12 each, both contextual predictions correct3/12 and4/12. No qualification.
- dev264: targeted57/57 tests PASS. All stored score ranks, counts, metrics and file/ZIP hashes checked locally. No new native forward. Full CPU recovery48355483998 pending at snapshot.
- Next: reconcile dev263–266 against accepted PR344, preserve original workflow blobs but do not reintroduce invalid job-level runner context or temporary standard CI fallbacks. Record exact source deltas and explicit infrastructure differences. No speculative experiment reruns. Continue sequentially, not bulk merge.

## Phi
- dev333 PR339 actual48348864270 still in progress, no result artifact at snapshot. Both semantic gates remain unverified.
- dev334 final cache parity FAIL10/12, cold exact; previous final audit preserved. 
- dev335 CPU48352436337 SUCCESS across four profiles, fixture local learning and rollback only.
- dev336 final actual48352995638 SUCCESS, artifact16310431214, [final audit](../evidence/v08-aba-dev336-final-audit.json). Full-prefix 18/18 exact, exact cold result zero steps. CPU48352995657 and Granite cached regression48352995476 SUCCESS. Technical full-prefix qualification achieved; no cache equivalence.
- dev337 PR345 head83f3651b0898b71c1cf60859f99bb7a8a7b327e9, CPU48356082364 running. [Contract](https://github.com/Griggelor/VibeWeights/blob/83f3651b0898b71c1cf60859f99bb7a8a7b327e9/docs/DEVELOPMENT_CONTINUATION_DEV337.md). New local acquisition script, 40 practice/42 validation/64 held, two opposite-world learned adapters, 160 total local SGD steps prospective, exact base/zero/shuffled controls and abstention/unrelated retention, offline cold. No value text or world marker in recall. Independent prerequisite receipt intentionally absent; no actual training dispatched. Both dev333 absolute gates and final exact cold, source identity with dev336 and independently recomputed saved records required. If dev333 fails, retain original gate and diagnose; no training by waiver. No general knowledge, autonomy, assimilation or admission claim.
- New cohorts, SGD settings, and explicit full-prefix strategy are assistant implementation decisions. No native local model inference. Main-only durable archives through dev331 (41); later actual ZIPs are still Actions evidence until verified durable storage. Preserve recovery and later original archives when qualified archive workflow ready.

Historical docs on this branch refer to earlier snapshots; this is latest. No background work by assistant; GitHub Actions executes external jobs.
