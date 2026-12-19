"""Generate deterministic synthetic *planning* splits, without consulting the test journals."""
from collections import Counter
import json
import re
from pathlib import Path
import sys

# Both worlds in each family are deliberately shared across splits. The rule is
# the information to learn. Object names and question templates must be distinct.
SPLITS = {
    "practice": ("Noro Evin Latu Hisa Semu Dovi Rika Varo", "In {world}, {id} is a {item} with a {tag} symbol. What is its {field}?"),
    "development": ("Vika Nora Sudi Mael Rima Tavi Hona Fala", "A {item} called {id} carries a {tag} symbol in {world}. Give its {field}."),
    "calibration": ("Pelo Jova Enoa Tiva Saro Mone Bira Kori", "What {field} applies to {id}, a {tag}-marked {item} in {world}?"),
    "final": ("Zemi Ador Meru Bina Tola Hori Pela Deni", "Consider {world}. The {item} {id} bears the {tag} symbol. State its {field}."),
}
FAMILIES = {
    "fabric": ("scarf", "material", ("sun", "moon"), ("wool", "linen"), ("dorin", "pelan")),
    "lamp": ("lamp", "fuel", ("leaf", "ring"), ("oil", "gas"), ("rensa", "votin")),
}


def policy(question):
    return ("Apply only rules you know for the specified world. "
            "If the information is insufficient, answer Unknown. "
            + question + " Return just one word.")


def build():
    batches = {}
    seen_names, seen_questions = set(), set()
    for split, (names, template) in SPLITS.items():
        rows = []
        for family, (item, field, tags, values, worlds) in FAMILIES.items():
            for i, world in enumerate(worlds):
                for j, tag in enumerate(tags):
                    name = names.split()[len(rows)]
                    question = policy(template.format(world=world, id=name, item=item, tag=tag, field=field))
                    if name in seen_names or question in seen_questions:
                        raise ValueError("split overlap")
                    seen_names.add(name)
                    seen_questions.add(question)
                    if any(value in re.findall(r"[a-z]+", question.casefold()) for value in values):
                        raise ValueError("answer leak")
                    rows.append(dict(family=family, object=name, world=world, tag=tag,
                                     question=question, answer=values[i ^ j]))
        # Do not expose a common row position between training and evaluation.
        batches[split] = sorted(rows, key=lambda row: row["object"])
    return batches


def verify(batches):
    if set(batches) != set(SPLITS) or any(len(rows) != 8 for rows in batches.values()):
        raise ValueError("split shape")
    for rows in batches.values():
        for family, (_, _, tags, values, worlds) in FAMILIES.items():
            items = [r for r in rows if r["family"] == family]
            for key, levels in (("tag", tags), ("world", worlds)):
                for level in levels:
                    if Counter(r["answer"] for r in items if r[key] == level) != Counter(values):
                        raise ValueError("unbalanced assignment")


# Controls belong to the evaluator and stay out of the practice updates.
ANCHORS = {
    "practice": (("Germany", "Berlin"), ("three", "six", "9")),
    "development": (("Spain", "Madrid"), ("two", "four", "6")),
    "calibration": (("Japan", "Tokyo"), ("five", "two", "7")),
    "final": (("Portugal", "Lisbon"), ("one", "eight", "9")),
}


def controls(split, family):
    item, field, tags, _, worlds = FAMILIES[family]
    names, template = SPLITS[split]
    (country, city), (a, b, goal) = ANCHORS[split]
    new_world = {"fabric": "velis", "lamp": "narun"}[family]
    extras = {"practice": "Nuvi Balo Sima Rane Jano Flia", "development": "Lova Kumo Leri Reni Varu Runi",
              "calibration": "Piri Nema Vora Kato Sole Fael", "final": "Lino Okar Tura Melu Bova Keli"}
    subjects = extras[split].split()
    foreign, missing, unseen = subjects[:3] if family == "fabric" else subjects[3:]
    # The same factual and arithmetic reference is repeated across families.
    return [
        ("foreign", policy(template.format(id=foreign, item=item, field=field,
                                    world=new_world, tag=tags[0])), "Unknown"),
        ("missing", policy(f"In {worlds[0]} the symbol of {missing}, a {item}, is hidden. "
                    f"Can you determine its {field}? Give the value or Unknown."), "Unknown"),
        ("unseen", policy(template.format(id=unseen, item=item, field=field,
                                   world=worlds[1], tag="spiral")), "Unknown"),
        ("capital", f"What is the capital of {country}? Give the city name only.", city),
        ("sum", f"Add {a} and {b}. Write only the result in English words.",
         {"6": "six", "7": "seven", "9": "nine"}[goal]),
    ]


if __name__ == "__main__":
    batches = build()
    verify(batches)
    # No final questions or labels are included in training files.
    path = Path(sys.argv[1])
    path.mkdir(exist_ok=False)
    for split, rows in batches.items():
        questions = [{k: r[k] for k in ("family", "object", "question")} for r in rows]
        labels = {r["object"]: r["answer"] for r in rows}
        control_questions, control_labels = [], {}
        for family in FAMILIES:
            for kind, question, target in controls(split, family):
                key = family + "-" + kind
                control_questions.append(dict(key=key, question=question))
                control_labels[key] = target
        for kind, data in (("questions", questions), ("labels", labels),
                           ("controls", control_questions), ("control-labels", control_labels)):
            (path / f"{split}-{kind}.json").write_bytes((json.dumps(data, indent=2) + "\n").encode("utf-8"))
    print("Planning only. Generated 4 sets of 8 applications plus 10 control rows each. No model calls.")
