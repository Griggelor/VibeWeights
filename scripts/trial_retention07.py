"""PT07: interleaved teaching, conflict and rollback on the known PT06T course."""
from collections import Counter
import json
from pathlib import Path
import random
import tempfile

from trial_novel06t import novel_tasks
from trial_transfer06t import (Classroom, Dialog, LIVE, Refused, clone, grounding, laboratory,
                             pair, protected, refused, require, setup, snapshot, start,
                             teach, text)
from vibeweights.retention07 import marker, require_marker

SUBJECTS = ("sign", "food", "color")
OMITTED = "toy"
FIRST, SECOND = "Anfangswert", "Folgewert"


def order(style):
    rows = list(SUBJECTS) * 7
    if style == "block":
        return sorted(rows, key=SUBJECTS.index)
    if style == "mixed":
        random.Random(71).shuffle(rows)
    elif style != "cycle":
        raise ValueError(style)
    return rows


def proposal(d, line, value):
    for step in (line, f"Richtig ist {value}.", "Nur dieser Fall"):
        out = d.reply(step)
    require("setzen?" in out, "missing local preview")


def approve(d):
    result = d.reply("Ja")
    require(result.startswith("Änderung ausgeführt. Ereignis "), result)
    return int(result.split()[-1].rstrip("."))


def operation(e, clients, f, stage, ids, totals):
    a, b = clients
    kind = f["kind"]
    local = f["local"][0]
    if stage == 1:
        proposal(a, text(f, local, 0), FIRST)
        proposal(b, text(f, local, 1), SECOND)
        ids[kind, "first"] = approve(a)
        version = e.version()
        require("geändert" in b.reply("Ja") and e.version() == version, "stale confirmation")
        totals["stale_refused"] += 1
    elif stage == 2:
        proposal(b, text(f, local, 1), SECOND)
        ids[kind, "second"] = approve(b)
    elif stage == 3:
        for i, row in enumerate(f["change"]):
            a.reply(text(f, row, i))
            a.reply("Richtig ist " + pair(row, True)[1] + ".")
            if not i:
                a.reply("Ganze Frageform")
        ids[kind, "topic"] = approve(a)
        require(e.last["calls"] == 72, "two controls required")
        totals["switch_calls"] += e.last["calls"]
    elif stage == 7 and kind == "color":
        # One surviving exception and one surviving route at final recovery.
        proposal(b, text(f, f["local"][1], 1), "Dauerwert")
        ids[kind, "survivor"] = approve(b)
    else:
        target = {4: "first", 5: "second", 6: 0, 7: "topic"}[stage]
        b.reply(f"Widerrufe {ids[kind, target]}")
        approve(b)
        totals["withdrawals"] += 1


def inspect(e, tasks, progress, *, final=False):
    """The oracle uses only action counts, not the live journal or its answers."""
    result = Counter()
    before = e.version()
    for f in tasks:
        kind = f["kind"]
        n = progress[kind]
        change = 3 <= n <= 6 or (n == 7 and kind == "color")
        cases = [(r, None) for r in (f["held"] if final else f["held"][:1])]
        cases.append((f["local"][0], FIRST if n == 1 else SECOND if 2 <= n <= 4 else None))
        cases.append((f["local"][1], "Dauerwert" if n == 7 and kind == "color" else None))
        for row, override in cases:
            for i in (None, 0, 1):
                line = text(f, row, i)
                if i == 0 and n >= 6:
                    require(refused(e, line), "withdrawn language returned")
                    result["blocked"] += 1
                    continue
                expected = override or pair(row, change)[1]
                r = e.diagnose(line, expected)
                require(r["correct"] and r["answers"] == [expected] and r["released"] is None
                        and r["source"] == ("local" if override else "social"), "wrong restored effect")
                result["correct"] += 1
                result["calls"] += r["calls"]
                result["omitted"] += int(kind == OMITTED)
    require(e.version() == before, "evaluation wrote learning")
    return result


def arm(root, style, tasks, profiles, sensor, ids):
    path = root / (style + ".db")
    bank = grounding(tasks)
    checks = [pair(row, True) for f in tasks if f["kind"] in SUBJECTS for row in f["check"]]
    schedule = order(style)
    by_kind = {f["kind"]: f for f in tasks}
    progress, totals = Counter(), Counter()
    checkpoints = []
    previous = None
    for offset in range(0, 21, 3):
        with laboratory(path, profiles, sensor) as pop:
            e = Classroom(pop, sensor, LIVE, bank, checks)
            if previous is not None:
                require_marker(e, previous)
                Dialog(e).reply("Ja")
                require(marker(e) == previous, "interrupted preview survived")
                totals["discarded"] += 1
            else:
                fixed = protected(pop)
                base = snapshot(pop)
            clients = Dialog(e), Dialog(e)
            for k in schedule[offset:offset+3]:
                progress[k] += 1
                operation(e, clients, by_kind[k], progress[k], ids, totals)
            checkpoints.append(dict(stage=dict(progress), **inspect(e, tasks, progress)))
            previous = marker(e)
            # Leave a complete but unconfirmed change behind on every close.
            proposal(clients[0], by_kind["food"]["local"][1]["text"], "Offenwert")
            require(previous == marker(e), "preview changed state")
            if offset == 0:
                clone(pop.db, root/"early.db")
            if offset == 18:
                clone(pop.db, root/"final.db")
    require(progress == Counter({s: 7 for s in SUBJECTS}), "imbalanced classroom")
    with laboratory(root/"early.db", profiles, sensor) as pop:
        early = Classroom(pop, sensor, LIVE, bank, checks)
        try:
            require_marker(early, previous)
        except Refused:
            totals["old_backup_refused"] += 1
        else:
            raise ValueError("old backup passed latest marker")
    with laboratory(root/"final.db", profiles, sensor) as pop:
        restored = Classroom(pop, sensor, LIVE, bank, checks)
        require_marker(restored, previous)
        Dialog(restored).reply("Ja")
        require(marker(restored) == previous, "abandoned turn revived")
        totals["discarded"] += 1
        final = inspect(restored, tasks, progress, final=True)
        require(protected(pop) == fixed and final["omitted"] == 18, "stable readers")
        invitations = snapshot(pop)["invitation"]
        changed = [key for key, value in invitations.items() if value != base["invitation"][key]]
        pos = sensor.impulse(by_kind["color"]["teach"][0]["text"]).index(1.)
        require(len(changed) == 2 and all(k.endswith(f"@{pos}") for k in changed),
                "stray change in invitations")
        require(len(restored.describe_active()) == 7, "unexpected surviving lesson")
        return dict(style=style, order=schedule, checkpoints=checkpoints, totals=totals,
                    final=final, retained_invitation_changes=changed)


def run():
    tasks = novel_tasks()
    profiles, sensor = setup(tasks, False)
    styles = ("block", "cycle", "mixed")
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        with laboratory(root/"origin.db", profiles, sensor) as pop:
            start(pop, sensor, tasks, 0)
            checks = [pair(r, True) for f in tasks if f["kind"] in SUBJECTS for r in f["check"]]
            e = Classroom(pop, sensor, LIVE, grounding(tasks), checks)
            _, ids = teach(e, tasks, False)
            for style in styles:
                clone(pop.db, root/(style+".db"))
        return [arm(root, s, tasks, profiles, sensor, dict(ids)) for s in styles]


if __name__ == "__main__":
    print(json.dumps(run(), sort_keys=True))
