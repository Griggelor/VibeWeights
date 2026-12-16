# ESA-0b — original matched-budget evidence (2026-12-16)

Exact experiment head 410c4bb37b5b9fcd66e01e340d35296f7dd38fce, [PR816](https://github.com/Griggelor/VibeWeights/pull/816), [run49888174990](https://github.com/Griggelor/VibeWeights/actions/runs/49888174990). Both focused jobs SUCCESS: Ubuntu 22 passed in .16s, Windows 22 passed in .33s, raw logs read. Each original JSON: 938 configurations, 5628 order-specific trials, 128 envelope entries. Both original ZIPs independently downloaded, SHA256 against Actions and CRC verified.

| Artifact | ZIP SHA256 | JSON SHA256 |
|---|---|---|
| 17041219632 Ubuntu | 30b0cd87024f8b51c999adb1ba36ab7541d5718e8e4aa3c0e6cecb765d0de32f | 9849d735ed6fad700f0e95cbd096d1855e26781dadcd9636654618779ea7b9e2 |
| 17041571248 Windows | 35397e101634732a21da859c1db1b674ec930e5b59da5cbf35542d1ecbef2e42 | 9acf14dcbaac46127bc37baa7144aac93ec8211db8d5ed0dbce1143c8f4785db |

Independent readback: exact same configuration identities, order permutations and retained bytes; 21042 arrival-step comparisons, maximum difference of any task error 1.3988810110276972e-14, zero differences >1e-8; maximum mean-final difference 1.0711980237998792e-15. **Not byte-identical**. Original retrospective envelope sorts by raw floating-point error, so effectively tied near-zero candidates can be selected at different ranks on different platforms. Preserve original; do not treat envelope rank choice as robust. Below compare identical fixed configurations instead.

## Bounded positive finding: twelve related tasks

All twelve synthetic deltas explicitly share the same 3-dimensional left/right spaces. Mean relative final Frobenius errors (Ubuntu; Windows equivalent within above bounds):

| Arm / rank | Retained bytes | Mean final | Max any arrival |
|---|---:|---:|---:|
| individual rank1 | 2016 | .5085074964 | .6688826013 |
| individual rank2 | 4032 | .1534620973 | .2643899519 |
| individual rank3 | 6048 | 7.50e-16 | 1.98e-15 |
| sum rank3 | 2112 | 1.88e-15 | 2.49e-14 |
| scatter rank3 | 3008 | 1.91e-15 | 5.56e-15 |
| sketch rank3, h6 | 2304 | 1.77e-15 | 4.23e-15 |

At ceiling 4096, individual rank2 loses 15.35% relative norm on average, while fixed rank3 shared representations preserve the deliberately shared low-rank family to numerical precision. Sketch retains 61.90% fewer bytes than exact individual rank3 (sum 65.08% fewer), on this tiny family only. At ceiling 2048 individual rank1 is better than eligible sum/sketch ranks. On small rank-one cancellation or drift, individual SVD remains cheaper. On rotated nonorthogonal drift, rank1 sketch rescue at 1008 bytes has .326711 mean error, not zero; individual rank1 at 504 bytes is exact. On rotated cancellation, even shared rank8 sum loses .258806 on average because signed sum fails to encode individual right spaces (8x12 ambient dimensions). No universal superiority. No native weight or semantic experiment, no peak-memory measurement.

## Implications

The useful region is a sufficiently large, genuinely shared low-rank population; do not force unrelated experts into one subspace. Compact sketch avoids dense persistent scatter but still starts from dense arrivals in ESA-0b. Next distinct hypothesis: factored arrivals, basis updates, projections and residuals using QR/small core SVD only, without allocating dense m*n material. Compare on the actual Phi projection dimensions using fresh synthetic factors (not historical private weights) before native integration. Maintain exact independent factor fallback. Full native contract remains [ESA1_NATIVE_CONTRACT.md](ESA1_NATIVE_CONTRACT.md).

Original CI artifacts not yet permanently archived by project release protocol. No production admission.
