# VibeWeights — aktuelle Übergabe dev131 Kandidat

**Latest pointer (02.12.2026): dev131 integrated; dev132 workspace candidate.** dev129–131 all exact-head workflows passed (2+2+3); dev128 combined main CPU PASS. dev131 extended CPU suite all8 PASS. dev132 Q8 explicit workspace cap candidate, extended8/8 PASS and functional retention regression PASS; remaining gates pending. No actual Windows HIP/UMA, total peak cap or production admission. See [current continuation](DEVELOPMENT_CONTINUATION_DEV132.md).

**Latest integration:** dev128/PR116 merged at 57cfdbf7d2d8ddecb44d33abbd6a8ac32849cbf6 after all14 exact-head workflows SUCCESS. Main combined CPU run46984758070 pending/in progress at handover. PR117 retargeted to main, dev129/130/131 remain candidates; their successful real tests do not replace pending complete CPU gates. Next verify merge regression and exact-head CI before further merges.

## dev126–131 — Fortsetzung nach Wiederantritt, 02.12.2026

**Integrierte Codebasis dev127:** PR114/dev126 exact-head b5284407bba063945bbc8d5fd1c47135c26419fb merged 3c6f57b9f14321a1df37583c73e68a976acada1b; CI 46964899601, 46964899750, 46964899560 SUCCESS. PR115/dev127 head 3504970dff95fde6615e9ffac6acf7543e22a0ce merged 68a0fb291c90380e94e7c76b31a789943fe39614; CI 46966121390, 46966121166 SUCCESS. Combined main CPU 46980260848 SUCCESS. dev125/PR113 Q4 remains paused; Windows 3.12 local HTTP WinError10053 not proved harmless. No Q4 merge.

**dev128 [PR116](https://github.com/Griggelor/VibeWeights/pull/116)**: existing native population/residency/budget path, Q8NativePool with per-block source-bound identity, original-free reload, exact shared owned-payload counting, no hidden FP32 block fallback. FP32 embedding/readout remain. Q8 reproduction pathways explicitly excluded until material-aware implementations (FP32 full mutation preserved). Tiny real architecture and mixed CPU test [46982984248](https://github.com/Griggelor/VibeWeights/actions/runs/46982984248) job143828935303 SUCCESS, 1 resource test + 1 integration test; actual FP32 1,362,480,100 vs Q8 1,223,871,460 owned bytes, reduction 138,608,640 (10.173%). Shared blocks, exact reload and insufficient cap refusal; 12 matched frozen diagnostics, Qwen contributions identical24/24, Olmicro/WSP unchanged, both population arms0/12 verified. No learned population retention or hardware proof. Full five-stage CPU suite46982984037 SUCCESS; artifact15658848664 ZIP SHA256 3e0104aa3727f432128f951b86472b3f4b25ee3f0a71965c3606872bb86700b8.

**dev129 [PR117](https://github.com/Griggelor/VibeWeights/pull/117)**: append-only SQLite exact application checkpoint and explicit host-supplied immutable core/verifier binding; no new admission, no automatic artifact reconstruction or preparation. Actual separate-process WSP test [46983381582](https://github.com/Griggelor/VibeWeights/actions/runs/46983381582) job143830358042 SUCCESS, 2 tests passed; positive verified [-1,1,1], negative null, cold refusal, exact historical replay without oracle calls, new verified result after restart (4 oracle calls). Old checkpoint f6e9cb22ba67ea85e84dfed29b77bb14f972365627c501590aa0f08cb3e45e20 -> fb685c0c8f27f96e41dbcbd7d9548bcb5b33a943679604060c93f9edea07ecb3. Constructed parity reference, not new competence or full portable app.

**dev130 [PR118](https://github.com/Griggelor/VibeWeights/pull/118)**: fixed dev65 relational pretrained16-last FP32 readout reproduced with unchanged training/admission/historical gates. Same readout, Q8 all16 decoder blocks, new16 clean +16 shifted cases (8 underlying paired premises, correlated splits). Actual [46983822654](https://github.com/Griggelor/VibeWeights/actions/runs/46983822654) job143831955695 SUCCESS, retention-gate unit1 passed. FP32/Q8 clean15/16 each, shift16/16 each, lost0, gained0, prediction changes0; both predeclared minimum12/16 and zero-loss gates passed; exact original-free score reload. FP32 1,629,110,272 vs Q8 889,864,192 bytes incl embedding, excludes readout; 739,246,080 bytes reduction (45.38%). Positive bounded functional retention in one existing readout, NOT trained mixed population retention, no production admission, no generalization beyond tested family. No threshold tuning or Q8 training.

**dev131 [PR119](https://github.com/Griggelor/VibeWeights/pull/119)**: optional extended target suite 8 child stages incl Q8 mixed and WSP checkpoint save/restore, cross-bound reports, explicit Windows HIP gfx1151 gate. Historical 5-stage default preserved. First head 5d80979c5dadfbae9860e483db7f423a8d99820e corrected JSON newline on 566585d8d42dab5c468d9cad5facca8efd5ca852; only corrected-head CI counts. No actual Windows GPU, DXGI adapter/node telemetry, peak or physical UMA acceptance. Missing HIP arch property fails explicitly. Do not infer platform from device name.

**Exact-head CI snapshot at handover (not subsequent results):**
dev128/PR116 head 89c39bf852156ef8de6b85e962f5697e2b149df9: 14/14 workflows SUCCESS; none outstanding.
dev129/PR117 head 9e68270f248dba5748929e1b9dfa5ad0b3a5ce88: 1/2 workflows SUCCESS; 46983381324 in_progress.
dev130/PR118 head 05304f9515143da84cf47c5f5b9ae514a81708bf: 1/2 workflows SUCCESS; 46983822547 in_progress.
dev131/PR119 head 566585d8d42dab5c468d9cad5facca8efd5ca852: 1/3 workflows SUCCESS; 46984383930 in_progress, 46984383896 in_progress.

**Next:** finish exact-head CI and merge in order PR116 -> PR117 -> PR118 -> PR119, rebase/retarget stacked PRs to main once predecessors integrated, preserve tested source blobs and re-run combined regressions. Do not merge any failed/pending gate. Remaining P3: explicit named Q8 temporary tile/workspace cap without breaking v1 historical receipts, trained mixed-population retention (non-vacuous positive baseline), host-owned material acquisition/reconstruction and actual Windows HIP/UMA/DXGI/latency acceptance. Current host has no GPU/Strix Halo access; local network/Transformers unavailable, actual CI logs used instead. R1–R5 remain subsequent research; no new model imports or reopening P0–P2. Maintain durable reference retrieval before 2027-03-01.


## Weiterführende Dokumente

- [Aktive Roadmap](ACTIVE_ROADMAP.md)
- [Forschungsdossier](VibeWeights_Forschungsdossier_2026-12-02.md)
- [Ursprüngliche Fortsetzungsplanung](RESEARCH_CONTINUATION_2026-12-02.md)
- [Maschinenlesbarer CI-Snapshot](../evidence/v08-dev126-131-ci.json)
