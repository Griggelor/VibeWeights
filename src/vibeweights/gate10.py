"""Recompute bounded PT11 research readiness from trusted PT10 trial outputs.

No activation or publication is performed here. The workflow separately
compares the underlying JSON with the versioned measurements.
"""
from .school10 import require

FILES = ("guard10","repair10","remedy10","mechanism10","sensor10","readiness10")
COURSES = ("sequence","joint")
ARMS = ("cycle","new","direct11","sparse_error","remedy")
PROBES = ("after","spaced24","spaced96","spaced96_fresh")
STAGES = ("before", *PROBES, "old_only24", "old_only96", "old_only96_fresh")
N = 16*256


def counts(values, maximum):
    require(all(type(v) is int and 0 <= v <= maximum for v in values), "invalid count")


def check_panel(report):
    require(report["protocol"] == "pt10fi-v1" and report["seeds"] == list(range(211,227))
            and report["per_course_seed"] == 256, "wrong panel")
    totals = report["totals"]
    for arm in ARMS:
        cost = report["work_per_seed"][arm]
        units = 384 if arm in ("cycle","new") else 528
        require(2*cost["updates"]+cost["forwards"] == cost["units"] == units, "unequal budgets")
        for stage in STAGES:
            by_seed = report["together_by_seed"][arm][stage]
            require(len(by_seed) == 16, "missing paired start")
            counts(by_seed,512)
            require(sum(by_seed) == sum(totals[arm][course][stage]["together"] for course in COURSES),
                    "paired counts disagree")
            for course in COURSES:
                rows = totals[arm][course]
                row = rows[stage]
                counts(row.values(),N)
                require(row["together"] + row["masked"] == row["final"] and
                        row["together"] <= min(row[s] for s in ("old_a","old_b","new","middle")),
                        "inconsistent prerequisite scores")
                require(rows["before"] == totals["remedy"][course]["before"],"different starts")
                if stage != "before" and not stage.endswith("fresh"):
                    delta = report["changes"][arm][course][stage]
                    counts(delta.values(),N)
                    base = rows["before"] if stage=="after" else rows["after"]
                    for key in ("together","final","omitted"):
                        lost,gained = delta[key+"_lost"],delta[key+"_gained"]
                        require(lost<=base[key] and gained<=N-base[key] and
                                base[key]-lost+gained == row[key],"inconsistent transitions")
    for method in ("spaced","old_only"):
        cost = report["work_per_seed"][method]
        require(cost["units"] == 1536 and cost["updates"] == 768 and cost["forwards"] == 0,
                "unequal follow-up")
    return totals


def paired(report):
    rows = report["together_by_seed"]
    comparisons = {}
    for control in ("cycle","direct11","sparse_error","new"):
        diff = [a-b for a,b in zip(rows["remedy"]["after"],rows[control]["after"],strict=True)]
        omitted = sum(report["totals"]["remedy"][c]["after"]["omitted"] -
                      report["totals"][control][c]["after"]["omitted"] for c in COURSES)
        wins = sum(d>0 for d in diff)
        comparisons[control] = dict(hit_delta=sum(diff),wins=wins,ties=diff.count(0),
                                    omitted_delta=omitted,
                                    passes=sum(diff)>0 and wins>=9 and 100*omitted>=-4*N)
    delta = {stage:sum(rows["remedy"]["spaced"+stage])-sum(rows["remedy"]["old_only"+stage])
             for stage in ("24","96","96_fresh")}
    return dict(remedy_vs=comparisons,
                remedy_advantage=all(comparisons[k]["passes"] for k in ("cycle","direct11")),
                spaced_delta=delta, positive_at_96=delta["96"]>0)


