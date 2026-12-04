# VibeWeights — aktuelle Übergabe dev158

## Integrated baseline
Main dev156 393afceb14191960fc26a001770f1f1e4f3a952b. PR144/dev155 corrected head f35ef5d2f5404ce3563ef73755ead48000682c7e all30 gates SUCCESS, merged21f6d3464e37dcf5c534507856c5b144eed6df1f. PR145/dev156 head90c24d702f9de16d47509f48c0e47653ae63edef both gates SUCCESS, merged393afceb14191960fc26a001770f1f1e4f3a952b. Docs main c1469183297e55850cf55d938309af35f4df4b54 records full dev155/156 results. dev155 stratified cost+directional recall after78 irrelevant exposures96/96 correct and exact membership,96 calls vs forced192; old ridge and online rare-first48/96. Interleaved old ridge also passes, no indefinite retention or default switch. dev156 all4 transfer screens negative; Qwen44/96, Olmicro61/96 native, no competent receiver in any split. See dev157 continuation/evidence, do not erase negative outcomes.

## dev157 actual frozen receiver diagnostic
PR146 https://github.com/Griggelor/VibeWeights/pull/146 head 0e6998b6fd20c511dfe2c0206df9008ebb3197a5. Fixed fresh seed157001, disjoint vocabularies and entity pairs from dev156;48 practice and96 held,3 splits32/16 pairs, same pinned Qwen first4 and Olmicro first5, three fixed mean/last/position pooled views, matching embedding controls, fixed ridge; no bridge fit. Actual run47312354169/job144970622180 SUCCESS for complete evidence. All6 full scientific screens false. Held case counts (holdout/lexical/template) and paired counts:
- qwen-mean: 17/18/19 cases; 5/3/3 complete pairs
- qwen-last: 16/17/16 cases; 5/1/0 complete pairs
- qwen-position: 18/16/14 cases; 4/3/1 complete pairs
- qwen_embedding-mean: 16/16/16 cases; 0/0/0 complete pairs
- qwen_embedding-last: 16/16/16 cases; 0/0/0 complete pairs
- qwen_embedding-position: 17/16/16 cases; 1/0/1 complete pairs
- olmicro-mean: 30/27/17 cases; 14/11/1 complete pairs
- olmicro-last: 27/26/17 cases; 11/10/1 complete pairs
- olmicro-position: 29/28/18 cases; 13/12/3 complete pairs
- olmicro_embedding-mean: 16/16/16 cases; 0/0/0 complete pairs
- olmicro_embedding-last: 16/16/16 cases; 0/0/0 complete pairs
- olmicro_embedding-position: 17/16/17 cases; 1/0/2 complete pairs
All3 Olmicro views pass both case/pair and embedding improvement gates for holdout and lexical OOD; every view fails template OOD. All Qwen native competence subgates false. Original dev156 repeat47312353894 SUCCESS. Technical targeted run executed two original dev156 unit tests, new dev157 tests covered by CPU suite separately. No proof mean is best overall or representation alone sufficient. New data different from dev156, not direct performance delta. Dataset 7426a99cf5d44b5540a775ce542258043d48b820d1314a6416cc34fa78273bad; prediction 441edf5f139c9c49becd47acb3e5e160906fb0f3f59b6a0c2c670804725ce915; features 4151b1756749415e69a566ff8d85035df7b2bf24f7b642c6c32aae7003757bfe; heads bb8963417216e8becd45fa9d1295a5138299efbe780adb0ab49acef580b77fc1; artifact15828574066 ZIP9df29387aa47b5345fe2a064b7b9078f62f025115cb9fc936c0f539587127cb8. 2128 tokens each,8512 Qwen/10640 Olmicro block-token visits. 
## dev158 equal-label grammar diversity
PR147 https://github.com/Griggelor/VibeWeights/pull/147 head 7d495c901f64fcc77bbd72d9215bf4cf1b2c0336, stacked on dev157. New semantic_template_diversity.py, probe_olmicro_template_diversity.py, tests/test_semantic_template_diversity_v08.py, workflow and docs. Fixed Olmicro mean pooled first5 FP32 pinned native, no extra layers/bridge. New seed158001 completely new entity vocab, prior dev156/157 fixture hashes checked. Matched24 semantic practice pairs with same premises' underlying order, query direction and labels,48 labels per arm. Single original grammar all24 pairs; mixed12 original and12 second grammar. Four separate held splits16 opposite-answer pairs each (128 cases): original, lexical OOD, second grammar only seen by mixed, third grammar unseen both. No practice pair overlap with held or old data, opposite answer lexical multisets equal, independent closed grammar parser. Frozen native/embedding-only/shuffled labels x single/mixed =6 arms, fixed prior ridge .1. Predeclared strict screen: mixed native >=24/32 and8/16 full pairs all4 splits, >=3 cases and strictly more pairs than both controls; unseen third template gain >=5 cases and2 pairs vs single; original/lexical retention within2 cases and1 pair. Same label budget, fixed mean chosen from existing baseline, no claim extra template coverage alone sufficient, no new model/import, no posthoc tuning or automatic promotion. Feature/head material pins and exact reload. Real47312935630, CPU47312935535 pending. 
## Latest gates
dev156 c1469183297e55850cf55d938309af35f4df4b54: 0/1 success; 47312660160 VibeWeights CPU CI: in_progress
dev157 0e6998b6fd20c511dfe2c0206df9008ebb3197a5: 2/3 success; 47312353991 VibeWeights CPU CI: in_progress; 47312353894 Real Qwen Olmicro unlabeled anchor transfer: success; 47312354169 Real frozen receiver competence and pooling controls: success
dev158 7d495c901f64fcc77bbd72d9215bf4cf1b2c0336: 1/2 success; 47312935535 VibeWeights CPU CI: in_progress; 47312935630 Real Olmicro equal-label template diversity: success
## Next
Check exact heads dev157/158 all3+2 gates and combined main/doc regression. If successful technical gates, merge sequentially (docs-only base comparison, expected heads). Record actual dev158 scientific result independently of CI. If receiver still fails new grammar, don't scale bridge without prerequisite; choose bounded new competence acquisition experiment, distinguish supplied syntactic prior vs weight learning. If full pass, replicate before new cross-space bridge. Other work: typed managed serial Graph/WSP activation workspace (dev152 actual transfer positive only supplied scalar anchors), actual harmful third expert stress, real novel competence gain full-weight evolution, no generic competence or autonomous lifecycle claims. P3 open actual Windows HIP gfx1151 hardware & DXGI physical UMA (unavailable), durable authorized Olmicro reference retrieval before2027-03-01, full FP32 material registry coverage, automatic lifecycle orchestration. No Q4 or production/Objective1 acceptance.

