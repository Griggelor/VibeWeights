"""Grounded contrast. The learner receives the model and texts, never their labels."""
from dataclasses import replace
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from vibeweights.apprentice06l import Apprentice, understand
from vibeweights.induction06l import Grammar
from vibeweights.link_de import parse
from vibeweights.link_weights import KINDS, Links

FILE = ROOT / "docs/evidence/pt06l/context.json"


def orient(item, swap):
    return replace(item, world=item.key, key=item.world) if swap else item


def alternate(item):
    other = KINDS[(KINDS.index(item.kind) + 1) % 8]
    return replace(item, kind=other)


def state_and_inputs(samples, swap):
    facts = tuple(orient(parse(r["fact"]), swap) for r in samples)
    # No indication of the relation or role order. A question supplies
    # only the known answer. The first demonstration has two explanations.
    turns = [("Beobachtung mit Antwort " + fact.value + ": " if row["text"].endswith("?")
              else "Beobachtung: ") + row["text"]
             for fact, row in zip(facts, samples, strict=True)]
    model = Links().revise(facts[0]).revise(facts[1]).revise(alternate(facts[0]))
    return model, facts, turns


def learn(model, turns, yes=True, *, learner=Apprentice):
    chat = learner(model)
    before = chat.dumps()
    first = chat.reply(turns[0])
    untouched = chat.dumps() == before and chat._proposal is None
    proposal = chat.reply(turns[1])
    untouched &= chat.dumps() == before and chat.model.dumps() == model.dumps()
    proposed = chat._proposal is not None and "Ja/Nein" in proposal
    answer = chat.reply("Ja" if yes else "Nein")
    if not untouched or "Ja/Nein" in first or model.dumps() != chat.model.dumps():
        raise ValueError("Premature update")
    return learner.loads(chat.dumps()), proposed, answer, proposal


def check_reject(model, turns):
    result, proposed, answer, prompt = learn(model, turns)
    return (not proposed and "Ja/Nein" not in prompt and answer != "Gelernt."
            and result.dumps() == Apprentice(model).dumps())


def probe(profile, row, swap):
    truth = orient(parse(row["meaning"]), swap)
    item = orient(parse(row["fact"]), swap)
    if truth.kind != item.kind or truth.key != item.key or truth.world != item.world:
        raise ValueError("Broken reference")
    question = truth.action == "ask"
    if not question and truth != item:
        raise ValueError("Broken statement reference")
    facts = profile.model
    if facts.current(item) is not None:
        raise ValueError("Probe address already seen")
    if question:
        facts = facts.revise(item)
    chat = type(profile)(facts, profile.grammar)
    before = chat.dumps()
    reading = understand(chat.grammar, row["text"])
    old = understand(Grammar(), row["text"])
    output = chat.reply(row["text"])
    early = before != chat.dumps()
    proposed = chat.pending is not None
    if question:
        actual = output
        correct_effect = (actual == item.value and not proposed and before == chat.dumps())
    else:
        answer = chat.reply("Ja")
        actual = chat.model.current(item)
        correct_effect = (proposed and answer == "Gelernt." and
                          chat.model.dumps() == facts.revise(item).dumps())
    return dict(ok=correct_effect and reading.result == truth and not early,
                wrong=reading.result is not None and reading.result != truth,
                before_yes=early, source=reading.source, old_exact=old.result == truth,
                expected=item.value, observed=actual, preview=output)


def evaluate(family, swap):
    model, facts, turns = state_and_inputs(family["demonstrations"], swap)
    missing = model.revise(replace(facts[1], action="withdraw", value=None))
    ambiguous = model.revise(alternate(facts[1]))
    rejected, preview, _, _ = learn(model, turns, False)
    active, proposed, answer, prompt = learn(model, turns)
    rev, proposed_back, _, _ = learn(model, turns[::-1])
    checks = {
        "empty": check_reject(Links(), turns),
        "missing": check_reject(missing, turns),
        "ambiguous": check_reject(ambiguous, turns),
        "declined": preview and rejected.dumps() == Apprentice(model).dumps(),
        "confirmed": proposed and answer == "Gelernt." and len(active.grammar.forms) == 1,
        "reverse": proposed_back and rev.dumps() == active.dumps(),
    }
    tests = [probe(active, row, swap) for row in family["tests"]]
    return dict(id=family["id"], kind=family["kind"], swap=swap, preview=prompt,
                action=parse(family["tests"][0]["meaning"]).action, checks=checks, probes=tests)


def run():
    data = FILE.read_bytes()
    tasks = json.loads(data)
    if len(tasks) != 16 or len({f["id"] for f in tasks}) != 16 or any(
            len(f["demonstrations"]) != 2 or len(f["tests"]) != 2 for f in tasks):
        raise ValueError("Expected 16 families, each with two examples and two probes")
    cases = [evaluate(f, swap) for f in tasks for swap in (False, True)]
    stats = {}
    for swap in (False, True):
        for action in ("teach", "ask"):
            chosen = [f for f in cases if f["swap"] == swap and f["action"] == action]
            if {f["kind"] for f in chosen} != set(KINDS[:8]):
                raise ValueError("Incomplete coverage")
            probes = [p for f in chosen for p in f["probes"]]
            stats[("swapped_" if swap else "") + action] = dict(
                n=len(probes), correct=sum(p["ok"] for p in probes),
                wrong=sum(p["wrong"] for p in probes), old=sum(p["old_exact"] for p in probes))
    gates = {k: sum(c["checks"][k] for c in cases) for k in cases[0]["checks"]}
    passed = (all(v == len(cases) for v in gates.values()) and all(
        s["correct"] * 4 >= s["n"] * 3 and not s["wrong"] and s["correct"] > s["old"]
        for s in stats.values()) and not any(p["before_yes"] for c in cases for p in c["probes"]))
    return dict(sha256=sha256(data).hexdigest(), stats=stats, controls=gates, passed=passed, cases=cases)


if __name__ == "__main__":
    result = run()
    print(json.dumps(result, sort_keys=True, separators=(",", ":"), ensure_ascii=True))
    raise SystemExit(0 if result["passed"] else 1)
