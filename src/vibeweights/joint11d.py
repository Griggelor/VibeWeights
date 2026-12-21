"""Accounting and separate, prespecified conclusions for PT11D."""
from .school10 import require

MODES = ("gated","solo","blind","positive","to_a","to_b")
ALL = MODES + ("shared","full","linear","linear_gated","frozen")
SUBJECTS = ["old_a","old_b","omitted","new"]
FAULTS = ("early","bad","withdraw","solo_fault")
PROBES = {"changed_base","wrong_world","stale_revision","wrong_parent","swapped_roles",
          "damaged_body","wrong_receipt","unknown_owner","wrong_owner","unauthorized_rebase"}
SEEDS = list(range(701,717))
N = 512*len(SEEDS)
CASES = 64*6*len(SEEDS)


def counts(values, maximum):
    require(all(type(x) is int and 0<=x<=maximum for x in values), "invalid observation")


def transition(row, start, maximum):
    counts(row,maximum)
    hits,lost,gained = row
    require(lost<=start and gained<=maximum-start and start-lost+gained==hits, "invalid transition")


def check_row(row):
    scores = row["scores"]
    expected = {mode+"@"+stage for mode in ALL for stage in ("24","later","fresh")}
    expected.update(mode+"@8" for mode in MODES)
    expected.update(("before","before@fresh",*FAULTS))
    require(set(scores)==expected, "missing or extra comparison")
    for tag, values in scores.items():
        counts(values,512)
        a,b,both,different,distinct = values
        ref = "before@fresh" if tag.endswith("@fresh") else "before"
        require(max(0,a+b-512)<=both<=min(a,b) and distinct<=min(different,both)
                and both-distinct<=512-different and different==scores[ref][3], "joint counts")
    for suffix in ("@8","@24","@later","@fresh"):
        require(scores["to_a"+suffix][1]==scores["solo"+suffix][1] and
                scores["to_b"+suffix][0]==scores["solo"+suffix][0], "one-way leak")
    require(scores["full@24"]==scores["full@later"], "private core changed")

    old = row["old"]
    phases = ("before","later","shared","shared_later")
    require(set(old)=={s+"_"+p for s in ("same","fresh") for p in phases}, "missing old skill test")
    for tag, table in old.items():
        baseline = old[tag.split("_")[0]+"_before"]
        require(len(table)==4, "incomplete subjects")
        for record,start in zip(table,baseline,strict=True):
            transition(record,start[0],256)
            if tag.endswith("_before"):
                require(record[1:]==[0,0], "unstable baseline")
    require(set(row["picks"])==set(MODES)|{"linear_gated"}, "missing offers")
    for mode,logs in row["picks"].items():
        require(set(logs)=={"a","b"}, "missing learner")
        for owner,picks in logs.items():
            allowed = (1,) if mode=="blind" else (0,1) if mode=="positive" else (-1,0,1)
            if mode=="solo" or (mode.startswith("to_") and mode!="to_"+owner):
                allowed = (0,)
            require(len(picks)==24 and all(type(p) is int and p in allowed for p in picks),
                    "invalid transfer")
    repair = row["repair"]
    require(set(repair["checks"])==PROBES and all(x is True for x in repair["checks"].values())
            and repair["exact_correction"] is True and repair["exact_withdrawal"] is True
            and repair["replayed"]==16, "failed source or replay test")
    require(set(row["effects"])==set(repair["changes"])==set(FAULTS), "missing intervention")
    for key,details in repair["changes"].items():
        baseline = scores[("solo" if key=="solo_fault" else "gated")+"@24"]
        for i,owner in enumerate(("a","b")):
            indices,offers = details["round_changes"][owner]
            counts([indices,offers],24 if key in ("early","solo_fault") else 16)
            changed = details["parameters"][owner]
            actual = row["effects"][key][i]
            transition(actual,baseline[i],512)
            require(actual[0]==scores[key][i] and type(changed) is bool and
                    (changed or actual[1:]==[0,0]), "invalid intervention")
            if key=="solo_fault" and i==1:
                require(not changed and indices==offers==0, "peer leak")


