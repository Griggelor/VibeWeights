"""Two levels of communication on private BB copies. No exam during evolution."""
import json
from pathlib import Path
import subprocess
import sys
import time

import numpy as np

from vibeweights.repair11bd import load, observe
from vibeweights.society11bh2 import MODES, PEOPLE, Population, advance, communicate, misroute, relay, reports, seed_population

ROOT = Path(__file__).resolve().parents[1] / "docs/evidence/pt11"
SEEDS = range(101000, 101008)
# Two descriptions used for practice and an alternative wording for assessment.
NAMES = (
    ("Plusereignis an X", "X-Messung mit Plusbefund", "positiver Ausgang entlang der X-Achse"),
    ("Plusereignis an Y", "Y-Messung mit Plusbefund", "positiver Ausgang entlang der Y-Achse"),
    ("Nullereignis an Z", "Z-Test mit Nullbefund", "Chance der Null in der Z-Basis"),
    ("Heller Port", "Interferometer mit hellem Ausgang", "Wahrscheinlichkeit am hellen Interferenzanschluss"),
    ("Singulett-Produkt", "Korrelation beim Singulettpaar", "Korrelationswert für ein Singulett"),
    ("Gleichheit im Singulett", "Ausgangsgleichheit beim Singulett", "übereinstimmende Ausgänge am Singulettpaar"),
    ("Reinheit nach Phasenverlust", "Dephasierung und Reinheitswert", "Reinheit des dephasierten Zustandes"),
    ("Bellzahl für Werner", "Belltest an der Werner-Mischung", "Bell-Wert des Wernerzustands"),
    ("Überlebenschance nach Dämpfung", "Überleben nach Amplitudenverlust", "verbleibende Anregung nach Amplitudendämpfung"),
    ("Streuung an Pauli X", "Paulioperator X und Varianz", "Varianz für die Pauli-X-Messung"),
    ("Plustreue nach Depolarisation", "Depolarisierung und Plus-Treue", "Treue zum Pluszustand nach Depolarisierung"),
    ("Phi-Plus-Doppeltreffer", "gemeinsames Plus bei Phi-Plus", "zweimal positiver Ausgang im Phi-Plus-Paar"),
)
TEMPLATES = {
    "private": ("Ablage {old}. Rechne {new}.", "Ermittle {new}. Erledigt ist {old}."),
    "calibration": ("Schließe {old} ab und bearbeite {new}.",),
    "lesson": ("Nachtrag zu {old} entfällt. Gewünscht ist {new}.", "Bitte {new} statt {old}."),
    "exam": ("Schichtwechsel. Übergabe von {old} an {new}.",
             "Der Auftrag lautet {new}. Der Posten {old} ist schon erledigt."),
}


def slips(part):
    for i, words in enumerate(NAMES):
        for j, other in enumerate(NAMES):
            distance = min((i-j) % 12, (j-i) % 12)
            if distance not in {"private": (1, 2), "calibration": (3,), "lesson": (4,), "exam": (5, 6)}[part]:
                continue
            for k, template in enumerate(TEMPLATES[part]):
                old = other[k] if part == "exam" else other[0]
                new = words[2 if part == "exam" else 1]
                yield template.format(old=old, new=new), 38+i, 38+j


def examples(base, part):
    rows = list(slips(part))
    x = np.array([observe(*base, text) for text, _, _ in rows])
    return x, np.array([target for _, target, _ in rows])


def histories(private, calibration, questions, seed):
    start = seed_population(*private, seed)
    order = np.random.default_rng(seed+100).permutation(len(questions)).reshape(3, 16)
    records = {}
    for mode in MODES:
        states, teachers, choices = [start], [], []
        for batch in order:
            new, source, child = advance(states[-1], calibration, questions[batch], mode)
            states.append(new)
            teachers.append(source)
            choices.append(child)
        records[mode] = (states, np.stack(teachers), np.stack(choices))
    # Matched fork of generation 1. Change only the second teacher, then restore routing.
    switched = [records["11"][0][1]]
    for batch, mode in zip(order[1:], ("replace", "11"), strict=True):
        switched.append(advance(switched[-1], calibration, questions[batch], mode)[0])
    records["switched"] = switched
    return records


def individual(weights, x):
    # No child, peer, calibration or rule is an argument to this calculation.
    return (6*x + x @ weights.T).argmax(axis=1)


def isolated(weights, x):
    code = """
import json, math, sys
heads, points = json.load(sys.stdin)
def predict(w, x):
    return max(range(50), key=lambda k: 6*x[k]+math.fsum(a*b for a,b in zip(w[k],x)))
json.dump([[predict(w,x) for x in points] for w in heads],sys.stdout)
"""
    p = subprocess.run([sys.executable, "-I", "-S", "-B", "-c", code],
                       input=json.dumps([weights.tolist(), x.tolist()], allow_nan=False),
                       text=True, capture_output=True, check=True, timeout=30)
    return np.array(json.loads(p.stdout))