[Prior continuation](DEVELOPMENT_CONTINUATION_DEV157.md) · [Roadmap](ACTIVE_ROADMAP.md) · [Evidence](../evidence/v08-dev157-158-ci.json)


## dev158 actual measured follow-up (04.12.2026)

Real47312935630/job144972611234 SUCCESS for complete evidence,1 targeted test1.49s.200 unique encoded texts,48 labels per arm,128 held. All3 preregistered diversity gates FALSE. Per held split original/lexical/second/unseen third (32 each), complete pairs (16 each):
- single-native: 20/20/17/16 cases; 4/4/1/0 complete pairs
- single-embedding: 16/16/16/16 cases; 0/0/0/0 complete pairs
- single-shuffled: 13/17/18/16 cases; 1/2/2/0 complete pairs
- mixed-native: 17/17/21/17 cases; 2/3/6/1 complete pairs
- mixed-embedding: 16/16/16/16 cases; 0/0/0/0 complete pairs
- mixed-shuffled: 16/14/15/15 cases; 1/2/0/0 complete pairs

Mixed native improves second (seen) grammar17→21, but unseen16→17 only, and original/lexical20→17 each. No competent native arm in any held split under strict gate. No generalization or retention pass; not proof all curricula fail. Single/mixed matched at fixed small label budget; split-varying baseline from prior dev157 is not a direct performance delta. Dataset f37153ec54d7383fa4b13a7552d3f9be0c7cda942a6b1ba43388bf7218abfbde; prediction 8a0f089759a73d9e2fa3639d38e9f533ae0cd72aaa777f9c34663f0c521915e2; features 7ca0ebaafa24bbf13044a0904bba9d66e1afc2fe890f01c2df1627202f9ff121; heads a1fff6a8120c9d0059d2886f2d9667893f74911dd5ba30eeb7133b93fe2e5726; artifact15828853930 ZIP 86d4a0593ae7e88cd2bd26b37273d6a1fd96e4fc39247359d795c7d974570193. Work3164 tokens,15820 block-token visits,550987520 owned bytes. 

Latest workflow snapshot:
- 393afceb14191960fc26a001770f1f1e4f3a952b: 47312165549 VibeWeights CPU CI cancelled
- 941308e9e141df431baaa69cf0e6d38feef35b73: 47313141650 VibeWeights CPU CI in_progress
- 0e6998b6fd20c511dfe2c0206df9008ebb3197a5: 47312353991 VibeWeights CPU CI in_progress; 47312353894 Real Qwen Olmicro unlabeled anchor transfer success; 47312354169 Real frozen receiver competence and pooling controls success
- 7d495c901f64fcc77bbd72d9215bf4cf1b2c0336: 47312935535 VibeWeights CPU CI in_progress; 47312935630 Real Olmicro equal-label template diversity success

Do not infer combined main pass from cancelled older main CPU47312165549. Latest docs-only main regression separately gated. Next bounded competence acquisition with independent teacher-free new tasks and separate retention of prior competence, rather than enlarging unqualified transfer map. Keep frozen native baseline and distinct syntactic/embedding controls; do not silently make a parser the solution. Also continue typed managed serial Graph/WSP workspace as separate concrete positive route. Preserve all prior evidence.


## Final integration (04.12.2026)

All dev157 exact-head3 and dev158 exact-head2 workflows SUCCESS. Merged PR146 at11fd6d39563b35332bf70e212da9a14ddafeaa1b and PR147 at5fa03ad0faf1e49fc3b0b47e3a18aa561944b3c6. Base comparison docs/evidence/README only. Previous negative scientific gates preserved. Latest combined main CPU47314499017 separately gated. See dev160 continuation for new bounded additive learning and managed serial experiments.
