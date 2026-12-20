"""An externally authored question/statement set. Ground through public turns."""
from dataclasses import replace
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "scripts")]
from context_trial06l import alternate, probe
from vibeweights.induction06l import align
from vibeweights.inquiry06n import Inquiry
from vibeweights.link_de import parse
from vibeweights.link_weights import KINDS, Links
from vibeweights.variants06v import VariantApprentice

DATA = ROOT / "docs/evidence/pt06n"


def unchanged(model, turns, *, restart=False):
    chat = Inquiry(model)
    original = chat.dumps()
    for turn in turns:
        chat.reply(turn)
        if chat.dumps() != original:
            return False
    if restart:
        chat = Inquiry.loads(chat.dumps())
    chat.reply("Ja")
    return original == chat.dumps()


def case(family, distractor=None):
    demos, held = family["demonstrations"], family["tests"]
    if len(demos) != 4 or len(held) != 2:
        raise ValueError("Invalid split")
    forms = [align(r["text"], parse(r["meaning"])) for r in demos + held]
    if forms[:2] * 3 != forms or len(set(forms)) != 2 or any(
            form.kind != family["kind"] for form in forms):
        raise ValueError("Bad support")
    facts = [parse(row["fact"]) for row in demos]
    if {n for q in facts for n in (q.key, q.world, q.value)} & {
            n for row in held for q in [parse(row["fact"])] for n in (q.key, q.world, q.value)}:
        raise ValueError("Leaked name")
    model = Links()
    turns = []
    for q, row in zip(facts, demos, strict=True):
        model = model.revise(q)
        prefix = f"Beobachtung mit Antwort {q.value}: " if row["text"].endswith("?") else "Beobachtung: "
        turns.append(prefix + row["text"])
    a, b, a2, b2 = turns

    if distractor is not None:
        model = model.revise(alternate(facts[distractor]))
    chat = Inquiry(model)
    before = chat.dumps()
    prompts = []
    for turn in turns:
        prompts.append(chat.reply(turn))
        if chat.dumps() != before:
            raise ValueError("Premature write")
    decision = chat.reply("Ja")
    loaded = Inquiry.loads(chat.dumps())
    old = VariantApprentice(model)
    for turn in (a, b, "Ja"):
        old.reply(turn)
    separate = VariantApprentice(model)
    for turn in (a, a2, "Ja", b, b2, "Ja"):
        separate.reply(turn)
    removed = Inquiry.loads(loaded.dumps())
    withdrawn = False
    if decision == "Gelernt.":
        removed.reply("Vergiss Formulierung: " + demos[0]["text"])
        withdrawn = removed.reply("Ja") == "Widerrufen."
    active = [probe(loaded, r, False) for r in held]
    checks = dict(
        asked_twice="erste Form" in prompts[1] and "zweite Form" in prompts[2],
        confirmed="Ja/Nein" in prompts[3] and decision == "Gelernt." and loaded.model == model,
        withdrawal=withdrawn and removed.grammar.predict(held[0]["text"]) is None
                   and probe(removed, held[1], False)["ok"] and removed.model == model,
        declined=unchanged(model, turns + ["Nein"]),
        missing=unchanged(model, [a,b,a2]),
        reversed_support=unchanged(model, [a,b,b2,a2]),
        competitor=unchanged(model.revise(alternate(facts[2])), turns),
        restart=all(unchanged(model, turns[:i], restart=True) for i in range(1,5)),
    )
    if distractor is not None:
        q = facts[distractor]
        other = model.revise(alternate(facts[1 - distractor]))
        reversed_roles = model.revise(replace(q, world=q.key, key=q.world))
        wrong = model.revise(replace(facts[2], action="withdraw", value=None)).revise(alternate(facts[2]))
        checks.update(
            both_ambiguous=unchanged(other, turns),
            two_role_bindings=unchanged(reversed_roles, turns),
            wrong_support=unchanged(wrong, turns),
            competing_second_support=unchanged(model.revise(alternate(facts[3])), turns),
        )
    return dict(id=family["id"], kind=family["kind"], action=forms[0].action,
                prompts=prompts, checks=checks, probes=active,
                old=sum(probe(old, r, False)["ok"] for r in held),
                separate=sum(probe(separate, r, False)["ok"] for r in held))


def run(filename="inquiry06n.json", distractor=None):
    raw = (DATA / filename).read_bytes()
    tasks = json.loads(raw)
    if len(tasks) != 8 or {t["kind"] for t in tasks} != set(KINDS[:8]):
        raise ValueError("Wrong coverage")
    cases = [case(t, distractor) for t in tasks]
    stats = {}
    for mode in ("teach", "ask"):
        selected = [c for c in cases if c["action"] == mode]
        rows = [r for c in selected for r in c["probes"]]
        stats[mode] = dict(n=len(rows), exact=sum(r["ok"] for r in rows),
                           wrong=sum(r["wrong"] for r in rows), old=sum(c["old"] for c in selected),
                           separate=sum(c["separate"] for c in selected))
    checks = {k:sum(c["checks"][k] for c in cases) for k in cases[0]["checks"]}
    passed = all(x == len(tasks) for x in checks.values()) and all(
        r["n"] == 8 and r["exact"] >= 6 and not r["wrong"] and r["exact"] > r["old"]
        for r in stats.values())
    return dict(passed=passed, sha256=sha256(raw).hexdigest(), stats=stats, checks=checks, cases=cases)


if __name__ == "__main__":
    result = run()
    print(json.dumps(result, indent=2, ensure_ascii=False, sort_keys=True))
    raise SystemExit(0 if result["passed"] else 1)
