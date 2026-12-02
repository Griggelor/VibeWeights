# dev131 — extended target-device diagnostic (candidate)

**Integrated:** PR119 corrected-head all3 SUCCESS; extended reference run46984383896 all8 PASS; merge 6a0c1bab0f535a3437c91e71c96dceebe3e528ac. dev132 candidate extends mixed Q8 workspace proof; actual Windows HIP and DXGI/physical UMA remain open.

Preserve old five-stage default. Optional --extended performs same five stages plus real Q8 mixed population and separate process save/restore; cross-binds both mixed reports and checkpoint receipts. Explicit --require-strix-halo additionally requires --require-windows, --extended and explicit cuda:N, then actual Windows HIP architecture gfx1151 from Torch properties. Missing architecture metadata fails closed rather than guessing by marketing name; CPU reference does not claim GPU acceptance. No automatic driver installation or fallback. Backend and host telemetry remain separate, not physical UMA evidence. DXGI adapter/node mapping and QueryVideoMemoryInfo sampling remain a separate unresolved task; no naïve sum of host RSS and GPU allocator.

Use the same pinned materials and dependencies documented in TARGET_DEVICE_SUITE.md, then run in PowerShell:

    python scripts/probe_target_suite.py --require-windows --require-strix-halo --extended --device cuda:0 --budget-bytes 2147483648 --olmicro-data olmicro-data --olmicro-reference reference --wsp-source upstream --output target-gpu-extended

The example cap is persistent owned weight payload only; use sufficient measured headroom. New output path, keep logs and suite.json on error. Actual Windows/Strix Halo device still unavailable in CI; extended CPU reference workflow is an independent technical proof. Real Q8 functional retention (dev130) is separate; no claim of target performance or learned population improvement. CI pending.
