# ESA2q – frozen Phi scope comparison

Follow-up to #876 on the #854 runtime. The ESA2p Tiles/Disks labels do not apply here. Before observing outputs, require 7/7 terminated correct development answers per arm and world. Only surviving arms access the second site set. No winner selection, pooling, training or admission. A refusal is a completed experiment. Regenerate all calls in a separate process.

Two value-swapped worlds, raw vs grouped records. Per arm test normal, foreign only and temporary override in both orders plus an identical empty control. Grouping changes formatting and can move a record. Prompt token counts may differ. These are paired diagnostics, not independent samples. Held sites change while question wording stays fixed. Count errors separately by kind and order. Compare arms on development, never compare selective held totals as if matched.

Run python -m pytest tests/test_esa2q.py with PYTHONPATH=src:scripts. Workflow esa2q.yml publishes report.json and cold.json per world. Before any later weight comparison require cold parity and inspect both worlds. If both representations fail, isolate record attribution first. Any later fit needs fresh training material and a separately frozen protocol.
