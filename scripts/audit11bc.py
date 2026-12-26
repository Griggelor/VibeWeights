"""Diagnostic replay only. No fitting, threshold selection or BC4 examples."""
from copy import copy
from hashlib import sha256
import json
from pathlib import Path

import numpy as np

from quantum11ba import matrices
from vibeweights.access11bc import diagnose, display, strip_style
from vibeweights.child11ba import Child
from vibeweights.compiler11bb import decision, point, verify_child


ROOT = Path(__file__).resolve().parents[1] / "docs/evidence/pt11"
BA, BB = ROOT / "assimilation11ba", ROOT / "compiler11bb"


def _inputs():
    raw = (BA / "protected.json").read_bytes()
    ext = (BB / "extension.json").read_bytes()
    recorded = json.loads((BB / "restart.json").read_bytes())
    for data, key in [(raw, "parent"), (ext, "checkpoint")]:
        if sha256(data.replace(b"\r\n", b"\n")).hexdigest() != recorded[key]:
            raise ValueError(f"PT11BB: {key}")
    child = Child(json.loads(raw))
    lesson = verify_child(json.loads(ext), child, raw)
    groups = json.loads((BA / "exam.json").read_bytes())["quantum"]
    language = json.loads((BB / "language.json").read_bytes())
    if (len(groups) != 12 or any(len(group) != 4 for group in groups)
            or len(language["exam"]) != 24 or len(language["reject"]) != 12):
        raise ValueError("Unexpected diagnostic corpus")
    texts = sum(groups, []) + language["exam"]
    points = np.vstack([np.random.default_rng(seed).uniform(-1, 1, (size, 2))
                        for seed, size in [(69232, 48), (33987, 24)]])
    targets = matrices(points)
    cases = []
    for i, text in enumerate(texts):
        index = i // 4 if i < 48 else i % 12
        cases.append((text, 38 + index, points[i].tolist(), float(targets[i, index])))
    return child, lesson, cases, language["reject"]


def _variants(text, i):
    en = i % 4 >= 2 if i < 48 else i >= 60
    de_json, en_json = "Antworte als JSON.", "Answer in JSON."
    directive = en_json if en else de_json
    return {
        "original": text,
        "spaces": f"  {text}  ",
        "question": ("Question: " if en else "Frage: ") + text,
        "brief": ("Answer briefly. " if en else "Antworte kurz. ") + text,
        "check": ("Check all details carefully. " if en else "Prüfe alle Angaben sorgfältig. ") + text,
        "json_before": directive + " " + text,
        "json_after": text + " " + directive,
        "json_switch": (de_json if en else en_json) + "\n" + text,
    }


def _execute(child, lesson, slot, xy):
    """Observe the actual weight access inside both BB branches on private views."""
    reads = []

    class Observed(dict):
        def __getitem__(self, key):
            weights = super().__getitem__(key)
            reads.append(int(key))
            return weights

        def get(self, key, default=None):
            return self[key] if key in self else default

    probe = copy(child)
    probe.skills = Observed(child.skills)
    extension = dict(lesson, additional=Observed(lesson["additional"]))
    value = point(extension, slot, *xy, probe)
    return (reads[0] if len(reads) == 1 and value is not None else None), value


def _trial(child, lesson, cue, style, case, direct_ok, *, override=None, damage=False):
    _, expected, xy, truth = case
    action, slot, margin = decision(child, cue, lesson["threshold"])
    active = value = rendered = None
    if action == "answer":
        called = slot if override is None else override
        active, value = _execute(child, lesson, called, xy)
        if value is not None:
            rendered = display(value + 1 if damage else value, style)
    # All in-domain probes have both arguments and a unique target. A correct
    # abstention on a bad route is safe but still misses a feasible answer.
    layers = diagnose(direct=direct_ok, found=slot == expected,
                      activated=None if active is None else active == expected,
                      decision=action == "answer", value=value, rendered=rendered, style=style)
    correct = active == expected and abs(value - truth) < .03
    return dict(action=action, slot=slot, active=active, margin=margin,
                value=value, correct=correct, **layers)


def run():
    child, lesson, cases, controls = _inputs()
    errors, lucky, baseline = [], [], []
    for i, case in enumerate(cases):
        cue, expected, xy, truth = case
        error = abs(point(lesson, expected, *xy, child) - truth)
        errors.append(error)
        wrong = 38 + (expected - 38 + 1) % 12
        if abs(point(lesson, wrong, *xy, child) - truth) < .03:
            lucky.append(i + 1)
        baseline.append(_trial(child, lesson, cue, "plain", case, error < .03))

    def condition(key, separate):
        results = []
        for i, case in enumerate(cases):
            prompt = _variants(case[0], i)[key]
            cue, style = strip_style(prompt) if separate else (prompt, "plain")
            row = _trial(child, lesson, cue, style, case, errors[i] < .03)
            if separate:
                want = "json" if key.startswith("json") else "brief" if key == "brief" else "plain"
                if (cue, style) != (case[0], want) or row != baseline[i]:
                    raise RuntimeError(f"Style changed case {i+1} in {key}")
            results.append(row)
        return results

    def summary(rows):
        return dict(found=sum(r["found"] for r in rows),
                    correct=sum(r["correct"] for r in rows),
                    wrong=sum(r["decision"] and not r["correct"] for r in rows),
                    found_ask=sum(r["found"] and not r["decision"] for r in rows),
                    preserved=sum(r["output"] is True for r in rows))

    bb, separated, losses = {}, {}, {}
    for key in _variants("", 0):
        raw = condition(key, False)
        bb[key], separated[key] = summary(raw), summary(condition(key, True))
        if key in ("json_before", "json_after"):
            pairs = list(enumerate(zip(baseline, raw, strict=True), 1))
            losses[key] = dict(
                changed=[i for i, (a, b) in pairs if a["slot"] != b["slot"]],
                found=[i for i, (a, b) in pairs if a["found"] and not b["found"]],
                answers=[i for i, (a, b) in pairs if a["correct"] and b["action"] == "ask"])
    for case, row in reversed(list(zip(cases, baseline, strict=True))):
        if _trial(child, lesson, case[0], "plain", case, row["direct"]) != row:
            raise RuntimeError("Order-dependent result")
    # Keep controls unmodified. They have neither an assigned expert nor input points.
    rows = [dict(id=i, **r) for i, r in enumerate(baseline, 1)]
    for i, text in enumerate(controls, 73):
        action, slot, _ = decision(child, text, lesson["threshold"])
        rows.append(dict(id=i, action=action, slot=slot,
                         **diagnose(decision=action != "answer")))

    i = next(i for i, row in enumerate(baseline) if row["correct"])
    case = cases[i]
    args = (child, lesson, case[0], "json", case, baseline[i]["direct"])
    faults = dict(id=i+1, activated=_trial(*args, override=38+(case[1]-38+1) % 12),
                  output=_trial(*args, damage=True))
    return dict(bb=bb, separated=separated, losses=losses,
                direct=sum(e < .03 for e in errors), max_error=max(errors),
                shifted_numeric_hits=lucky, faults=faults, cases=rows,
                foreign_accepted=[r["id"] for r in rows[72:] if not r["decision"]])


if __name__ == "__main__":
    print(json.dumps(run(), allow_nan=False, separators=(",", ":")))