def check_panels(stories):
    for arms in stories.values():
        require(set(arms)=={"hard","selective","withdrawn","oracle","withdrawn_oracle"},
                "missing story arm")
        for arm,record in arms.items():
            counts(record.values(),3*CASES)
            require(record["total"]==record["identity"]==CASES and
                    record["strict"]+record["masked"]==record["complete"]<=CASES and
                    record["strict"]<=record["all_switches_correct"]<=CASES, "story coverage")
            for part in ("more","quantity"):
                require(sum(record[part+"_"+m] for m in ("correct","wrong","abstain"))==CASES,
                        "field coverage")
            for m in ("correct","wrong","abstain"):
                require(record["quantity_"+m]+record["more_"+m]==record[m], "answer totals")
            if arm.endswith("oracle"):
                require(record["wrong"]==0, "invalid oracle")
        require(arms["oracle"]["strict"]==CASES and arms["hard"]["abstain"]==0
                and arms["hard"]["wrong"]>=arms["selective"]["wrong"]>=arms["withdrawn"]["wrong"]
                and arms["selective"]["abstain"]<=arms["withdrawn"]["abstain"], "invalid consensus")


def check_stories(group):
    stories = group["stories"]
    require(set(stories)=={"gated","solo","blind","swapped","linear_gated","full","later"},
            "missing story control")
    check_panels(stories)
    for r in group["rows"]:
        counts(r["story"],768)
    paired = [sum(x) for x in zip(*(r["story"] for r in group["rows"]),strict=True)]
    require(paired==[stories[k][a][metric] for k in ("gated","later") for a,metric in
                     (("hard","wrong"),("selective","wrong"),("selective","abstain"))],
            "story pairs disagree")


def comparison(rows, mode, stage):
    paired = [(r["scores"]["gated@"+stage],r["scores"][mode+"@"+stage]) for r in rows]
    diff = [u[2]-v[2] for u,v in paired]
    wins = sum(d>0 for d in diff)
    return dict(delta=sum(diff),wins=wins,ties=diff.count(0), passes=sum(diff)>0 and wins>=9,
                heads=[sum(u[j]-v[j] for u,v in paired) for j in range(2)])


def decision(report):
    require(report["protocol"]=="pt11d-v1" and set(report["worlds"])=={"near","far"}
            and list(report["subjects"])==SUBJECTS and
            list(report["measures"])==["a","b","both","different","both_different"]
            and report["work"]==dict(forwards=2688, control_forwards=1536, updates=384, follow=768),
            "unexpected experiment")
    result = {}
    for world, group in report["worlds"].items():
        rows = group["rows"]
        require([r["seed"] for r in rows]==SEEDS,"missing or repeated seed")
        for row in rows:
            check_row(row)
        check_stories(group)
        paired = {mode:comparison(rows,mode,"24") for mode in ALL if mode!="gated"}
        linear_fresh = comparison(rows,"linear_gated","fresh")
        solo = paired["solo"]
        arms = group["stories"]["gated"]
        selective = arms["selective"]
        result[world] = dict(paired=paired,linear_fresh=linear_fresh,
            solo_pass=solo["passes"] and 200*min(solo["heads"])>=-N,
            both_directions=all(paired[k]["delta"]>0 for k in ("to_a","to_b")),
            projected_pass=paired["linear_gated"]["passes"] and linear_fresh["passes"],
            selective_pass=2*selective["wrong"]<=arms["hard"]["wrong"] and
                           4*selective["abstain"]<=2*CASES)
    passed = {k:all(r[k] for r in result.values())
              for k in ("solo_pass","both_directions","projected_pass","selective_pass")}
    return dict(worlds=result, **passed,
                bilateral_pass=passed["solo_pass"] and passed["both_directions"],
                grade_one=False, autonomous_release=False)
