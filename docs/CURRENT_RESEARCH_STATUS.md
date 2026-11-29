# Current research continuation — dev56 main / dev57 measured / dev58 candidate

29.11.2026. Main code through [dev54](https://github.com/Griggelor/VibeWeights/commit/09275d33e34588e9563924e594fa7310af36578f), PRs [33](https://github.com/Griggelor/VibeWeights/pull/33), [34](https://github.com/Griggelor/VibeWeights/pull/34), [35](https://github.com/Griggelor/VibeWeights/pull/35), [36](https://github.com/Griggelor/VibeWeights/pull/36) merged. dev54 code is in [PR 37](https://github.com/Griggelor/VibeWeights/pull/37) at 06bbc74cbae38f83ae2e7f4ff7eb1f12e6db8042; merged; real experimental result verified, all 14 CI workflows successful; CPU286/286 each Windows and Linux. Do not equate experiment acceptance with objective 1 acceptance. Package version metadata remains dev28 pending a consolidated release; no hardware acceptance or production chat migration.

| Round | Measured result |
|---|---|
| dev50 | Local ridge replay 42/72 vs SGD44/72; no default change; CPU283/283 x4 |
| dev51 | Two independently admitted real inner spans from latent usage receipts, 16/16 each including reload; CPU284/284 x4 |
| dev52 | Additive admission/old heads/restart worked; grown53/96 vs control44/96 exploration; final8/24 vs12/24 control; CPU284/284 x4; tiny35/35 x2 |
| dev53 | Old24-r16 44/72 vs wide48-r16 and r32 both48/72; onehot66/72; joint19/24 vs2/24 without recall; CPU284/284 x4 |
| dev54 | New verified removal counterfactual credit; all four arms before/neutral18/24; after legacy-block16/24 (46 calls), causal-block18/24 (40 calls), legacy-interleaved14/24 (36 calls), causal-interleaved12/24 (26 calls). Negative updates 0/32/0/29 respectively. Real CI passed; CPU286/286 each of four jobs. Legacy default unchanged. |

| dev55 | Linear34/72 vs quadratic28/72, onehot72/72, constants0. No recall34/30. More local capacity no gain; linear default unchanged. CPU288/288 x4. [Evidence](../evidence/v08-local-nonlinear-heads-ci.json) |
| dev56 | All six real inner candidates16/16 and reloaded; control54/108 both policies, grown38/108 legacy vs52/108 causal, calls252→196 vs144 control. CPU288/288 x4. [Evidence](../evidence/v08-causal-credit-replication-ci.json) |
| dev57 | Real readout experiment measured: sentiment clean11/12, challenge10/12 original vs11/12 and9/12 diverse; form clean12/12 both, challenge6/12→10/12 diverse, random control12/12 (not admitted). No promotion. CPU Windows pending at recording. [Evidence](../evidence/v08-readout-robustness-ci.json) |
| dev58 | Opt-in empty workspace random shots, matched frozen real histories; [PR 41](https://github.com/Griggelor/VibeWeights/pull/41), CI pending. No router or default changes. |

**Current code:** dev56 merged at e710c618464bf2e534d7e543f53b0fbbab72ae83; [dev55 PR38](https://github.com/Griggelor/VibeWeights/pull/38), [dev56 PR39](https://github.com/Griggelor/VibeWeights/pull/39). dev57 [PR40](https://github.com/Griggelor/VibeWeights/pull/40) at 33580ec0b6481646d04f11a809b8ec6402b5a361 (real result complete, CPU matrix pending); dev58 at 7568b583cc05c27b677a5df27ce5d9615054638c. Earlier code hashes above are historical checkpoints. All research results are limited to structured two-port tasks, repeated holdouts across seeds, no generalized capability or hardware claim.

Evidence: [dev51](../evidence/v08-latent-usage-ci.json), [dev52](../evidence/v08-latent-social-growth-ci.json), [dev53](../evidence/v08-latent-perception-rank-ci.json), [dev54](../evidence/v08-causal-peer-credit-ci.json). dev54 is an isolated one-seed structured two-port experiment. Do not compare its fresh holdout scores directly to dev52; the causal-block comparison is matched within dev54 only. All candidates retained strict task admission. No forced participation, global ranking or ideal expert labels.

## Next steps

1. Confirm final dev57 Windows CI and dev58 real/baseline CI; preserve results and merge only after verification.
2. dev56 supports causal credit for growth stabilization, not general growth benefit. Retain legacy default; investigate new-coalition interference and local activation/abstention, compare bounded exploration (dev58).
3. dev57 diversity improves one narrow sentence-form challenge, but random control did better and sentiment did not improve. Do not claim pretrained assimilation benefit for that task. Test broader domains where pretrained fragments demonstrably outperform matched random and embedding controls. Integrate receipt-derived diversity only after a positive controlled comparison.
4. Environment acceptance and target GPU/UMA, universal latent communication, autonomous semantic learning goal formation remain open. No fixed competence taxonomy, central cognitive router or destructive learning.

Working method: preserve existing contracts and evidence; add small opt-in slices with independent fresh holdouts and matched controls, do not relax gates, distinguish implementation/test success and experimental hypothesis. Read [vision](VISION_ARCHITEKTUR_v05.md), [emergent social heads](EMERGENT_SOCIAL_HEADS.md), [fragment assimilation](FRAGMENT_ASSIMILATION.md), [development log](DEVELOPMENT_LOG.md). dev54 contract in [candidate branch](https://github.com/Griggelor/VibeWeights/blob/dev54-causal-peer-credit/docs/CAUSAL_PEER_CREDIT.md).
