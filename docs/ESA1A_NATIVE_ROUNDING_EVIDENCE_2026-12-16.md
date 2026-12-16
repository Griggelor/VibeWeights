# ESA-1a — original actual Phi parent rounding result (2026-12-16)

Exact original head 3ab3003f0da8c5b7b3b05af5bce9f69572531ca2, [PR819](https://github.com/Griggelor/VibeWeights/pull/819), [run49901293632](https://github.com/Griggelor/VibeWeights/actions/runs/49901293632), job153788733423 SUCCESS. Native setup 9 focused tests passed (including independent Torch BF16 cast) in 1.57s. Actual frozen Phi source loaded at pinned revision and exact parent state d4d1de496bc82b45863554640a2f6ee89b01f03213d24c3de36a16c2c6ca64e2; last down projection model.layers.31.mlp.down_proj.weight [3072,8192], BF16 parent material identity 2962421eb5f815cb5ed7178fec05029200077a0884409a84e3eca02e3b2ebd3b.

Original artifact17047911876 downloaded; ZIP SHA256 2b1a789fa5cd2be8a5414170e3bfbd8318c30d29b746622e25fba2a64229a335, CRC pass; report SHA256 69f96dea71c9198989fffa0d255a995b2e387b24948fd040284a328f811c3056. LICENSE retained, SHA256 fa8235e5b48faca34e3ca98cf4f694ef08bd216d28b58071a1f85b1d50cb814d matches original model receipt; NOTICE.md present. Exact source shard hashes bc703090b63eda16f639fa4de7ac54635c23105ab1da2f6ec4d3403151d38ee6 and 7ff79b9d2d31076bac2663393451f6530f4fc8ca49b09002116c92c373dba983.

Fresh synthetic rank-four factor perturbations, actual frozen model BF16 parent; all 25,165,824 coordinates per case. Original chunkwise NumPy FP32+BF16 predictions bit-identical to full Torch FP32 GEMM+BF16 candidates in these four cases (not general kernel guarantee). Parent unchanged.

| Target relative norm | Actual relative error to D | Realized change | Annihilated coordinates |
|---|---:|---:|---:|
| .0001 | .9739229988 | .00003204510 | 24533343 |
| .001 | .7485089870 | .00087815152 | 19346535 |
| .01 | .1620860080 | .01011835165 | 4996311 |
| .03 | .0551463385 | .03004507723 | 1776513 |

This verifies the material boundary on actual model weights, not actual learned-factor semantics. Native capsule and lantern source jobs still fitting at snapshot, no source qualification or pooling. Independent forward-route study will reuse precisely these four synthetic child identities; no regrading or production change.