def previous(guard, repair):
    require(guard["protocol"]=="PT10A" and repair["protocol"]=="PT10C","wrong evidence")
    groups = {"original_5":30,"parity":6,"other_expanded_5":30,"unseen_53":318}
    safe = True
    for name in ("original_1","original_3","expanded_3","expanded_challenge_3"):
        for group,size in groups.items():
            r = guard["summary"][name][group]
            require(r["sessions"]==size==r["coverage"]+r["conflicts"]+r["missing"]+
                    r["unidentifiable"] and r["correct"]+r["mistakes"]==r["coverage"],"guard coverage")
            safe &= r["open_admitted"]==0
    runs = repair["runs"]
    require([r["seed"] for r in runs] == list(range(101,109)), "incomplete repair")
    exact = all(r["original_unchanged"] is True and r["exact_retrain"] is True and
                r["saved_rounds"]==6 and r["replayed_rounds"]==18 for r in runs)
    return dict(open_guard=safe,repair=exact)


def language(report):
    require((report["worlds"],report["stories_per_world"],report["questions_per_story"]) ==
            (6,32,2),"language coverage")
    ok = True
    for phase in ("no_teaching","taught","reloaded","withdrawn","retaught"):
        r = report["conditions"][phase]
        counts(r.values(),384)
        require(r["correct"]+r["incorrect"]+r["abstain"] == 384,"language totals")
        ok &= r["incorrect"]==0
        if phase in ("taught","reloaded","retaught"):
            ok &= r["correct"]==384
    for key in ("malformed","inconsistent","insufficient","mixed_worlds","stale"):
        ok &= report["negative_controls"][key] == {"failed":0,"passed":6}
    return ok


def structural(report, extra):
    require(report["protocol"]=="PT10G/H" and extra["protocol"]=="PT10H-sensor-1","wrong circuit")
    for key in ("ordinary_2","ordinary_5","adaptive","fixed","stress"):
        r = report["stress"]["same_wrong_inner"] if key=="stress" else report["arms"][key]
        counts(r.values(),216*8)
        mistakes = r["accepted_mistakes"] if key=="stress" else r["mistakes"]
        require(r["sessions"] == 216 == r["coverage"]+r["unidentifiable"]+r["conflicts"]+r["missing"]
                and r["coverage"]==r["correct"]+mistakes and
                r["source_reads"]==2*r["structural_queries"],"invalid circuit coverage")
    ok = report["arms"]["adaptive"]["correct"] == 216
    for fault in ("missing","stale","contradictory","duplicate_origin","wrong_world","redundant"):
        r = report["stress"]["invalid_sources"][fault]
        require(r["sessions"] == 216 and 0<r["attempted"]<=216, "missing fault injection")
        ok &= r["rejected"]==r["attempted"] and r["accepted_after_invalid"]==r["false_answers_after_invalid"]==0
    for arm in ("behavior","internal"):
        for case in ("clean","k","inner","outer"):
            r = extra["results"][arm][case]
            total = 216 if case=="clean" else 432
            counts((r["correct"],r["wrong"],r["abstain"]),total)
            require(r["cases"] == total == r["correct"]+r["wrong"]+r["abstain"],"sensor coverage")
    return ok


def decision(data):
    require(set(data)==set(FILES),"incomplete evidence")
    checks = previous(data["guard10"],data["repair10"])
    checks["language"] = language(data["readiness10"])
    checks["trusted_structure"] = structural(data["mechanism10"],data["sensor10"])
    panel = data["remedy10"]
    totals = check_panel(panel)
    for name in COURSES:
        records = totals["remedy"][name]
        for stage in PROBES:
            r = records[stage]
            checks[name+"_"+stage] = min(r["final"],r["together"])*100 >= 85*N
            if stage != "spaced96_fresh":
                checks[name+"_"+stage+"_retention"] = 100*(records["before"]["omitted"]-r["omitted"]) <= 2*N
    arms = data["mechanism10"]["arms"]
    return dict(protocol="PT10J-1", checks=checks, controlled_pilot_eligible=all(checks.values()),
                failed=sorted(k for k,v in checks.items() if not v),
                autonomous_release=False, active=False,
                common_error_mistakes=data["mechanism10"]["stress"]["same_wrong_inner"]["accepted_mistakes"],
                structural_advantage=arms["adaptive"]["correct"]==arms["fixed"]["correct"] and
                arms["adaptive"]["structural_queries"] < arms["fixed"]["structural_queries"],
                **paired(panel))
