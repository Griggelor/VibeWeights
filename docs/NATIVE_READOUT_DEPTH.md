# dev65 candidate — native readout depth and pooling

Base 49a5c6f4c563b95020b673249622fdb1a52c10ae. dev60 relation/geography showed pretrained contribution but no strict final signal. Compare already supported mean token-L2 vs last-token L2 native readouts at 16/24 decoder blocks, with same-depth random controls and embedding-only controls per pooling. Fixed original dev60 train/admission data and optimizer/conditioning; all 30 fits complete before new evaluation. New 16 clean and 16 paraphrased/format-shifted cases per domain, paired semantic cases with disjoint entities/operands from all dev60 data; clean/shift are correlated, not 32 independent facts. No data tuning against old final errors, no runtime changes, no automatic promotion. Strict signal requires 16/16 independent original admission and both new tests, verified reload and better results than both same-pooling matched controls on each. All failures and signed margins retained. 24-block prefix still not full decoder; no GPU or general logic/factual/arithmetic claim. CI pending.

Run `python scripts/probe_native_readout.py --download-pinned-qwen3 --output native-readout`.

## Actual result

Strict signal relation pretrained16-last: admission/clean/shift16/16 and reload; random-last7/8, embedding-last8/8 (clean/shift). Mean16 clean16 shift8. Geography14/14 clean/shift (original admission16/16), no strict final signal. Arithmetic no strict signal. All2 workflows successful; [evidence](../evidence/v08-native-readout-ci.json).
