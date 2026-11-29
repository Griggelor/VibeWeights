# dev63 candidate — crossed generation experience diagnostic

Base d51ea9ec58561e912e4906bd34bb8da4543caf62. The dev62 experience fixture used an odd circular offset between two alternating binary label lists. This accidentally couples the two output labels: only 01/10 pairs occur. This is a task-design confound, not evidence that the underlying learner intrinsically cannot learn both classes. Preserve original measured dev62 results; do not lower calibration, admission, or provenance gates.

Opt-in `--crossed-generations`: keep every input, exposure count, instruction, history seed, shot seed, candidate core and independent oracle unchanged, but within each 4-example block pair first and second ports with permutation (0,2,3,1) in first pass and (1,3,2,0) in second. Each phase has equal counts of all four label combinations; each first input paired once with each second-port label across passes. Labels used only by the authored offline test harness and independent verification, never by local perception, invitation, or shot choice. Record offered and eligible pair counts. Same initial and second-generation admission/final fixtures deliberately retained for a matched experimental comparison, not model selection or independent new benchmark. No final data used in learning. No new runtime policy, no claim of generalization or successful new generation until measured. If still insufficient, investigate fair novelty exposure and receipt coverage, not weaker gates. Three seeds, same source and strict second-generation procedure. CI pending.

Run `python scripts/probe_inner_learning.py --download-pinned-qwen3 --output generations --latent-history --multigeneration --crossed-generations --history-seed 7` (also19,41).

## Final CI and measured outcome

All nine workflows successful; merged PR46 at fcaf381e07ed45cf1cc191dae4ac2510628aeae0. Crossed pairs: qualifying receipts9/32/6 (47 total), one seed19 second-generation p1 admitted16/16 and reloaded; p0 rejected12/16; other histories insufficient. Final natural9/24 vs control10/24, rescue11/24 vs10/24. Not independent generalization or exact matched initial tensors. [Evidence](../evidence/v08-crossed-generation-ci.json).
