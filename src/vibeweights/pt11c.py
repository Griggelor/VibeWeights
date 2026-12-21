"""Check experiment accounting separately from measuring any candidate."""
from .school10 import require

VERSION = "pt11c-v1"
SEEDS = tuple(range(401,417))
SWITCH, OLD = 512, 256
SUBJECT_ORDER = ("switch", "old_a", "old_b", "new", "omitted")
MAIN, REFERENCE, FROZEN = "uncertain_0.01", "uncertain_0.1", "uncertain_0"
STORY_MODELS = (REFERENCE, MAIN, FROZEN, "generated")
FOLLOW = {REFERENCE:.1, MAIN:.01, FROZEN:0., "private":.1}
ARMS = {m+"_"+r for m in ("uncertain", "diverse", "random")
        for r in ("0", "0.01", "0.1", "1")} | {"generated"}


def decision(report):
    validate(report)
    return verdict(report)


def _counts(values, limit):
    require(all(type(v) is int and 0 <= v <= limit for v in values), "invalid observation")


def validate(report):
    size = len(SEEDS)
    require(report["protocol"] == VERSION and report["seeds"] == list(SEEDS)
            and report["subjects"] == list(SUBJECT_ORDER)
            and report["measures"] == ["hits","lost","gained"], "unexpected panel")
    require(report["work"] == dict(rounds=24, updates=192, forwards=768, diverse_distances=2016,
                                   follow_updates=768, private_extra_weights=16), "invalid budget")
    require(len(report["generated"]) == len(report["replay"]) == size, "missing receipt")
    _counts(report["generated"], 192)
    for replay in report["replay"]:
        require(replay["exact_retrain"] is True and replay["exact_withdrawal"] is True and
                (replay["round"], replay["replayed"], replay["saved"], replay["withdrawn_updates"])
                == (9,16,8,191), "incomplete repair")
        _counts([replay["changed_rounds"]], 15)
    scores = report["scores"]
    phases = {"before","before@fresh","restore_head","restore_core","private"}
    phases.update(f"{arm}@{n}" for arm in ARMS for n in (8,24))
    phases.update(f"{arm}@{stage}" for arm in FOLLOW for stage in ("96later","fresh"))
    require(set(scores) == phases and set(report["drift"]) == ARMS, "missing arm")
    for arm, drift in report["drift"].items():
        require(len(drift) == size and all(len(row)==2 and 0 <= row[0] < 100 and
                0 <= row[1] < 100 for row in drift), "invalid drift")
        if arm.endswith("_0"):
            require(all(row[0] == 0 for row in drift), "frozen core changed")
    for phase, rows in scores.items():
        ref = "before@fresh" if phase.endswith("@fresh") else "before"
        require(len(rows) == size, "missing start")
        for i, groups in enumerate(rows):
            require(len(groups) == len(SUBJECT_ORDER), "missing skill")
            for j, values in enumerate(groups):
                limit = OLD if j else SWITCH
                _counts(values, limit)
                hits, lost, gained = values
                prior = scores[ref][i][j][0]
                require(lost <= prior and gained <= limit-prior and prior-lost+gained == hits,
                        "inconsistent transitions")
                # Follow-up deliberately trains the old_a and old_b heads,
                # even with the core frozen. Only the other heads stay fixed.
                frozen = phase.split("@")[0].endswith("_0")
                taught_later = phase.endswith(("@96later", "@fresh")) and j in (1, 2)
                if phase == ref or (j and (phase in ("private", "restore_core") or
                                            (frozen and not taught_later))):
                    require(lost == gained == 0, "protected result changed")
    for i, row in enumerate(scores["private"]):
        public = scores[REFERENCE+"@24"][i]
        require(row[0] == public[0] == scores["private@96later"][i][0] and
                scores["restore_head"][i][1:] == public[1:], "isolation mismatch")
    validate_stories(report)


def validate_stories(report):
    n = len(SEEDS)*64*6
    require(set(report["stories"]) == set(report["story_by_seed"]) == set(STORY_MODELS),
            "missing story model")
    for name, arms in report["stories"].items():
        require(set(arms) == {"hard","selective","withdrawn","oracle","withdrawn_oracle"},
                "missing story control")
        for key, row in arms.items():
            _counts(row.values(), 3*n)
            require(row["total"] == row["identity"] == n and
                    row["complete"] == row["strict"]+row["masked"] <= n and
                    row["strict"] <= row["all_switches_correct"] <= n and
                    row["correct"]+row["wrong"]+row["abstain"] == 2*n, "story counts")
            for field in ("quantity","more"):
                require(sum(row[field+"_"+s] for s in ("correct","wrong","abstain")) == n,
                        "field coverage")
            for metric in ("correct", "wrong", "abstain"):
                require(row[metric] == row["quantity_"+metric]+row["more_"+metric], "answer totals")
            if key.endswith("oracle"):
                require(row["wrong"] == 0, "oracle error")
        require(arms["oracle"]["strict"] == n and arms["hard"]["abstain"] == 0 and
                arms["withdrawn"]["abstain"] >= arms["selective"]["abstain"] and
                arms["hard"]["wrong"] >= arms["selective"]["wrong"], "invalid uncertainty")
        paired = report["story_by_seed"][name]
        require(len(paired) == len(SEEDS) and all(len(r) == 3 for r in paired), "missing stories")
        for row in paired:
            _counts(row, 768)
        require([sum(c) for c in zip(*paired)] == [arms["hard"]["wrong"],arms["selective"]["wrong"],
                arms["selective"]["abstain"]], "unpaired story metrics")


def verdict(report):
    rows = report["scores"]
    n, m = len(SEEDS)*SWITCH, len(SEEDS)*OLD

    def change(a,b):
        paired = zip(rows[a], rows[b], strict=True)
        diff = [left[0][0]-right[0][0] for left,right in paired]
        return dict(delta=sum(diff), wins=sum(d>0 for d in diff), ties=diff.count(0))

    def loss(a):
        return [sum(r[j][1]-r[j][2] for r in rows[a]) for j in range(1,5)]

    def lost(a):
        return sum(sum(group[1] for group in r[1:]) for r in rows[a])

    candidate, reference = MAIN+"@24", REFERENCE+"@24"
    gain = change(candidate, "before")
    vs = change(candidate, reference)
    checks = dict(half_lost=2*lost(candidate)<=lost(reference), retained=200*max(loss(candidate))<=m,
                  close=200*vs["delta"]>=-n, learning=gain["delta"]>0 and gain["wins"]>=9)
    core = dict(checks=checks, passes=all(checks.values()), gain=gain, comparison=vs,
                losses=loss(candidate), lost=lost(candidate), reference_lost=lost(reference))
    inquiry = {}
    for key in (REFERENCE, "diverse_0.1", "generated"):
        arm = key+"@24"
        controls = ["random_0.1"] if key == REFERENCE else ["random_0.1", REFERENCE]
        comparisons = {c:change(arm,c+"@24") for c in controls}
        retained = 50*max(loss(arm)) <= m
        inquiry[key] = dict(retained=retained, losses=loss(arm), comparisons=comparisons,
                            passes=retained and all(c["wins"]>=9 and c["delta"]>0
                                                    for c in comparisons.values()))
    story = report["stories"][REFERENCE]
    answers = 2*story["hard"]["total"]
    band = dict(half_errors=2*story["selective"]["wrong"] <= story["hard"]["wrong"],
                coverage=4*story["selective"]["abstain"] <= answers)
    return dict(core=core, inquiry=inquiry, selective=dict(checks=band, passes=all(band.values())),
                autonomous_release=False, grade_one=False)
