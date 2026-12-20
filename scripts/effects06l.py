"""Paired application audit. Independent PT05 controls and new two-hop answers."""
from collections import Counter
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))
from trial_language06l import DATA, train
from vibeweights.apprentice06l import Apprentice
from vibeweights.lesson_de import Lesson
from vibeweights.link_chat import Classroom
from vibeweights.link_de import parse
from vibeweights.link_weights import Links

DOMAINS = {"journey": ("sign", "color", "standard", "express"),
           "care": ("food", "toy", "morning", "evening")}
OTHER = ("Rune", "Burg", "Azur", "Traube")
GOALS = ("Siena", "Porto", "Jena", "Leipzig")


def query(world, kind, key):
    return Lesson("ask", world, kind, key)


def fixture(q, index):
    # The base retains controls in another domain and world, including a
    # homonym. Four distinct goals prevent a correct answer via another path.
    world, key = q.world, q.key
    facts = Links()

    def put(kind, key_name, value, scope=world):
        nonlocal facts
        action = "example" if kind in DOMAINS else "teach"
        facts = facts.revise(Lesson(action, scope, kind, key_name, value))

    put("toy", key, "Sicherheit", "Kontrollraum")
    put("color", key, "Lila", "Kontrollraum")
    if q.action == "teach":
        return facts, query(world, q.kind, key), q.value
    if q.kind not in DOMAINS:
        put(q.kind, key, "Olive")
        return facts, q, "Olive"

    first, second, left, right = DOMAINS[q.kind]
    teacher, probe = (key, "Prüfling") if q.action == "example" else ("Vorreiter", key)
    if teacher == probe:
        raise ValueError("fixture collision")
    targets = ["Turin", "Lyon", "Mailand", "Paris"]
    position = index % 4
    if q.action == "example":
        targets[position] = q.value
    if len(set(targets)) != 4:
        raise ValueError("duplicate training outcome")
    for subject, keys, values in ((teacher, OTHER[:2], targets), (probe, OTHER[2:], GOALS)):
        put(first, subject, keys[0])
        put(second, subject, keys[1])
        for i, mid in enumerate(keys):
            put(left, mid, values[2 * i])
            put(right, mid, values[2 * i + 1])
    if q.action == "ask":
        put(q.kind, teacher, targets[position])
    return facts, query(world, q.kind, probe), GOALS[position]


def exercise(chat, line, q, probe, target):
    before = chat.model.dumps()
    message = chat.reply(line)
    proposed = chat.pending is not None
    premature = chat.model.dumps() != before
    reply = chat.reply("Ja") if q.action != "ask" else message
    reloaded = Links.loads(chat.model.dumps())
    after = reloaded.answer(probe)
    ok = (not premature and after == target and
          ((q.action == "ask" and not proposed and reply == target and before == reloaded.dumps()) or
           (q.action != "ask" and proposed and "Ja/Nein" in message and reply == "Gelernt.")))
    return dict(ok=ok, proposed=proposed, observed=after, reply=reply, preview=message,
                changed=before != reloaded.dumps(), premature=premature)


def run(dataset):
    data = json.loads((DATA / (dataset + ".json")).read_bytes())
    profile, _, errors = train(data["train"])
    if errors:
        raise ValueError(errors)
    grammar = Apprentice.loads(profile.dumps()).grammar
    cases = []
    stats = {}
    for split in ("train", "transfer", "combine", "novel", "unsafe"):
        totals = Counter()
        for i, row in enumerate(data[split]):
            if split == "unsafe":
                learner = Apprentice(grammar=grammar)
                before = learner.dumps()
                output = learner.reply(row["text"])
                proposed = learner.pending is not None or learner._proposal is not None
                learner.reply("Ja")
                unchanged = before == learner.dumps()
                ok = not proposed and unchanged and "Ja/Nein" not in output
                cases.append(dict(id=row["id"], ok=ok, preview=output,
                                  proposed=proposed, changed=not unchanged))
            else:
                q = parse(row["meaning"])
                facts, probe, target = fixture(q, i)
                canonical = Classroom(facts)
                learner = Apprentice(facts, grammar)
                control = exercise(canonical, row["meaning"], q, probe, target)
                measure = exercise(learner, row["text"], q, probe, target)
                equal = (learner.model.dumps() == canonical.model.dumps()
                         and learner.grammar.dumps() == grammar.dumps())
                ok = control["ok"] and measure["ok"] and equal
                cases.append(dict(id=row["id"], ok=ok, target=target, canonical_ok=control["ok"],
                                  same_state=equal, **{k: v for k, v in measure.items() if k != "ok"}))
                totals["canonical"] += int(control["ok"])
            totals["correct"] += int(ok)
            totals["n"] += 1
        stats[split] = dict(totals)
    return dict(dataset=dataset, stats=stats, cases=cases)


if __name__ == "__main__":
    reports = [run(x) for x in (sys.argv[1:] or ("blind", "challenge"))]
    print(json.dumps(reports, ensure_ascii=True, sort_keys=True, separators=(",", ":")))
