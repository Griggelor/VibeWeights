"""Recompute the prespecified conclusions and reject incomplete PT11E panels."""
from .school10 import require

VALID = ("near","far")
OTHER = ("unrelated","gap","slit","inner")
ARMS = {"own","peer","utility","blind","random","free"}
ROLES = {"active","random","known","swapped","unknown","withdrawn","conflict"}


def check_roles(data):
    require(data["costs"]==dict(forwards_per_strategy=128,answers_per_permutation=16,
                                story_forwards=384) and len(data["trace"])==16, "role budget")
    totals,routing = data["totals"],data["routing"]
    require(set(totals)==set(routing)==ROLES,"missing role control")
    for mode,c in routing.items():
        require(set(c)=={"correct","wrong","open"} and all(type(n) is int and n>=0 for n in c.values())
                and sum(c.values())==32,"assignment counts")
        t = totals[mode]
        require(t["total"]==t["identity"]==12288 and
                all(type(n) is int and 0<=n<=24576 for n in t.values()), "stories")
        for part in ("quantity","more"):
            require(sum(t[part+"_"+m] for m in ("correct","wrong","abstain"))==12288,"coverage")
        for key in ("wrong","correct","abstain"):
            require(t[key]==t["quantity_"+key]+t["more_"+key],"answers")
        require(t["complete"]<=12288 and t["complete"]+max(t["any_wrong"],t["any_abstain"])
                <=12288<=t["complete"]+t["any_wrong"]+t["any_abstain"],"story totals")
        if c["correct"]==32:
            require(t==totals["known"],"wrong application of roles")
    require(routing["known"]["correct"]==routing["swapped"]["wrong"]==32,"invalid reference")
    for m in ("withdrawn","conflict","unknown"):
        require(routing[m]["open"]==32 and totals[m]==totals["unknown"],"stale answer")
    return (routing["active"]["correct"]>=30 and routing["active"]["wrong"]==0,
            routing["active"]["correct"]>routing["random"]["correct"]
            and routing["active"]["wrong"]<=routing["random"]["wrong"])


def check_row(row,valid):
    scores,allowed,use = row["results"],row["allowed"],row["use"]
    require(set(scores)==ARMS|({"fixed","removed"} if valid else set()) and row["checks"]==10,
            "wrong controls")
    require(set(use)=={"a","b"} and all(type(v) is bool for v in use.values()), "wrong recipients")
    for a,b,both,space,plane in scores.values():
        require(all(type(v) is int and 0<=v<=512 for v in (a,b,both,space,plane))
                and max(0,a+b-512)<=both<=min(a,b) and space+plane==both
                and max(space,plane)<=256, "inconsistent scores")
    require(set(allowed)=={"blind","peer","random"} and set(row["audit"])==set(allowed)|{"utility"},
            "missing challenge")
    for m,r in allowed.items():
        if r is not None:
            require(type(r[0]) is int and r[0] in range(3) and type(r[1]) is bool
                    and r==allowed["blind"],"unproposed transfer")
    for m,(n,wrong) in row["audit"].items():
        expected = 40*sum(use.values()) if m=="utility" else 80*int(allowed[m] is not None)
        require(n==expected and type(wrong) is int and 0<=wrong<=n,"transfer count")
    require(row["audit"]["utility"][1]<=row["audit"]["peer"][1],"transfer subset")
    if allowed["peer"] is None:
        require(not any(use.values()) and scores["peer"]==scores["own"],"failed veto")
    if allowed["peer"]==allowed["blind"]:
        require(scores["peer"]==scores["blind"], "different paths")
    for i,o in enumerate(("a","b")):
        require(scores["utility"][i]==scores["peer" if use[o] else "own"][i],"role leak")
    if valid:
        pairs = row["changes"]
        require(row["replay"] is True and pairs["own_fixed"][1]==0 and
                set(pairs)=={"peer_own","own_fixed","fixed_removed","peer_removed"},"withdrawal")
        for key,changes in pairs.items():
            left,right = key.split("_")
            for i,n in enumerate(changes):
                a,b = scores[left][i],scores[right][i]
                require(type(n) is int and abs(a-b)<=n<=min(a+b,1024-a-b)
                        and (n-a-b)%2==0,"invalid response changes")
            require(len(changes)==2,"incomplete changes")


def decision(worlds):
    require(set(worlds)==set(VALID+OTHER),"missing classroom")
    summary = {}
    safe,useful,roles,advantage = True,True,True,True
    for w,g in worlds.items():
        rows = g["rows"]
        require([r["seed"] for r in rows]==list(range(801,817)),"wrong starts")
        for r in rows:
            check_row(r,w in VALID)
        grants = {k:sum(r["allowed"][k] is not None for r in rows) for k in ("peer","blind","random")}
        safe &= (grants["peer"]>=15 if w in VALID else grants["peer"]==0)
        safe &= all(r["audit"]["peer"][1]==0 for r in rows)
        paired = {}
        for m in ("own","peer","free"):
            diff = [r["results"]["utility"][2]-r["results"][m][2] for r in rows]
            paired[m] = dict(delta=sum(diff),wins=sum(d>0 for d in diff),ties=diff.count(0))
            if w in VALID:
                useful &= sum(diff)>0 and (m=="peer" or paired[m]["wins"]>=9)
        summary[w] = dict(grants=grants,paired=paired)
        if w in VALID:
            correct,better = check_roles(g["roles"])
            roles &= correct
            advantage &= better
    gap = summary["gap"]["grants"]
    return dict(worlds=summary,challenge_pass=safe,utility_pass=useful,
                gap_pass=gap["peer"]<min(gap["blind"],gap["random"]),
                roles_pass=roles,active_advantage=advantage,grade_one=False,autonomous_release=False)
