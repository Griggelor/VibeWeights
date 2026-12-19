# Scoped current fact selection

`vibeweights.knowledge06.current_rule(app, *, world, subject, relation, session='knowledge06')`
returns the value of one current adopted fact, or `None` when no current fact
exists for that key. The caller supplies the exact world, person and relation;
subject and relation use the existing NFC, whitespace and case normalization.
There is no fuzzy matching, inference, model invocation or enumeration of
other facts. The owner is the one configured on `Application`. This helper
performs one bounded typed `semantic_fact` recall and checks the returned key
before exposing its value. Input and storage errors propagate.

```python
from vibeweights.knowledge06 import current_rule

rule = current_rule(app, world='blue', subject='Mira', relation='transport')
if rule is not None:
    print(rule)
```

A proposal alone is not returned. An explicit adoption makes it available;
a correction supersedes the earlier value and withdrawal makes it unavailable.
The underlying journal enforces currentness, lineage, owner scope and world
isolation. `SCOPED_ASSUMPTION` means an explicitly adopted fictional-world
assumption, not independently verified empirical truth. This does not learn
weights or authorize a fact; it only selects a fact already adopted by the host.
Recall records a dialogue turn in the journal and is not a read-only database
operation. Do not share the owner's journal or reuse an owner identifier across
security principals. Exact key inputs are trusted host annotations, not an
interpretation of arbitrary user text.

Run the integration test from the repository root with `pytest -q tests/test_knowledge06.py`.
