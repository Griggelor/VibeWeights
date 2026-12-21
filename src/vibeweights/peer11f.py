"""Prespecified paired comparisons and evidence consistency for PT11F."""
from .school10 import require

WORLDS = ("near","far","unrelated")
ARMS = ("uncertain","random","diverse","solo","union","confident")


def check_scores(scores):
    a,b,joint = scores
    require(all(type(v) is int and 0<=v<=512 for v in scores)
            and max(0,a+b-512)<=joint<=min(a,b),"invalid paired score")


def compare(rows,main,control):
    differences = [r["results"][main]["after"][2]-r["results"][control]["after"][2] for r in rows]
    wins = sum(d>0 for d in differences)
    return dict(delta=sum(differences),wins=wins,ties=differences.count(0),
                passed=sum(differences)>0 and wins>=9)


def check_roles(roles):
    require(set(roles)=={"active","random","active8","random8"},"missing routing control")
    for mode,c in roles.items():
        require(set(c)=={"correct","wrong","open","labels"} and
                all(type(v) is int and v>=0 for v in c.values())
                and c["correct"]+c["wrong"]+c["open"]==2,"routing totals")
        require(c["labels"]%2==0 and 8+12*c["open"]<=c["labels"]<=32
                and (not mode.endswith("8") or c["labels"]==32),"routing budget")


def check_intervention(event):
    if event is None:
        return
    n = event["round"]
    require(type(n) is int and 9<=n<=24 and event["exact"] is True and
            event["fixed"][1]==0 and set(event["changes"])=={"a","b"},"bad withdrawal")
    for i,o in enumerate(("a","b")):
        sent,asked,changed = event["changes"][o]
        require(type(changed) is bool and all(type(v) is int and 0<=v<=24-n for v in (sent,asked)),
                "invalid follow-up")
        a,b,c = [event[k][i] for k in ("fixed","reselected","overall")]
        require(all(type(v) is int and 0<=v<=512 for v in (a,b,c)) and abs(a-b)<=c<=a+b
                and (a+b+c)%2==0 and (changed or c==0),"withdrawal effects")


def decision(worlds):
    require(set(worlds)==set(WORLDS),"missing worlds")
    comparisons = {}
    routing = True
    for world,rows in worlds.items():
        require([r["seed"] for r in rows]==list(range(901,917)),"wrong starts")
        for r in rows:
            require(set(r["results"])==set(ARMS) and r["checks"]==24,"wrong arms")
            for mode,record in r["results"].items():
                check_scores(record["after"])
                check_scores(record["early"])
                require(len(record["usage"])==2,"missing head")
                for count,disagree in record["usage"]:
                    require(type(count) is int and type(disagree) is int and 0<=disagree<=count<=192
                            and (mode!="solo" or count==0),"invalid peer usage")
            check_roles(r["roles"])
            check_intervention(r["withdrawal"])
            for i,o in enumerate(("a","b")):
                c = r["diagnosis"][o]
                require(all(type(v) is int and v>=0 for v in c.values())
                        and c["extra"]==r["results"]["uncertain"]["usage"][i][0]
                        and c["better"]+c["same"]+c["worse"]==24 and c["won"]+c["lost"]<=3072,
                        "invalid counterfactual")
            t = r["stories"]
            if world=="unrelated":
                require(t is None,"unexpected stories")
            else:
                require(set(t)=={"active","random","known","swapped","unknown","withdrawn","conflict"}
                        and t["unknown"]==t["withdrawn"]==t["conflict"],"stale roles")
                for complete,wrong,abstain in t.values():
                    require(all(type(v) is int and v>=0 for v in (complete,wrong,abstain))
                            and 768-complete<=wrong+abstain<=2*(768-complete),"story counts")
        comparisons[world] = {m:compare(rows,"uncertain",m) for m in ARMS if m!="uncertain"}
        def total(m,k):
            return sum(r["roles"][m][k] for r in rows)
        routing &= (total("active","labels")<total("active8","labels")
                    and total("active","wrong")==0
                    and total("active","correct")>=total("active8","correct"))
    passed = all(c[m]["passed"] for c in comparisons.values() for m in ("solo","random"))
    return dict(comparisons=comparisons,learning_pass=passed,routing_pass=routing,
                grade_one=False,autonomous_release=False)
