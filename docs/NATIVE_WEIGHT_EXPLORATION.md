# dev91 — native copy-on-write random weight mutation

Base dev90 3776fec093ef05c6143ea6e2043358feb50af314. P0.2 follow-up: actual pretrained native decoder block rather than adapter-only weights. One uniformly selected block inside a fixed parent span plan; 5% RMS normalized FP64 noise, one FP32 rounding for every nonzero parameter tensor. Zero tensors unchanged. Rate-zero comparison shares all original blocks; mutated variant copies exactly one layer and references the base pool for every other layer. No original block references or weights change. Bounds, finite checks, per-tensor actual norms and owned payload bytes. Recipe binds pinned source, original and mutated tensor hashes, seed, torch version and exact plan; deterministic same-environment restore must match tensor hashes and outputs. No unverified execution of foreign code. Closing drops the private module reference, not a physical GPU memory measurement.

Scope: technical native-span experiment, not yet a BlindFragmentCore, population admission, semantic competence, autonomous mutation, quantized inference or GPU residency. Tiny actual decoder tests and real Qwen3-0.6B CPU pinned workflow compare original, zero-rate clone, 5% variant and reload. The native variant must be integrated into the shared residency and provenance lifecycle before actual population use; do not inject this unregistered span as an expert. CI pending. Same active P0 work, not an additional architecture.


## Verified integration

dev91 PR76 merged c1f6d07504756074f619bfbc01c06874c63cfea3, all four CPU jobs46510052246 and A0 46510053920 green. Actual one-block numeric COW run46510052403 already documented; technical precursor only.