def assess(records, other, calibration, exam):
    x, y = exam
    score, alone, together = [], [], []
    for mode in MODES:
        states, _, _ = records[mode]
        peers = np.stack([communicate(s, x, mode)[0].argmax(axis=-1) == y for s in states])
        private = np.array([[individual(pair[0], x) == y for pair in s.weights] for s in states])
        score.append(peers.mean(axis=(1, 2)))
        together.append(peers.all(axis=1).mean(axis=1))
        alone.append(private.mean(axis=(1, 2)))
    switched = np.array([[individual(pair[0], x) == y for pair in s.weights]
                         for s in records["switched"]])
    states, source, child = records["11"]
    final = states[-1]
    reference = communicate(final, x, "11")[0]
    frozen = np.stack([communicate(final, x, mode)[0].argmax(axis=-1) for mode in MODES])
    ref = reference.argmax(axis=-1)
    logits = reports(final.weights, x, "11")[0]
    random_check = np.array([
        (relay(logits, final.reliability, final.preference, "shuffle", seed)[0].argmax(axis=-1) == y).mean()
        for seed in range(103000, 103032)])
    restored = np.array_equal(reference, communicate(final, x, "11")[0])
    # Only the gate crosses lines. The fresh recipients determine their own reliabilities.
    fresh = other["11"][0][0]
    cx, cy = calibration
    reliability = (communicate(fresh, cx, "10")[0].argmax(axis=-1) == cy).mean(axis=1)
    transfer = []
    for preference in (np.zeros(3), final.preference):
        new = Population(fresh.weights, preference, reliability)
        transfer.append((communicate(new, x, "11")[0].argmax(axis=-1) == y).mean())
    counts = np.stack([np.bincount(g.ravel(), minlength=3) for g in source])
    return dict(recipient=score, solo=alone, unanimous_correct=together, transfer=transfer,
                switched_solo=switched.mean(axis=(1, 2)),
                frozen=(frozen == y).mean(axis=(1, 2)), changed=(frozen != ref).sum(axis=(1, 2)),
                restored=restored, sources=counts, internal=child.sum(axis=(1, 2)), random_check=random_check,
                switch_teacher=(source[:, :, 1:] != source[:, :, :-1]).sum(),
                gate=np.stack([s.preference for s in states]))


def summarize(rows):
    a = {key: np.stack([r[key] for r in rows]) for key in rows[0]}
    result = {key: a[key].mean(axis=0).round(6).tolist() for key in
              ("recipient", "solo", "unanimous_correct", "transfer", "frozen", "gate", "switched_solo")}
    checks = a["random_check"].mean(axis=0)
    result["different_cycles"] = dict(mean=round(float(checks.mean()), 6),
                                      sd=round(float(checks.std(ddof=1)), 6))
    result["switch_teacher"] = int(a["switch_teacher"].sum())
    result["internal"] = a["internal"].sum(axis=0).tolist()
    result["changed"] = a["changed"].sum(axis=0).tolist()
    result["sources"] = a["sources"].sum(axis=0).tolist()
    result["restored"] = bool(a["restored"].all())
    final = a["recipient"][:, :, -1]
    both = MODES.index("11")
    best = max((0, 1, 2, 4), key=lambda k: final[:, k].mean())
    diff = final[:, both] - final[:, best]
    transfer = a["transfer"][:, 1] - a["transfer"][:, 0]
    result.update(best=MODES[best], wins=int((diff > 0).sum()), delta=round(float(diff.mean()), 6),
                  sd=round(float(diff.std(ddof=1)), 6), transfer_wins=int((transfer > 0).sum()),
                  transfer_meets=bool(transfer.mean() >= .02 and (transfer > 0).sum() >= 6),
                  meets=bool(diff.mean() >= .02 and (diff > 0).sum() >= 6 and result["restored"]
                             and all(a["frozen"][:, both].mean() > a["frozen"][:, k].mean() for k in (1, 2))
                             and a["solo"][:, both, -1].mean() >= a["solo"][:, 0, -1].mean()))
    return result


def run():
    start = time.process_time()
    wall = time.monotonic()
    base = load(ROOT/"assimilation11ba/protected.json", ROOT/"compiler11bb/extension.json")
    private = examples(base, "private")
    calibration = examples(base, "calibration")
    questions, _ = examples(base, "lesson")
    lines = [histories(private, calibration, questions, seed) for seed in SEEDS]
    frozen = time.process_time()
    exam = examples(base, "exam")
    rows = [assess(line, lines[(i+1) % len(lines)], calibration, exam) for i, line in enumerate(lines)]
    result = summarize(rows)
    heads = np.concatenate([line["11"][0][-1].weights[:, 0] for line in lines])
    expected = np.stack([individual(w, exam[0]) for w in heads])
    if not np.array_equal(expected, isolated(heads, exam[0])):
        raise ValueError("isolated child differs")
    end = time.process_time()
    elapsed = time.monotonic() - wall
    return dict(modes=MODES, lines=len(lines), generations=3, recipients=3, exam=len(exam[0]),
                private_labels=96, shared_labels=24, unlabelled=48, isolated_matches=expected.size,
                report=result, training_cpu_s=round(frozen-start, 3), exam_parent_cpu_s=round(end-frozen, 3),
                same_class_after_shuffle=int((exam[1][misroute(len(exam[1]))] == exam[1]).sum()),
                wall_s=round(elapsed, 3), within_budget=max(elapsed, end-start) <= 90, adopted=False)


if __name__ == "__main__":
    print(json.dumps(run(), allow_nan=False, indent=2))
