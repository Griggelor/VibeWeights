"""Post-hoc sensitivity checks on the same four synthetic courses."""
from dataclasses import replace
from hashlib import sha256
import json
from pathlib import Path
import re
import tempfile

from trial_birth06n import SESSION, birth, state, trial
from trial_teams06n import DATA, corpus, laboratory, supervision, tutor
from vibeweights.birth06n import CHANNELS
from vibeweights.dialogue_learning import require
from vibeweights.link_de import parse
from vibeweights.perception06n import Sensor
from vibeweights.social_revisions import history


def reverse_address(row):
    """Keep the text and target fixed. Transpose the two fact coordinates."""
    q = parse(row["fact"])
    swap = {q.world: q.key, q.key: q.world}
    fact = re.sub(r"\b\w+\b", lambda m: swap.get(m[0], m[0]), row["fact"])
    require(parse(fact) == replace(q, world=q.key, key=q.world), "bad intervention")
    return dict(row, fact=fact)


def reject_one(course, known, directory):
    snapshots = {"parent": tutor([known]), "facts": state(course, False)}
    sensor = Sensor.fit([r["text"] for f in (course, known) for r in f["teach"]])
    training = [supervision(r) for r in course["teach"]]
    first, second = course["practice"]
    # The second validation label conflicts with the factual peer.
    require(parse(first["fact"]).value != parse(second["fact"]).value, "indistinct answers")
    validation = [supervision(first), supervision(dict(second, fact=first["fact"]))]
    path = directory / (course["kind"] + "-failed.sqlite")
    with laboratory(path, snapshots, sensor) as pop:
        declined, result = birth(pop, sensor, training, validation)
        revisions = len(history(pop.db, SESSION))
        require(declined is None and revisions == 1 and result["decision"] == "failed-validation"
                and result["validation"] == [True, False], "wrong validation outcome")
        return dict(decision=result["decision"], validation=result["validation"], revisions=revisions)


def run():
    courses = corpus()
    scores = []
    with tempfile.TemporaryDirectory() as tmp:
        for i, f in enumerate(courses):
            known = courses[(i + 1) % len(courses)]
            swapped = dict(f)
            for split in ("teach", "practice", "held"):
                swapped[split] = [reverse_address(r) for r in f[split]]
            result = trial(swapped, known, Path(tmp))
            require(result["passed"] and result["correct"] == 4 and
                    CHANNELS[result["channel"]] == (f["kind"], 0), "role selection failed")
            result["failed_validation_control"] = reject_one(f, known, Path(tmp))
            scores.append(result)
    return dict(sha256=sha256(DATA.read_bytes()).hexdigest(), trials=scores, passed=True)


if __name__ == "__main__":
    print(json.dumps(run(), sort_keys=True, ensure_ascii=False))
