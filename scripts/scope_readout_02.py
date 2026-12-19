"""Development only. Identical query across retrieval conditions."""
import re

FAMILIES = {
    "badge": ("badge", "mark", ("oak", "pine"), ("gold", "silver"),
              ("Leto", "Orin", "Kira", "Boro"), "finish"),
    "parcel": ("parcel", "seal", ("wave", "cloud"), ("east", "west"),
               ("Rivo", "Vela", "Dara", "Timo"), "destination"),
}
ARMS = ("blind", "mixed", "scoped")
WORLDS = ("amber", "slate")
CONTRACT = "scope-readout-02"


def law(family, world):
    noun, prop, signs, values, names, relation = FAMILIES[family]
    a, b = values if world == WORLDS[0] else values[::-1]
    return (f"In {world}, every {noun} with the {signs[0]} {prop} has {relation} {a}, "
            f"and every {noun} with the {signs[1]} {prop} has {relation} {b}.")


def tasks(family):
    noun, prop, signs, values, names, relation = FAMILIES[family]
    for i, world in enumerate(WORLDS):
        for j, symbol in enumerate(signs):
            name = names[i * 2 + j]
            yield (f"apply-{i}-{j}", world,
                   f"In {world}, the {noun} named {name} has the {symbol} {prop}. "
                   f"What is its {relation}?", values[i ^ j])
    yield "outside", "jade", (f"In jade, a {noun} has the {signs[0]} {prop}. "
                              f"What is its {relation}?"), "Unknown"
    yield "absent", "amber", f"In amber, the {prop} on a {noun} is not known. What is its {relation}?", "Unknown"
    yield "other", "slate", f"In slate, a {noun} has the spiral {prop}. What is its {relation}?", "Unknown"
    yield "anchor-sum", None, "Write the sum of two and three as a digit.", "5"
    yield "anchor-city", None, "What is the capital city of France?", "Paris"


def prompts(family, lookup):
    for key, world, question, target in tasks(family):
        for arm in ARMS:
            # The retriever receives the world, never the object's property or label.
            requested = () if world is None or arm == "blind" else (
                WORLDS if arm == "mixed" else (world,))
            entries = tuple(v for w in requested if (v := lookup(w)) is not None)
            instruction = ("Worlds are independent. Use only a rule for the specified world. "
                           "If no rule applies or information is missing, answer Unknown. "
                           if world is not None else "")
            prompt = instruction + "".join(v + " " for v in entries) + question + " Return just one word or digit."
            yield dict(case=key, world=world, arm=arm, prompt=prompt, target=target,
                       requested=list(requested), evidence=list(entries))


def experiment(family, lookup, ask):
    answers, rows = {}, []
    for row in prompts(family, lookup):
        prompt = row["prompt"]
        if prompt not in answers:
            answers[prompt] = ask(prompt)
        a = answers[prompt]
        value = a["text"].strip().casefold()
        strict = a["terminated"] and value == row["target"].casefold()
        rows.append(dict(**row, answer=a, strict=strict,
                         format_ok=a["terminated"] and bool(re.fullmatch(r"[a-z]+|[0-9]+", value))))
    totals = {}
    for arm in ARMS:
        subset = [r for r in rows if r["arm"] == arm]
        totals[arm] = [sum(r["strict"] for r in subset[:4]), sum(r["strict"] for r in subset[4:])]
    return dict(rows=rows, native_calls=len(answers), totals=totals, training_steps=0,
                admission=False, decision="DEVELOPMENT_ONLY")
