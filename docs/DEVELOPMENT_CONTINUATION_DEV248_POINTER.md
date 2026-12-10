# Current continuation pointer — dev245–248, 07.12.2026

This document records the current research frontier without pretending stacked candidates are integrated into main. Main runtime remains dev218 until sequential reconciliation and exact-head acceptance. Historical README/status headers describe prior dev244 snapshot; synchronize all three canonical headers when integrating the next round. No package version change.

| Stage | Exact head | PR | Evidence |
|---|---|---|---|
| dev245 K1 experience index component | 822d3bf45c2cc6e47a9bcd7ec4c8713feefe7353 | [#251](https://github.com/Griggelor/VibeWeights/pull/251) | [CPU CI 47932821789](https://github.com/Griggelor/VibeWeights/actions/runs/47932821789) SUCCESS all four Windows/Ubuntu x Python3.12/3.13 jobs; Ubuntu3.12 log 591 passed in 100.55s. Full K1 production attribution/calibration still open. |
| dev246 real frozen language baselines | 134036f784c6824c6193693c7cd7a19b38ca8543 | [#252](https://github.com/Griggelor/VibeWeights/pull/252) | [Actual model workflow 47933258030](https://github.com/Griggelor/VibeWeights/actions/runs/47933258030) both jobs SUCCESS as execution; 20 actual LLM calls, 4/4 exact isolated original-interface block replay, 0 accepted extraction, no full DL1, no weight updates; regular CPU CI 47933257998 SUCCESS. |
| dev247 K2 guarded admission/conflict component | d75867b09484505d25b8f3da7b55c839b4ed67fa | [#253](https://github.com/Griggelor/VibeWeights/pull/253) | [CPU CI 47933700982](https://github.com/Griggelor/VibeWeights/actions/runs/47933700982) pending at snapshot. Legacy raw store semantics unchanged; migrate productive call sites before full K2. |
| dev248 actual baseline evidence and cross-family prefix bridge experiment | 9a8b7f49bd6c8759a034a58ad28c24cd3bde2de4 | [#254](https://github.com/Griggelor/VibeWeights/pull/254) | [Actual transfer workflow 47934572780](https://github.com/Griggelor/VibeWeights/actions/runs/47934572780) both directions completed as execution SUCCESS, scientific transfer FAIL (24/48 each); [CPU CI 47934572669](https://github.com/Griggelor/VibeWeights/actions/runs/47934572669) pending. |

## Exact continuation documents
- [dev245](https://github.com/Griggelor/VibeWeights/blob/822d3bf45c2cc6e47a9bcd7ec4c8713feefe7353/docs/DEVELOPMENT_CONTINUATION_DEV245.md)
- [dev246](https://github.com/Griggelor/VibeWeights/blob/134036f784c6824c6193693c7cd7a19b38ca8543/docs/DEVELOPMENT_CONTINUATION_DEV246.md)
- [dev247](https://github.com/Griggelor/VibeWeights/blob/d75867b09484505d25b8f3da7b55c839b4ed67fa/docs/DEVELOPMENT_CONTINUATION_DEV247.md)
- [dev248](https://github.com/Griggelor/VibeWeights/blob/9a8b7f49bd6c8759a034a58ad28c24cd3bde2de4/docs/DEVELOPMENT_CONTINUATION_DEV248.md)
- [Actual two-model baseline evidence](https://github.com/Griggelor/VibeWeights/blob/9a8b7f49bd6c8759a034a58ad28c24cd3bde2de4/evidence/v08-dev246-two-model-baseline-actual.json)

## Next actions (in order of available evidence)
1. Actual dev248 artifacts retrieved: both exact 4-layer prefixes reproduced (8/8), original weights unchanged, donor readout 48/48 Qwen and 45/48 Smol; transferred 24/48 in both directions, shuffled 19/48 and 24/48, constant 24/48. Both preregistered transfer gates FAIL. Verified archive CRC/SHA256, per-case score recount, Environment agreement and learned safetensors hashes/shapes. [Actual audit](../evidence/v08-dev248-cross-family-prefix-bridge-actual.json). Next new hypothesis: diagnose representation/tokenization/anchor-domain mismatch and compare alternative layer/pooling representations on fresh cohorts before further learning. Do not tune against the measured cohort.
2. Check regular CI exact heads dev246–248, fix failures before integration. Reconcile dev219–248 sequentially into main, not a bulk merge of the stacked research branch. The current context did not have prior local source archives; GitHub connector read/write worked, container GitHub DNS did not.
3. Improve the language extraction transport (strict exact single JSON object, optionally explicitly versioned single fenced object, duplicate key refusal, no example entity leakage); validate on a fresh preregistered cohort, do not retroactively change dev246. Consider a stronger small open checkpoint only as justified by actual language performance and licensing; preserve Qwen and Smol fragments for L2. Full free-language DL1 remains open.
4. Production K1 attribution and K2 proposal/conflict migration on existing ledger, no second memory stack. Defer numeric confidence formula until independent calibration measurements.
5. Native latent cooperative integration, model-offline tests, further assimilation only on evidence, DL2–4, physical target hardware and Objective1 acceptance. No repeat of closed bounded numerical graph sequence without new hypothesis.

User asked for ongoing repository documentation and assimilation of additional models; every candidate has a continuation document. No final release or autonomous/general intelligence claim.
