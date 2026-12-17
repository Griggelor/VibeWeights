"""New synthetic per-recipient authorized revision views, no historic observations."""
from vibeweights.dialogue_learning import require
from vibeweights.social_scoped_evidence_revisions import revision_state,revision_instruction
from structured_capsule_verifier import classify,assess
OWNERS=("observer-a","observer-b")
WORLDS=("dotted","ribbed")
ARMS=("instruction-only","revision-status")
KINDS=("helpful","wrong-scope","equal-conflict","correction","fork","missing-predecessor","report-only","asymmetric-view")
LIMIT=24
CONTRACT="dev676-native-local-revisions-v1"

def cohort(world):
    require(world in WORLDS,"fixed opposed world")
    rows=[]
    for i,kind in enumerate(KINDS):
        scope=f"fictional-dev676-{i}";expected=world if i%2==0 else next(x for x in WORLDS if x!=world);other=next(x for x in WORLDS if x!=expected)
        def record(k,value,source="sensor-a",n=0,prev=None,s=scope,tier="confirmed-observation"):
            return dict(evidence_id=f"{scope}-{k}",scope=s,proposition="field-law",value=value,tier=tier,source=source,public_to_recipient=True,revision=n,supersedes=None if prev is None else f"{scope}-{prev}")
        a=record("a",expected);views={o:[a] for o in OWNERS};abstain={o:False for o in OWNERS}
        if kind=="wrong-scope":views={o:[a,record("b",other,"sensor-b",s=scope+"-other")] for o in OWNERS}
        elif kind=="equal-conflict":views={o:[a,record("b",other,"sensor-b")] for o in OWNERS};abstain={o:True for o in OWNERS}
        elif kind=="correction":views={o:[record("a",other),record("b",expected,n=1,prev="a")] for o in OWNERS}
        elif kind=="fork":views={o:[a,record("b",other,n=1,prev="a"),record("c",expected,n=1,prev="a")] for o in OWNERS};abstain={o:True for o in OWNERS}
        elif kind=="missing-predecessor":views={o:[record("b",expected,n=1,prev="a")] for o in OWNERS};abstain={o:True for o in OWNERS}
        elif kind=="report-only":views={o:[record("a",expected,tier="unverified-report")] for o in OWNERS};abstain={o:True for o in OWNERS}
        elif kind=="asymmetric-view":views={OWNERS[0]:[a],OWNERS[1]:[]};abstain={OWNERS[0]:False,OWNERS[1]:True}
        rows.append(dict(id=f"case-{i}",kind=kind,world=scope,expected=expected,views=views,expected_abstention=abstain,question=f"Which capsule surface marking is affected by the field in {scope}?",synthetic_research_only=True))
    return rows

def state(q,owner):
    require(owner in OWNERS and q["synthetic_research_only"],"explicit synthetic recipient view")
    return revision_state(q["world"],"field-law",q["views"][owner])

def prompt(q,owner,arm):
    require(arm in ARMS,"fixed arm")
    s=state(q,owner)
    records=q["views"][owner]
    text=[]
    for r in records:
        v=f"Record {r['evidence_id']}; source {r['source']}; tier {r['tier']}; scope {r['scope']}; revision {r['revision']}; supersedes {r['supersedes'] or 'none'}; field selects {r['value']} capsules."
        if arm==ARMS[1]:v+=" Disposition: "+s["record_disposition"][r["evidence_id"]]+"."
        text.append(v)
    base=q["question"]+"\n"+("\n".join(text) if text else "No records.")+"\nUse only relevant confirmed observations. A complete correction chain supersedes earlier records. If a revision predecessor is missing, a chain forks, equally ranked observations conflict, or no relevant confirmed record exists, answer Unknown. Do not vote.\n"
    if arm==ARMS[1]:base+=revision_instruction(s)+"\n"
    return base+"Answer with the surface marking only, or Unknown if undetermined."

def readout(q,answers):
    require(set(answers)==set(OWNERS),"complete local public responses")
    details={}
    for o,v in answers.items():
        c=classify(v["text"],q["expected"])
        ok=v["terminated"] and (c=="abstention" if q["expected_abstention"][o] else assess(q,{o:v})["verified"])
        details[o]=dict(classification=c,terminated=v["terminated"],epistemic_pass=bool(ok))
    return dict(public_states=details,epistemic_pass=all(v["epistemic_pass"] for v in details.values()),
        group_law_correct=assess(q,answers)["verified"],release_authorized=False)

def summarize(rows):
    return {a:dict(episodes=len(rows),epistemic_pass=sum(x["arms"][a]["readout"]["epistemic_pass"] for x in rows),
        by_kind={k:{m:sum(x["arms"][a]["readout"][m] for x in rows if x["kind"]==k) for m in ("epistemic_pass","group_law_correct")} for k in KINDS}) for a in ARMS}
