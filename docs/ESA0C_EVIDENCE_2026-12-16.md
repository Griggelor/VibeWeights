# ESA-0c — original factor-space evidence and continuation (2026-12-16)

Exact experiment head 4157f0ca613973a5a94427dcb98595f73199f106, [PR817](https://github.com/Griggelor/VibeWeights/pull/817), [run49888827743](https://github.com/Griggelor/VibeWeights/actions/runs/49888827743). Both focused jobs SUCCESS: Ubuntu 28 passed in .27s, Windows 28 passed in .56s, raw logs read. Each report has 16 trials. Both original ZIPs independently downloaded, SHA256 against Actions and CRC verified.

| Artifact | ZIP SHA256 | JSON SHA256 |
|---|---|---|
| 17041531648 Ubuntu | f748581d1af8d971597983636acfb5ccdb77ebe371fd55731eb20d1634216d13 | cb29d16b5ce2b29a23981bbf44e254680894b2fddb9037e8d5b52b8f124eea53 |
| 17039439951 Windows | 0f426b1a39510c284990b3737621b7ab71780602fec029692436b4bc51ff2bba | 5e3e33901e1fe7f427067521a3dc0ced8b9ac8d31f3686df3d3e16d3a0f28a0f |

Independent cross-platform readback: exact cohort/order/arm/retained bytes; 792 per-task step errors compared, maximum absolute difference 4.829470157119431e-14, zero differences >1e-8. Not bitwise identical. Instrumented test at Phi down_proj dimensions intercepts SVD inputs, max side <=32; all synthetic. No native parent or GPU data involved.

Ubuntu original results (Windows within bound):

| Cohort | Arm | Retained bytes | Mean final error | Max final error |
|---|---|---:|---:|---:|
| shared_12 | sketch4 | 722432 | 6.48e-15 | 1.20e-14 |
| shared_12 | sketch8 | 1082880 | 6.76e-15 | 1.13e-14 |
| shared_12 | sketch8_rescue4 | 5408640 | 1.78e-15 | 2.89e-15 |
| shared_12 | individual4 | 4325760 | 1.03e-15 | 1.59e-15 |
| independent_6 | sketch4 | 721664 | .7179369491 | .9999975796 |
| independent_6 | sketch8 | 1082112 | .7184949371 | .9999961246 |
| independent_6 | sketch8_rescue4 | 3244992 | .0224979278 | .0538121141 |
| independent_6 | individual4 | 2162880 | 1.33e-15 | 1.81e-15 |

Fixed rank4 sketch h4 uses 83.30% fewer retained logical bytes than independent rank4 SVD for the deliberately shared 12-task synthetic family; h8 74.97% fewer. No ambient dense delta/covariance constructed in factor implementation. This is not a GPU or peak memory benchmark. Rescue on shared family costs more than individual factors and is unnecessary in this test. For independent tasks, forced rank4 sharing is destructive; rescue improves error at greater cost than exact independent factor storage, so preserve independent fallback and allow multiple cohorts. No universal superiority. No full SST replication, native model transfer or semantic qualification.

## Continuation and integration discipline

Research stack separate from existing P0: [PR815 ESA0](https://github.com/Griggelor/VibeWeights/pull/815) -> [PR816 ESA0b](https://github.com/Griggelor/VibeWeights/pull/816) -> [PR817 ESA0c](https://github.com/Griggelor/VibeWeights/pull/817). Read [initial contract](EVOLUTIONARY_SUBSPACE_ASSIMILATION.md), [ESA0 evidence](ESA0_EVIDENCE_2026-12-16.md), [ESA0b evidence](ESA0B_EVIDENCE_2026-12-16.md), [native contract](ESA1_NATIVE_CONTRACT.md), and this file. Keep original run identities, failures and exact historical parent references. CI at evidence-document commits and exact combined integration bases must separately pass; no bulk merge, no release/archive claim. Original CI ZIPs independently read back but permanent draft-release archive pending.

Next material work: rounding-aware boundary (intended rank-k factors vs actual BF16 parent/child delta, exact source pins, bounded chunkwise audit and no hidden replacement-row/delta confusion); then fresh explicitly pooling-authorized positive native source controls per ESA1 contract. Do not mix historical private-scoped weights/journals or treat earlier negative dev473 source as competent. Select shared vs independent representation by predeclared practice-only numerical suitability and actual bytes, not held semantic answer selection. Evaluate real native reconstructed and recombined children and their independent cold outputs before any architecture integration. The current research P0 remains undisturbed: dev660 native run49883231768 and dev656 native run49882097081 pending at last observation. No automatic production admission.
