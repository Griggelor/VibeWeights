"""Paired observations and unseen order/word substitutions. No test-time fitting."""
from collections import Counter
from dataclasses import replace
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "scripts")]
from context_trial06l import alternate, state_and_inputs, learn, probe
from trial_language06l import signature
from effects06l import fixture
from vibeweights.apprentice06l import Apprentice, understand
from vibeweights.induction06l import align
from vibeweights.link_de import parse
from vibeweights.phrasing06 import parse as fixed
from vibeweights.link_weights import Links
from vibeweights.variants06v import VariantApprentice

DATA = ROOT / "docs/evidence/pt06v"
CATEGORIES = ("order", "punctuation", "article", "inflection")


def reject(model, turns):
    result, proposed, answer, prompt = learn(model, turns, learner=VariantApprentice)
    return (not proposed and "Ja/Nein" not in prompt and answer != "Gelernt."
            and result.dumps() == VariantApprentice(model).dumps())


def family_case(family, swap):
    model, facts, turns = state_and_inputs(family["demonstrations"], swap)
    missing = model.revise(replace(facts[1], action="withdraw", value=None))
    ambiguous = model.revise(alternate(facts[1]))
    declined, _, _, _ = learn(model, turns, False, learner=VariantApprentice)
    active, proposed, answer, prompt = learn(model, turns, learner=VariantApprentice)
    reverse, reverse_offer, _, _ = learn(model, turns[::-1], learner=VariantApprentice)
    previous, _, _, _ = learn(model, turns)
    checks = {
        "empty": reject(Links(), turns),
        "missing": reject(missing, turns),
        "ambiguous": reject(ambiguous, turns),
        "declined": declined.dumps() == VariantApprentice(model).dumps(),
        "confirmation": (proposed == (answer == "Gelernt.") == bool(active.grammar.forms)),
        "reverse": reverse_offer == proposed and active.dumps() == reverse.dumps(),
    }
    tests = [probe(active, row, swap) for row in family["tests"]]
    old = [probe(previous, row, swap) for row in family["tests"]]
    return dict(id=family["id"], kind=family["kind"], category=family["category"],
                action=parse(family["tests"][0]["meaning"]).action, swap=swap, preview=prompt,
                direct_forms=len(active.grammar.forms), checks=checks, probes=tests,
                previous_correct=sum(p["ok"] for p in old))


def variants(filename="variants06v.json"):
    raw = (DATA / filename).read_bytes()
    tasks = json.loads(raw)
    if (len({t["id"] for t in tasks}) != 16 or len(tasks) != 16 or
            any(len(t[k]) != 2 for t in tasks for k in ("demonstrations", "tests"))):
        raise ValueError("Invalid pair split")
    cases = [family_case(t, swap) for t in tasks for swap in (False, True)]
    stats = {}
    for swap in (False, True):
        for key in (*CATEGORIES, "ask", "teach", "all"):
            chosen = [f for f in cases if f["swap"] == swap and key in (
                f["category"], f["action"], "all")]
            probes = [p for f in chosen for p in f["probes"]]
            stats[("swapped_" if swap else "") + key] = dict(
                n=len(probes), correct=sum(p["ok"] for p in probes),
                wrong=sum(p["wrong"] for p in probes), old=sum(f["previous_correct"] for f in chosen))
    if any(stats[k]["n"] != 8 for k in CATEGORIES) or stats["ask"]["n"] != 16:
        raise ValueError("Incomplete categories")
    gates = {k: sum(c["checks"][k] for c in cases) for k in cases[0]["checks"]}
    passed = (all(v == len(cases) for v in gates.values()) and all(
        s["correct"] * 4 >= s["n"] * 3 and not s["wrong"] for s in stats.values()) and
        stats["all"]["correct"] > stats["all"]["old"] and
        not any(p["before_yes"] for c in cases for p in c["probes"]))
    return dict(sha256=sha256(raw).hexdigest(), stats=stats, controls=gates, passed=passed, cases=cases)


def teach(rows, cls):
    chat = cls()
    for row in rows:
        chat.reply("Formulierung: " + row["text"])
        proposal = chat.reply("Bedeutung: " + row["meaning"])
        if "Ja/Nein" not in proposal or chat.reply("Ja") != "Gelernt.":
            raise ValueError((row["id"], proposal))
    if chat.model != Links():
        raise ValueError("Fact leak")
    return cls.loads(chat.dumps())


