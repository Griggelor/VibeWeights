# Current research continuation — dev61 main / dev62 measured / dev63 candidate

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
| dev57 | Real readout experiment measured: sentiment clean11/12, challenge10/12 original vs11/12 and9/12 diverse; form clean12/12 both, challenge6/12→10/12 diverse, random control12/12 (not admitted). No promotion. CPU288/288 x4. [Evidence](../evidence/v08-readout-robustness-ci.json) |
| dev58 | Opt-in empty workspace random shots, matched frozen real histories; [PR 41](https://github.com/Griggelor/VibeWeights/pull/41), real CI completed: no shots30/72, empty1 46/72, empty2 32/72, unconditional1 16/72, unconditional2 2/72. 42 baseline empty cases, empty1 recovers16, no prior verified case lost; calls38→103. CPU289/289 each of four jobs; all 13 workflows successful. Merged. No router/default change. [Evidence](../evidence/v08-empty-workspace-ci.json). |

| dev59 | Frozen41/72, normal45/72, empty-learning49/72, unconditional45/72 natural after restart; rescue48/50/53/49. No initial activation22→10; adaptation221/288 vs123 natural. CPU289/289 x4. [Evidence](../evidence/v08-empty-learning-ci.json) |
| dev60 | Relation p16 admission16/16 final15/16 vs random/embedding8/16. Geography admission15/16 final15/16 vs7/8 controls. Arithmetic p16 final7/16 vs8/9 controls. No strict full signal or promotion. CPU289/289 x4. [Evidence](../evidence/v08-broader-competence-ci.json) |
| dev61 | All six first candidates strict16/16; grown unconditional/empty/hybrid final45/50/45 of108 vs control54, with rescue54/58/53 vs63; new final contributions26/0/14. Empty-only lowers realized shots but underexposes new experts. CPU289/289 x4, all seven workflows green; merged. [Evidence](../evidence/v08-combined-growth-ci.json) |
| dev62 | Opt-in generation-bound request requires verified positive new-expert contribution. Real three-history result: 69 verified receipts with positive new contributions (18/39/12), one second-generation candidate admitted16/16 and reloaded (seed19), second candidate rejected12/16, two histories insufficient. Second-generation growth vs control9/24 vs10/24 natural,11/24 vs10/24 rescue; no general gain. Linux290/290 x2, Windows pending. [Evidence](../evidence/v08-generation-derived-ci.json). [PR45](https://github.com/Griggelor/VibeWeights/pull/45). |

| dev63 | Crossed experience pairing correction (all four label combinations instead of anticorrelated pair confound); same inputs/seed/budget/admission, no policy changes. [PR46](https://github.com/Griggelor/VibeWeights/pull/46) CI running. |

**Current code:** dev61 merged at 4247613fda46738fbc74556e52142540b8becb53. [PR42](https://github.com/Griggelor/VibeWeights/pull/42), [PR43](https://github.com/Griggelor/VibeWeights/pull/43) merged. [PR44](https://github.com/Griggelor/VibeWeights/pull/44) dev61 code e2cce14b392e9d562d76a8b2e21ebb1d942c840b; [PR45](https://github.com/Griggelor/VibeWeights/pull/45) dev62 code d51ea9ec58561e912e4906bd34bb8da4543caf62. Historical evidence retained. All current social experiments structured two-port, not production hardware/Environment acceptance.

Evidence: [dev51](../evidence/v08-latent-usage-ci.json), [dev52](../evidence/v08-latent-social-growth-ci.json), [dev53](../evidence/v08-latent-perception-rank-ci.json), [dev54](../evidence/v08-causal-peer-credit-ci.json). dev54 is an isolated one-seed structured two-port experiment. Do not compare its fresh holdout scores directly to dev52; the causal-block comparison is matched within dev54 only. All candidates retained strict task admission. No forced participation, global ranking or ideal expert labels.

## Next steps

1. dev61 merged. Verify remaining dev62 technical CI and dev63 crossed-pair experiment. dev62 seed19 second-generation admission provenance independently verified in artifact; other histories insufficient. Preserve failures and paired fixture limitation; do not lower gates.
2. dev61 highlights tradeoff between fair exposure of novel experts and stable participation. Explore bounded, local novelty/uncertainty exposure with no central competence ranking; compare fixed hybrid and empty-only controls. Track actual verified marginal contributions, not shots alone.
3. dev60 reveals promising but not strict relation/geography competence. Improve native interface/readout using new independent fixtures and matched controls; only integrate genuinely admitted candidates, not hand-assigned labels. Arithmetic may require different fragment/representation.
4. Continue generation-derived evidence with strictly separated admission and evaluation, then broader task families; Environment and target GPU/UMA acceptance remain open. No destructive learning or central cognitive router.

Working method: preserve existing contracts and evidence; add small opt-in slices with independent fresh holdouts and matched controls, distinguish technical verification from experimental hypothesis. Read [vision](VISION_ARCHITEKTUR_v05.md), [emergent social heads](EMERGENT_SOCIAL_HEADS.md), [fragment assimilation](FRAGMENT_ASSIMILATION.md), [development log](DEVELOPMENT_LOG.md).
