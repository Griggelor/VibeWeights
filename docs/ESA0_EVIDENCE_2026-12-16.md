# ESA-0 — original numerical component evidence (2026-12-16)

Exact experiment head eccd3787165bc47dc1e0785afa51749c20f2ba69, [PR815](https://github.com/Griggelor/VibeWeights/pull/815), [run49887075650](https://github.com/Griggelor/VibeWeights/actions/runs/49887075650). Four focused Linux/Windows Python 3.12/3.13 jobs SUCCESS; Ubuntu 3.13 raw log 11 passed in 0.20s. Full CPU 49887075443 in progress at inspection. No production admission.

All four original ZIPs independently downloaded, SHA256 checked against Actions metadata, CRC checked, 108 rows each. Parsed JSONs identical, both Linux JSON files byte-identical; both Windows JSONs byte-identical; cross-platform raw files differ by CRLF only (3594 lines). LF-normalized SHA256 4408e092451bfec26b6628bdcf50d5821e9cae54cd953e6d2ad2e40d2d02165d. This is not a universal bitwise tensor/replay qualification.

| Artifact ID | ZIP SHA256 |
|---|---|
| 17041965780 Linux 3.12 | 8cf377e3ac1632db2c50e7842f2fbc6fdd2fad5eb87db5b3108a6dfd89d09bc1 |
| 17038644900 Linux 3.13 | a5c243cbe7e5107a234fed930be87153b37c490ac7fef30686b7a7abd3bf9bf4 |
| 17040438223 Windows 3.12 | d5dba40558522bcbdba79519f382b28e2e55556b3c8b7b0ce3f91961255a5342 |
| 17040418200 Windows 3.13 | 43ce0ca3ea5077bdd29c607900d652694116be6d42a34ffac2394086dde35916 |

Mean relative Frobenius final error across all 6 orders and 3 tasks; retained tensor bytes after third arrival (rank 1, residual rank 1 where enabled; excludes workspace/base):

| Arm | Cancellation | Drift | Mixed | Bytes |
|---|---:|---:|---:|---:|
| sum_none | .888889 | .555556 | .640859 | 144 |
| scatter_none | .333333 | .444444 | .751970 | 216 |
| sum_arrival | .555556 | .333333 | .338317 | 312 |
| sum_rescue | 0 | 0 | .125793 | 312 |
| scatter_rescue | 0 | 0 | .125793 | 384 |
| individual_svd | 0 | 0 | .199205 | 168 |

All rescue mixed max error .597614; individual SVD mixed max .597614. Scatter is worse than sum on mixed without rescue. Individual SVD is cheaper and equally exact for the simple rank-one cases; rescue has extra rank/cost on mixed. **No budget-matched superiority, no general forgetting guarantee, no whole SST reproduction, no native semantic result.** Positive component result: explicit counterexamples for cancellation and drift, bounded rescue can protect those cases. Next: non-diagonal/rectangular stress, matched byte ceilings, independent rank choices and cost reporting; no tuning on held behavior.

## Native material preflight (read-only metadata/identity inspection)

- dev473 [original run49174616575](https://github.com/Griggelor/VibeWeights/actions/runs/49174616575), artifact16701633467 ZIP SHA256 13fcd6497f05b522b5a1cacec9684abe2c2d79dc27994f629c58fa38d843a4e5; CRC pass. Granite 3.1 1B-A400M instruct revision 0da7a48b0276d500ce5922fd2b33944091fc6c09, parent state 850614257887a55da24a68821772f057b1919d83f97b84b3a8552b215b142f4e. Child-a BF16 rows 52x1024, child-b 49x1024, I64 index vectors. Files are replacement rows, not deltas; exact pinned parent rows required before analysis. Original semantic gate negative (1/8 held each; explicit 2/8,3/8); not positive competency sources.
- dev643 [original run49722812390](https://github.com/Griggelor/VibeWeights/actions/runs/49722812390), both native jobs success. Ribbed artifact16983141870 downloaded and CRC/ZIP SHA verified 9e0dae93b40c1c6f6a9c896b8cbcc5698b332221e18c7a7b632a4328dec1bd92. Dotted artifact16971272516 metadata available, not downloaded in this preflight. Ribbed source microsoft/Phi-4-mini-instruct revision cfbefacb99257ffa30c83adab238a50856ac3083, parent state d4d1de496bc82b45863554640a2f6ee89b01f03213d24c3de36a16c2c6ca64e2; two full replacement BF16 matrices 3072x8192 (last MLP down_proj), two 4x8192 FP32 bases. Parent and candidate are not aligned deltas until exact parent subtraction; BF16 merge may introduce additional rank. Original ribbed held conditional parent/aligned/contrast 3/4,0/4,4/4; retention 4/4 each; contrast recall 1/2. These are historical outcomes, not ESA results.
- Crucial authorization boundary: dev643 bundle explicitly scopes original lessons to a private fictional owner, global_sharing=false; original grants cannot be generalized to cross-owner weight mixing. Do not copy/mix historical private-scope material or journals into ESA. New explicitly consented, public synthetic same-parent material is preferred. A new ESA native study must separately verify source license, exact original parent and scope/permission, use untouched material and no held adaptation. No source weights redistributed here.

Archive boundary: original CI artifacts were read back locally; no permanent draft-release archive claim. Preserve original run and ZIP IDs; durable archive via existing project protocol after exact integration.
