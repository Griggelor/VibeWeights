# dev104 — heterogeneous cold exposure (candidate)

## Root cause and scope

dev102 actual Olmicro: 11 / 15 learning evaluations, zero self-activation, zero frozen evaluations. The legacy cold-exposure lottery explicitly recognizes only `BlindFragmentCore`; admitted `LoopedPortCore` and `OlmicroPortCore` can participate in ordinary shots but cannot request the reserved existing cold slot. This is a structural asymmetry, not proof that exposure alone explains weak activation or readout competence.

Add opt-in `cold_shots="heterogeneous-distinct-exposure-v2"` for all three currently recognized experimental core families. This is technical eligibility, not a skill router. No new shot, reward, budget, competence ranking, port preference or forced held activation. Same 32 distinct own-learning evaluations / 4096 receipt window, inactive eligible resident set, unseen payload check, deterministic uniform seeded arbitration. No change to physical residency or selection. Existing `cold_shots=True` remains byte-compatible with the historical v1 policy, including its seed and replay identity; v2 has its own receipt policy identifier but deliberately shares the original lottery seed namespace, so identical eligible lists produce identical choices and the paired experiment isolates eligibility rather than an arbitrary seed change. Default remains off. Future experimental core types must be recognized at both admission and cold eligibility.

## Abnahme

Production scheduler tests with small native-family stand-ins verify eligibility, historical replay, policy mismatch, no extra slot, frozen rejection, duplicate input and saturation across the three families. Existing real native regressions remain independent. Next: read-only actual dev102 receipt diagnosis, then a matched real exposure comparison on both preserved histories, no reuse of prior held results as new independent generalization evidence. No claim of competence gain before results. Do not fit readout or tune threshold on dev102 held cases.
