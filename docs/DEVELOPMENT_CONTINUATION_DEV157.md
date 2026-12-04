# VibeWeights — aktuelle Übergabe dev157

## Integrated baseline
Main dev156 393afceb14191960fc26a001770f1f1e4f3a952b. Corrected dev155 PR144 head f35ef5d2f5404ce3563ef73755ead48000682c7e all30 exact-head gates SUCCESS, merged21f6d3464e37dcf5c534507856c5b144eed6df1f; dev156 PR145 head 90c24d702f9de16d47509f48c0e47653ae63edef both workflows SUCCESS, merged393afceb14191960fc26a001770f1f1e4f3a952b. Exact base differences only docs/evidence/README. Prior docs-only main9a90db5a05333a13bd6255e19e35d56432d73e5c CPU SUCCESS. Combined main CPU47312165549 separately gated. Preserve historical dev155 initial allowlist failure in evidence. Prior dev153/154 and all earlier outcomes in dev156 continuation.

## dev155 actual rare-needed retention
Corrected real47287575618/job144887867059 SUCCESS,2 tests1.74s. Fixed seed155001,2850 prior excluded,264 fresh graphs,96 practice (6 both/78 graph/6 parity/6 neither),96 balanced held,12 histories and36 arms. Existing native material frozen and all-active practice. Directional self credit, legacy/cost invite; online vs32-window ridge vs bounded512-scan max16 distinct per sign equal sign-weight ridge, no threshold change.
Recall ON (correct/96, exact participants/96, calls, unnecessary, missing):
- interleaved_online_legacy: 96,24,192,96,0
- interleaved_online_cost: 64,24,112,48,32
- interleaved_ridge_legacy: 96,48,144,48,0
- interleaved_ridge_cost: 96,96,96,0,0
- interleaved_stratified_legacy: 96,48,144,48,0
- interleaved_stratified_cost: 96,96,96,0,0
- rare_first_online_legacy: 96,24,192,96,0
- rare_first_online_cost: 48,24,96,48,48
- rare_first_ridge_legacy: 96,24,192,96,0
- rare_first_ridge_cost: 48,24,96,48,48
- rare_first_stratified_legacy: 96,48,144,48,0
- rare_first_stratified_cost: 96,96,96,0,0
Recall OFF (same both invitation policies):
- interleaved_online: 64,24,112,48,32
- interleaved_ridge: 96,96,96,0,0
- interleaved_stratified: 96,96,96,0,0
- rare_first_online: 48,24,96,48,48
- rare_first_ridge: 48,24,96,48,48
- rare_first_stratified: 96,96,96,0,0
Forced96 correct,24 exact,192 calls,96 unnecessary. No unsupported release. Stratified cost passes both orders without excess calls. Old ridge passes interleaved but fails rare-first, so new rule specifically improves retention after78 irrelevant exposures, not all regimes. No indefinite memory (512 scan), ambiguity resolution or default change. Dataset 0e7864f3b50c8aa560aff2d818ef8a2ae940c99ab28771bd3830915fdd9a4745; diagnostics ef16acf31f3b920e50dec090baa5a298ab7ebdc243485393145ea193ae1f194e; artifact15819186833 ZIP 425dd8274017157a280d4620d3d1facc6cdbf46aed87e27b1271d0e6ec644f37. No actual harmful third expert stress yet.

## dev156 actual negative transfer
Real47288067160/job144889486396 SUCCESS,2 tests1.35s. All14 arms complete and all4 scientific screens false. Both native receiver competence gates false for every held split. Qwen44/96 native, Olmicro61/96 native. Per arm held correct in order holdout/lexical OOD/template OOD (32 each), then complete pairs (16 each):
- native-qwen: 12/16/16 cases; 1/1/0 pairs
- native-qwen_embedding: 16/16/16 cases; 0/0/0 pairs
- native-olmicro: 20/23/18 cases; 5/7/2 pairs
- native-olmicro_embedding: 16/16/16 cases; 0/0/0 pairs
- qwen-to-olmicro-ridge: 16/16/16 cases; 0/0/0 pairs
- qwen-to-olmicro-relative: 16/16/16 cases; 0/0/0 pairs
- qwen-to-olmicro-wrong-anchors: 16/16/16 cases; 0/0/0 pairs
- qwen-to-olmicro-random: 16/16/16 cases; 0/0/0 pairs
- qwen-to-olmicro-embedding: 16/16/16 cases; 0/0/0 pairs
- olmicro-to-qwen-ridge: 16/20/15 cases; 4/4/4 pairs
- olmicro-to-qwen-relative: 13/24/16 cases; 4/8/0 pairs
- olmicro-to-qwen-wrong-anchors: 17/17/17 cases; 1/1/3 pairs
- olmicro-to-qwen-random: 16/14/16 cases; 0/0/0 pairs
- olmicro-to-qwen-embedding: 16/16/16 cases; 0/0/0 pairs
Olmicro->Qwen relative lexical OOD24/32,8/16 pairs, above controls, but no native receiver gate and no all-split pass. Both Qwen->Olmicro actual bridges chance-level48/96,0 full pairs. Do not equate any single split gain with transfer. Scope pooled frozen features and supplied paired text anchors sharing grammar; no raw hidden-state stitch, general semantic ABI or cooperative competence. No extra MLP/orthogonal bridge tuning until native competence established. Dataset 3ec84b5973b3cb5b79ef62fb676fd49f14b3b1cf2beffae0dbc1f3cc1d846a49; prediction 1db7c594c55779d69c508f7eedd029d6b9dd7edbb367e846feae79c7f41588bc; feature material ba4c3561a7b5315b1e427222f1f77d7b93395c4370696b6e68638ff96ad084ab; bridge/head material 2cf0663ac5d8e8d04ad39a114b5ca693d534d2a1dc59f00bb782598f88f9891f; artifact15819870380 ZIP 02a5949fb6c8f3db6366eb1190369f50c87f20821c1e5522373a682544131870. Owned Qwen874024960 bytes, Olmicro550987520;3288 tokens each and13152/16440 block-token visits respectively.

