# ESA-1e — verified native route evidence and projection attribution

Original ESA1c PR821 head f241359d225654b7ca0d3e626df8ea78ffa70d88, native run49902905669 SUCCESS, full CPU49902905548 PASS. Native 12 tests passed; run and independent same-host cold each 36 full native forward calls. Original artifact17048306698 ZIP SHA256 71b9528ae6e53863502e3e3864c755e47be2401e195876ca2e545703e30116c5, CRC pass; report SHA256 95c5e0fa7c7ceaaaf99b515b5c5a48d3dbed03afbe6f6ab2951bc7f9367abe92; outputs file SHA256 c28f16dbc0786107539151d41cea55cedc96e470566c7f91c1f8429dd569c7ea; factors c24d4d3ade5322af2cec7a286b3469d914e7fdb42ccd0d47f60d0450b1e39c30. Independent local readback verified all 72 output tensors, five factor tensors, four prompt token hashes, license/notice and cold report identity. Recomputed 384 metric fields (226 discrete/null,158 floating point), zero differences on local host. Original cold receipt verified, not a local native regeneration.

| Relative update | Native projection delta cosine min/max | Native logits delta cosine min/max (defined) |
|---|---|---|
| .0001 | .002067/.007520 approx | .2275/.2489 approx (one undefined: zero direct logit delta) |
| .001 | .0628/.1996 | .2338/.4053 |
| .01 | .7915/.9218 | .7289/.8332 |
| .03 | .9653/.9891 | .8870/.9499 |

At .0001 the merged projection delta norm was 8–37 times the direct change (ratio differs from relative route difference; see original raw values). Neither route changed the top logit index across all 16 cases. This demonstrates numerical inequivalence, not a semantic advantage or a claim that direct application always preserves the intended change. Native activation rounding also matters.

## New prospective experiment

Read exact original ZIP by pinned SHA via GitHub API; independent tensor/receipt checks before native access. Reload exact Phi and recapture actual last-position projection input for each of four fixed prompts. Require exact original parent projection and logits. Recreate exact four original rounded child tensors, no fitting. FP64 bounded-row reference computes W*x, intended A(B^T*x), realized (C-W)*x, then compares explicitly rounded activation references with original factor and merged outputs. Separate material rounding, activation rounding and arithmetic route effects; these metrics are not additive error attribution and FP64->FP32->BF16 is not an exact real-arithmetic rounding oracle. Preserve inputs and exact hashes, native source untouched. Independent cold re-capture, four native forwards per phase. No new held questions, no semantic or target hardware claims. Original artifact must still be durably archived via project protocol.

All preceding ESA0 through ESA1d exact full CPU CIs pass. Source jobs in ESA1a remain active at preparation; source qualification and actual pooling not established. No P0/main/production changes.
