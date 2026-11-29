# Current research continuation — dev53 main / dev54 measured candidate

29.11.2026. Main code through [dev53](https://github.com/Griggelor/VibeWeights/commit/6bccf74684a407a7f47e51d8629b97dad4c9601b), PRs [33](https://github.com/Griggelor/VibeWeights/pull/33), [34](https://github.com/Griggelor/VibeWeights/pull/34), [35](https://github.com/Griggelor/VibeWeights/pull/35), [36](https://github.com/Griggelor/VibeWeights/pull/36) merged. dev54 code is in [PR 37](https://github.com/Griggelor/VibeWeights/pull/37) at 06bbc74cbae38f83ae2e7f4ff7eb1f12e6db8042; real experimental result verified, two Windows baseline jobs still running at recording. Do not equate experiment acceptance with objective 1 acceptance. Package version metadata remains dev28 pending a consolidated release; no hardware acceptance or production chat migration.

| Round | Measured result |
|---|---|
| dev50 | Local ridge replay 42/72 vs SGD44/72; no default change; CPU283/283 x4 |
| dev51 | Two independently admitted real inner spans from latent usage receipts, 16/16 each including reload; CPU284/284 x4 |
| dev52 | Additive admission/old heads/restart worked; grown53/96 vs control44/96 exploration; final8/24 vs12/24 control; CPU284/284 x4; tiny35/35 x2 |
| dev53 | Old24-r16 44/72 vs wide48-r16 and r32 both48/72; onehot66/72; joint19/24 vs2/24 without recall; CPU284/284 x4 |
| dev54 | New verified removal counterfactual credit; all four arms before/neutral18/24; after legacy-block16/24 (46 calls), causal-block18/24 (40 calls), legacy-interleaved14/24 (36 calls), causal-interleaved12/24 (26 calls). Negative updates 0/32/0/29 respectively. Real CI passed; Linux286/286 each; Windows pending at recording. Legacy default unchanged. |

Evidence: [dev51](../evidence/v08-latent-usage-ci.json), [dev52](../evidence/v08-latent-social-growth-ci.json), [dev53](../evidence/v08-latent-perception-rank-ci.json), [dev54](../evidence/v08-causal-peer-credit-ci.json). dev54 is an isolated one-seed structured two-port experiment. Do not compare its fresh holdout scores directly to dev52; the causal-block comparison is matched within dev54 only. All candidates retained strict task admission. No forced participation, global ranking or ideal expert labels.

## Next steps

1. Confirm final Windows CI jobs [46253588044](https://github.com/Griggelor/VibeWeights/actions/runs/46253588044). Record final technical status; merge dev54 code only after verification, preserve original code commit and negative/mixed results. Keep legacy default.
2. Replicate causal credit with multiple seeds and new instruction families; test local nonlinearity/semantic generalization to address abstentions separately from peer invitation credit. dev53 shows rank increase alone was ineffective.
3. Improve readout robustness independently (six one-hot cases had correct membership but wrong outputs); do not conflate this with routing. Broaden task families and unify real latent-growth and source-bound learning path.
4. Environment acceptance and target GPU/UMA, universal latent communication, autonomous semantic learning goal formation remain open. No fixed competence taxonomy, central cognitive router or destructive learning.

Working method: preserve existing contracts and evidence; add small opt-in slices with independent fresh holdouts and matched controls, do not relax gates, distinguish implementation/test success and experimental hypothesis. Read [vision](VISION_ARCHITEKTUR_v05.md), [emergent social heads](EMERGENT_SOCIAL_HEADS.md), [fragment assimilation](FRAGMENT_ASSIMILATION.md), [development log](DEVELOPMENT_LOG.md). dev54 contract in [candidate branch](https://github.com/Griggelor/VibeWeights/blob/dev54-causal-peer-credit/docs/CAUSAL_PEER_CREDIT.md).