## dev157 receiver competence isolation
PR146 https://github.com/Griggelor/VibeWeights/pull/146 head 0e6998b6fd20c511dfe2c0206df9008ebb3197a5. New semantic_receiver_probe.py, probe_frozen_receiver_competence.py, tests/test_semantic_receiver_probe_v08.py, workflow/docs. Original semantic_transfer_protocol.generate defaults preserved via generate_with, exact dev156 hash checked. New fixed seed157001 and fully disjoint entity vocabularies,48 practice cases (24 pairs),96 held (16 opposite-answer pairs each holdout/lexical/template OOD). Independent closed grammar verifier, paired same word multiset. The 64 unused anchors remain in fixture envelope but are not encoded/fitted in this diagnostic. Same pinned Qwen first4 and Olmicro first5 native blocks, same fixed ridge training and CPU FP32 native weights. Three fixed views: token-L2 mean, last token, three contiguous token bins normalized independently then concatenated (no grammar parser or relation feature in runtime). Each has matching embedding-only control,12 arms total. Position mode 3x feature width; record cost, feature/head material hashes and exact reload. Strict per split >=24/32 cases and >=8/16 full pairs, >=3 correct cases and strictly more complete pairs than corresponding embedding control. No anchor fitting, new model, more layers, tuning on old held data or automatic promotion. Public development data not private final. Workflow47312354169 real, original dev156 regression47312353894, CPU47312353991. Note targeted real workflow executes original dev156 unit tests, new dev157 tests are in CPU suite; do not claim new targeted test count from old suite. Actual results pending at snapshot.

## Current gates
dev156 393afceb14191960fc26a001770f1f1e4f3a952b: 0/1 success; 47312165549 VibeWeights CPU CI: in_progress
dev157 0e6998b6fd20c511dfe2c0206df9008ebb3197a5: 1/3 success; 47312353894 Real Qwen Olmicro unlabeled anchor transfer: in_progress; 47312353991 VibeWeights CPU CI: in_progress; 47312354169 Real frozen receiver competence and pooling controls: success

## Next
Check exact dev157 three gates and combined main/doc regression. If any native receiver passes, independently replicate on new disjoint examples before bridging; if none, inspect signal/feature/receiver task design, no blind scaling. Continue bounded actual harmful expert stress and eventual managed serial graph/WSP workspace with typed provenance, revision, validity and explicit budgets, not central cognitive routing. Actual novel competence gain through full-weight evolution still open; dev154 two cycles archived all duplicates/degraded children, no depth2. P3 open actual Windows HIP gfx1151 hardware & DXGI physical UMA (unavailable), durable authorized Olmicro reference retrieval before2027-03-01, full FP32 material registry coverage and automatic lifecycle orchestration. No Q4, no production or Objective1 acceptance. 

[Prior continuation](DEVELOPMENT_CONTINUATION_DEV156.md) · [Roadmap](ACTIVE_ROADMAP.md) · [Evidence](../evidence/v08-dev155-157-ci.json)


## Measured follow-up
Real47312354169/job144970622180 SUCCESS. All12 arms complete; all6 full scientific screens false. Olmicro mean30/27/17, last27/26/17, position29/28/18 correct of32 per holdout/lexical/template OOD. Each Olmicro view passes both original and lexical OOD case/pair/control gates, none template. Qwen no full competence. This suggests template generalization limitation rather than sole mean pooling defect, not proof no representation can work. Actual feature/head and dataset/prediction pins in evidence. Original dev156 regression47312353894 SUCCESS. dev158 next fixed equal-label grammar diversity, not blind bigger bridge. See dev158 continuation.