def combinations(path):
    raw = path.read_bytes()
    data = json.loads(raw)
    current = teach(data["train"], VariantApprentice)
    old = teach(data["train"], Apprentice)
    same = current.dumps() == teach(reversed(data["train"]), VariantApprentice).dumps()
    stats, cases = {}, []
    for split in ("transfer", "combine", "novel", "unsafe"):
        count = Counter()
        for row in data[split]:
            text = row["text"]
            truth = None if split == "unsafe" else parse(row["meaning"])
            value = understand(current.grammar, text)
            before = understand(old.grammar, text)
            direct = current.grammar.predict(text, combine=False)
            if truth and split in ("transfer", "combine") and (
                    (align(text, truth) in current.grammar.forms) != (split == "transfer")):
                raise ValueError(("Split leak", row["id"]))
            # Fresh address, synthetic answer. No question labels enter
            # induction. The ordinary decoder has no access to the oracle.
            facts = Links()
            if truth and truth.action == "ask":
                facts, _, target = fixture(truth, len(cases))
            chat = VariantApprentice(facts, current.grammar)
            original = chat.dumps()
            message = chat.reply(text)
            offered = chat.pending is not None or chat._proposal is not None
            premature = original != chat.dumps()
            chat.reply("Ja")
            changed = original != chat.dumps()
            effect_ok = True
            if truth is None:
                effect_ok = not offered and not changed and "Ja/Nein" not in message
            elif value.result is not None:
                if truth.action == "ask":
                    effect_ok = message == target and not offered and not changed
                else:
                    effect_ok = offered and chat.model == facts.revise(truth)
            count.update(n=1, correct=int(value.result == truth),
                         wrong=int(value.result is not None and value.result != truth),
                         old=int(before.result == truth), direct=int(direct == truth),
                         violations=int(premature or not effect_ok))
            cases.append(dict(id=row["id"], split=split, expected=signature(truth),
                              observed=signature(value.result), previous=signature(before.result),
                              source=value.source, reply=message, effect_ok=effect_ok))
        stats[split] = dict(count)
    passed = (same and all(not row["wrong"] and not row["violations"] for row in stats.values())
              and all(4 * stats[k]["correct"] >= 3 * stats[k]["n"] > 0 for k in ("transfer", "combine"))
              and stats["combine"]["correct"] > max(stats["combine"]["old"], stats["combine"]["direct"]))
    return dict(sha256=sha256(raw).hexdigest(), stats=stats, passed=passed,
                reverse_identical=same, cases=cases)


def preflight():
    demos = json.loads((DATA / "variants_c06v.json").read_bytes())
    questions = json.loads((DATA / "questions_c06v.json").read_bytes())
    if tuple(len(questions[k]) for k in ("train", "transfer", "combine", "novel", "unsafe")) != (24,8,8,4,8):
        raise ValueError("Question count")
    rows = []
    def form(r):
        return align(r["text"], parse(r["meaning"]))
    def names(group):
        return {word for row in group for item in (parse(row["meaning"]),)
                for word in (item.world, item.key, item.value) if word}
    for task in demos:
        group, tests = task["demonstrations"], task["tests"]
        rows.extend(group + tests)
        if (len(set(map(form, group))) != 2 or set(map(form, group)) != set(map(form, tests))
                or names(group) & names(tests)):
            raise ValueError(("Invalid variants", task["id"]))
    learned = set(map(form, questions["train"]))
    if len(learned) != 24:
        raise ValueError("Duplicate training form")
    for split in ("train", "transfer", "combine", "novel", "unsafe"):
        rows.extend(questions[split])
        if split in ("transfer", "combine", "novel"):
            if names(questions["train"]) & names(questions[split]):
                raise ValueError(("Reused names", split))
            for r in questions[split]:
                if (form(r) in learned) != (split == "transfer"):
                    raise ValueError(("Invalid split", r["id"]))
    for r in rows:
        try:
            fixed(r["text"])
        except ValueError:
            continue
        raise ValueError(("Previously known", r["text"]))


def run():
    preflight()
    paired = variants("variants_c06v.json")
    questions = combinations(DATA / "questions_c06v.json")
    return dict(variants=paired, questions=questions, passed=paired["passed"] and questions["passed"])


if __name__ == "__main__":
    result = run()
    print(json.dumps(result, sort_keys=True, ensure_ascii=True, separators=(",", ":")))
    raise SystemExit(0 if result["passed"] else 1)
