"""Reused PT06V material. Keep the original distractor as a separate arm."""
from dataclasses import replace
import json
import re

from trial_inquiry06n import DATA, Inquiry, VariantApprentice, parse, probe
from context_trial06l import state_and_inputs


def support(row, i):
    q = parse(row["fact"])
    other = replace(q, world=("Alme", "Hain")[i], key=("Riga", "Oslo")[i],
                    value=("Marmor", "Zeder")[i])
    names = {q.world: other.world, q.key: other.key, q.value: other.value}
    text = re.sub(r"\b\w+\b", lambda m: names.get(m[0], m[0]), row["text"])
    prefix = f"Beobachtung mit Antwort {other.value}: " if text.endswith("?") else "Beobachtung: "
    return other, prefix + text


def lesson(family, distractor, learner):
    demos = family["demonstrations"]
    original, facts, turns = state_and_inputs(demos, False)
    model = original if distractor else type(original)().revise(facts[0]).revise(facts[1])
    extra = []
    for i, sample in enumerate(demos):
        fact, turn = support(sample, i)
        model = model.revise(fact)
        extra.append(turn)
    chat = learner(model)
    chat.reply(turns[0])
    prompt = chat.reply(turns[1])
    used = 0
    if "erste Form" in prompt:
        used += 1
        if "zweite Form" in chat.reply(extra[0]):
            used += 1
            chat.reply(extra[1])
    confirmed = chat.reply("Ja") == "Gelernt."
    after = learner.loads(chat.dumps())
    effects = [probe(after, r, False) for r in family["tests"]]
    return dict(id=family["id"], confirmed=confirmed, extra=used,
                exact=sum(e["ok"] for e in effects), wrong=sum(e["wrong"] for e in effects))


def run():
    scores = []
    for group in ("variants06v", "variants_b06v", "variants_c06v"):
        rows = json.loads((DATA.parent / "pt06v" / (group + ".json")).read_bytes())
        for distractor in (True, False):
            for learner in (VariantApprentice, Inquiry):
                results = [lesson(f, distractor, learner) for f in rows]
                totals = {k: sum(r[k] for r in results) for k in ("extra", "exact", "wrong")}
                scores.append(dict(group=group, distractor=distractor, learner=learner.__name__,
                                   totals=totals, cases=results))
    return scores


if __name__ == "__main__":
    print(json.dumps(run(), sort_keys=True, ensure_ascii=False, indent=2))
