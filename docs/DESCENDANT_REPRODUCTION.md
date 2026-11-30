# dev85 candidate — reproduction from post-checkpoint experience

Stacked on dev84 candidate c786fdf33934859eeeb41c0a8d3b2bab63d407b6; independent real continuation pending dev84 success. Add optional after_episode on local consolidation requests. It binds the checkpoint boundary to an exact persisted receipt (session, episode, spec and receipt hash; historical population revision checked), limits evidence to strictly later rows and requires the same original sixteen distinct verified examples, disjoint positive marginal contributors and exact independent calibration. Validation on reload rechecks the boundary and every training/calibration receipt. Legacy proof format and policy are unchanged when no boundary is requested.

This is a technical prerequisite for further generations, not an already reproduced child. The next actual run will use the portable dev84 checkpoint and the same two branches, request from previously evolved participants only, keep all parent identities and heads, stage only calibrated candidates and compare matched continuation with and without each newly admitted child. Abstention is a valid result. No production promotion, selection change, oracle-guided routing or forced membership.

## Actual verification — 30.11.2026

dev85 merged PR68: strict post-checkpoint consolidation evidence and historical compatibility verified. CPU336 tests x4 and all five real regression workflows successful; no real new-generation reproduction tested yet.

[Evidence](../evidence/v08-descendant-boundary-ci.json).
