import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from vibeweights.social_native_text import normalize_budget
from cohort_publication_practice_counterbalance import ARMS,WORLDS,OWNERS,BUDGETS,full_cohort,cohort
from probe_native_publication_practice_counterbalance import run_study,cold,session
from test_matched_membership_control_v08 import FixtureObserver

def fixture_cores(source,pattern):
    rows=[q for v in full_cohort(pattern).values() for q in v]
    return [FixtureObserver(k,{q["question"]:q["private_observations"][k] for q in rows}) for k in OWNERS]

def test_counterbalanced_training_only():
    for pattern in WORLDS:
        x=full_cohort(pattern)
        assert len(x["practice"])==len(x["held"])==8
        assert cohort(pattern,"short")["practice"]==x["practice"][:4]
        assert cohort(pattern,"expanded-reverse")["practice"]==x["practice"][::-1]
        assert all(cohort(pattern,a)["held"]==x["held"] for a in ARMS)
        assert all(normalize_budget(BUDGETS[a])==BUDGETS[a]==BUDGETS["short"] for a in ARMS)
        assert len({session(pattern,a) for a in ARMS})==1
        for split in x:
            for o in OWNERS:
                for kind in ("helpful","conflict"):
                    rows=[q for q in x[split] if q["observer"]==o and q["kind"]==kind]
                    assert sorted(q["expected"] for q in rows)==sorted(WORLDS)

def test_fixture_histories_and_exact_cold(tmp_path):
    p=WORLDS[0];out=tmp_path/"study"
    r=run_study(p,out,{"fixture":True},fixture_cores)
    assert r["status"]=="COMPLETED" and r["held_heads_frozen"]
    for a in ARMS:
        v=r["arms"][a]
        assert len(v["practice"])==(4 if a=="short" else 8)
        assert len(v["held"])==8
        assert v["replay"]["episodes"]==len(v["practice"])+8
        assert all(sum(x.values())==len(v["practice"]) for x in v["practice_observations"].values())
    cold(p,out,fixture_cores)
    assert (out/"cold.json").is_file()
