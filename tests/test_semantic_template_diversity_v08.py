from collections import Counter
from vibeweights.semantic_template_diversity import fixtures,oracle,SPLITS

def test_matched_diverse_templates():
    d=fixtures();assert d==fixtures()
    a=[r for p in d["practice"] for r in p["single"]]
    b=[r for p in d["practice"] for r in p["mixed"]]
    assert len(a)==len(b)==48
    assert [(r["pair_id"],r["expected"]) for r in a]==[(r["pair_id"],r["expected"]) for r in b]
    assert Counter(r["grammar"] for r in a)=={0:48}
    assert Counter(r["grammar"] for r in b)=={0:24,1:24}
    assert {r["pair_id"] for r in a}.isdisjoint(r["pair_id"] for r in d["held"])
    for sp in SPLITS:
        rows=[r for r in d["held"] if r["split"]==sp]
        assert len(rows)==32 and sum(r["expected"] for r in rows)==16
        assert all(oracle(r["text"])==r["expected"] for r in rows)
