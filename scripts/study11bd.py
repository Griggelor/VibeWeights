"""PT11BD: paired trials on the same BB trajectories. No dialogue writes."""
from collections import Counter
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time

import numpy as np
from quantum11ba import matrices
from vibeweights.repair11bd import load, observe, outcome

ROOT = Path(__file__).resolve().parents[1]
BA = ROOT / "docs/evidence/pt11/assimilation11ba/protected.json"
BB = ROOT / "docs/evidence/pt11/compiler11bb/extension.json"
SEEDS = range(11901, 11905)
BD1 = ("weighted", "uniform", "shuffled_weight", "success", "replay")
BD2 = ("contrast", "focus", "shuffled_contrast", "repeat")
# Two expressions for practice, two for transfer, each under four contexts.
PHRASES = (
    ("X-Messung mit Plus-Ausgang", "Plus für die Achse X",
     "positiver Befund der X-Projektion", "Chance auf ein Plus in Basis X"),
    ("Y-Messung mit Plus-Ausgang", "Plus für die Achse Y",
     "positiver Befund der Y-Projektion", "Chance auf ein Plus in Basis Y"),
    ("Null im Z-Basistest", "Z-Achse mit Ausgang Null",
     "Nullbefund der Z-Projektion", "Chance auf Null in Basis Z"),
    ("Heller Ausgang im Interferometer", "Heller Anschluss nach Interferenz",
     "Licht am hellen Port des Interferometers", "Treffer beim hellen Interferenzausgang"),
    ("Singulettkorrelation", "Korrelation beim Singulett",
     "Produktmittel im Singulettversuch", "Korrelation der beiden Singulettmessungen"),
    ("Gleiche Ausgänge im Singulett", "Singulett mit gleichen Ergebnissen",
     "Gleichstand beim Singulettpaar", "identische Anzeigen im Singulettversuch"),
    ("Reinheit nach Dephasierung", "Reinheit nach Phasenverlust",
     "verbliebene Reinheit beim Dephasieren", "Reinheitsgrad unter Dephasierung"),
    ("Bell-Wert für Werner-Mischung", "Bell-Test am Wernerzustand",
     "Werners Bellzahl", "Bellwert des gemischten Wernerpaars"),
    ("Überleben bei Amplitudendämpfung", "Überleben nach Dämpfung der Amplitude",
     "Restanregung bei Amplitudendämpfung", "überlebender Anteil im Dämpfungskanal"),
    ("Varianz von Pauli X", "X-Varianz des Paulioperators",
     "Streuungsquadrat für Pauli X", "Varianz einer Pauli-X-Projektion"),
    ("Treue zum Pluszustand nach Depolarisation", "Plus-Treue nach Depolarisierung",
     "Pluszustandstreue im depolarisierenden Kanal", "Depolarisation und Treue zu Plus"),
    ("Gemeinsames Plus im Phi-Plus-Paar", "Phi-Plus mit zwei positiven Ausgängen",
     "doppeltes Plus am Phi-Plus-Zustand", "beiderseits Plus beim Phi-Plus-Versuch"),
)


@dataclass(frozen=True)
class Case:
    context: str
    question: str
    args: tuple
    slot: int

    def request(self):
        return [self.context + " " + self.question, self.args]


def cases(seed, block, test):
    rng = np.random.default_rng([seed, block, int(test)])
    rows = []
    start = 2 if test else 0
    for i in range(block, 12, 2):
        for j in (start, start + 1):
            target = PHRASES[i][j]
            other = PHRASES[(i + int(rng.integers(1, 12))) % 12][j]
            if test:
                pairs = [("Vorblatt " + other, "Diesmal bitte " + target),
                         ("Beendet wurde " + other, "Nun interessiert mich " + target),
                         ("Aktuelle Messgröße " + target, "Was ergibt die Rechnung?"),
                         ("Auswertung im Labor", "Gesucht wird " + target)]
            else:
                pairs = [("Vorher " + other, "Berechne " + target),
                         ("Archiv " + other, "Bestimme jetzt " + target),
                         ("Gegenstand " + target, "Wie lautet der Wert?"),
                         ("Messreihe", "Ermittle " + target)]
            for context, question in pairs:
                rows.append(Case(context, question, tuple(rng.uniform(-1, 1, 2)), 38 + i))
    rng.shuffle(rows)
    return rows


def softmax(z):
    p = np.exp(z - np.max(z))
    return p / p.sum()


def contrast(p, q):
    return np.clip(np.log(q) - np.log(p), -1., 1.)


def amplify(q, delta):
    factors = np.exp(np.where(q >= .1 * max(q), delta, 0.))
    return q.copy() if np.all(factors == 1.) else q * factors / (q @ factors)


def correct(row, value, reference):
    slot, answer = value
    return bool(slot == row.slot and answer is not None and abs(answer - reference) < .03)


def references(rows):
    exact = matrices(np.array([r.args for r in rows]))
    return [float(v[r.slot - 38]) for r, v in zip(rows, exact, strict=True)]


@dataclass(frozen=True)
class Forecast:
    x: tuple
    distributions: tuple
    choices: tuple
    expected: tuple
    gain: float
    difference: float


def forecast(base, row):
    text = row.request()[0]
    x, y, z = (observe(*base, t) for t in (text, row.question, text))
    if x != z:
        raise ValueError("nonrepeatable observation")
    p, q, r = (softmax(6 * np.array(v)) for v in (x, y, z))
    a, b, c = (int(np.argmax(v)) for v in (p, q, r))
    return Forecast(x, (p, q, r), (a, b, c), (p[a], q[b], r[c]),
                    float(q[b] - p[a]), float(np.log(q[b] / p[b])))


def verify(row, ref, prediction, values, rewards):
    if type(row.slot) is not int or not 38 <= row.slot < 50 or not np.isfinite(ref):
        raise ValueError("missing cause")
    if len(values) != 3 or tuple(v[0] for v in values) != prediction.choices:
        raise ValueError("misattributed action")
    if any(v is None or not np.isfinite(v) for i, v in values if i >= 38):
        raise ValueError("missing calculation")
    if any(not isinstance(flag, bool) for flag in rewards):
        raise ValueError("false reward")
    if tuple(correct(row, v, ref) for v in values) != rewards or rewards[0] != rewards[2]:
        raise ValueError("false reward")


def collect(base, rows):
    # Freeze all anticipations before obtaining the first independent outcome.
    forecasts = [forecast(base, r) for r in rows]
    rewards = []
    for row, ref, f in zip(rows, references(rows), forecasts, strict=True):
        values = [(i, outcome(*base, i, row.args)) for i in f.choices]
        result = tuple(i == row.slot and v is not None and abs(v - ref) < .03
                       for i, v in values)
        verify(row, ref, f, values, result)
        rewards.append(result)
    return forecasts, rewards


def diagnose(samples):
    events = Counter(dict.fromkeys(("common_error", "both_wrong", "retained", "damage", "repair"), 0))
    repairs, damage, errors = [], [], []
    for fs, rs in samples:
        for f, (a, b, _) in zip(fs, rs, strict=True):
            if a != b:
                name = "repair" if b else "damage"
                (repairs if b else damage).append(f.difference)
            elif f.choices[0] == f.choices[1]:
                name = "retained" if a else "common_error"
                events["confidence_only"] += int(f.expected[0] != f.expected[1])
            else:
                name = "both_wrong"
            events[name] += 1
            events["predicted_gain"] += int(f.gain > 0)
            events["gain_and_repair"] += int(f.gain > 0 and b and not a)
            events["gain_and_damage"] += int(f.gain > 0 and a and not b)
            errors.append((f.gain - (int(b) - int(a))) ** 2)
    pairs = [float(x > y) + .5 * (x == y) for x in repairs for y in damage]
    return dict(events, auc=round(float(np.mean(pairs)), 5) if pairs else None,
                gain_mse=round(float(np.mean(errors)), 5))


def curricula(fs, rs, rng):
    n = len(fs)
    steps = [(i, j) for i in range(n) for j in (0, 1)]
    weights = np.array([1 + abs(rs[i][j] - fs[i].expected[j]) for i, j in steps])
    weights /= weights.mean()
    winners = [(i, j) for i, j in steps if rs[i][j]]
    if not winners:
        raise ValueError("no success control")
    repeated = (winners * (1 + len(steps) // len(winners)))[:len(steps)]
    identity = np.eye(len(fs[0].x))

    def signed(choices, scale):
        for (i, j), s in zip(choices, scale, strict=True):
            gain = s if rs[i][j] else -s
            yield fs[i].x, identity[fs[i].choices[j]], gain

    one = np.ones(len(steps))
    arms = dict(weighted=signed(steps, weights), uniform=signed(steps, one),
                shuffled_weight=signed(steps, rng.permutation(weights)),
                success=signed(repeated, one),
                replay=signed([(i, j) for i in range(n) for j in (0, 2)], one))
    deltas = [contrast(*f.distributions[:2]) for f in fs]
    for key in BD2:
        arms[key] = []
    # Circular permutation avoids fixed points. No rewards enter the four targets.
    shift = int(rng.integers(1, n))
    for i, f in enumerate(fs):
        p, q, repeat = f.distributions
        targets = (amplify(q, deltas[i]), q, amplify(q, deltas[(i + shift) % n]), repeat)
        for key, target in zip(BD2, targets, strict=True):
            arms[key].extend([(f.x, target, 1.)] * 2)
    return arms, len({i for i, _ in winners})


def fit(w, updates):
    for x, target, gain in updates:
        x = np.asarray(x)
        pred = softmax(6 * x + w @ x)
        w += .25 * gain * np.outer(target - pred, x)


def isolated(rows, weights):
    with tempfile.TemporaryDirectory() as name:
        work = Path(name)
        for path in [BA, BB] + [ROOT / "src/vibeweights" / f for f in
                               ("child11ba.py", "compiler11bb.py", "repair11bd.py")]:
            shutil.copyfile(path, work / path.name)
        request = dict(requests=[r.request() for r in rows], weights=[w.tolist() for w in weights])
        proc = subprocess.run([sys.executable, "-I", "-S", "-B", "-X", "utf8", "repair11bd.py"],
                              cwd=work, input=json.dumps(request, allow_nan=False),
                              capture_output=True, text=True, timeout=30, env={})
        if proc.returncode:
            raise RuntimeError(proc.stderr[:1000])
        return json.loads(proc.stdout)


def compare(old, new):
    return dict(ok=sum(new), lost=sum(a and not b for a, b in zip(old, new, strict=True)),
                gained=sum(b and not a for a, b in zip(old, new, strict=True)))


def trial(base, seed):
    train = [cases(seed, b, False) for b in (0, 1)]
    test = [cases(seed, b, True) for b in (0, 1)]
    samples = [collect(base, rows) for rows in train]
    diagnostic = diagnose(samples)
    zero = np.zeros((len(base[0].names),) * 2)
    weights = {name: zero.copy() for name in BD1 + BD2}
    distinct = []
    for b, (fs, rs) in enumerate(samples):
        arms, count = curricula(fs, rs, np.random.default_rng([seed, b, 7]))
        distinct.append(count)
        for name, updates in arms.items():
            steps = list(updates)
            if len(steps) != 2 * len(fs):
                raise ValueError("unequal budget")
            fit(weights[name], steps)
        if b == 0:
            early = [w.copy() for w in weights.values()]

    rows = test[0] + test[1]
    ref = references(rows)
    before, *after = isolated(rows, [zero, *weights.values()])
    midway = isolated(test[0], early)
    # Fresh process, reversed order, remove each adapter in turn.
    swap = isolated(rows, [*reversed(weights.values()), zero])
    if swap[::-1] != [before, *after]:
        raise ValueError("restart or swap")
    if len(midway) != len(weights) or any(len(v) != len(test[0]) for v in midway):
        raise ValueError("missing early outcome")
    if any(len(v) != len(rows) for v in after):
        raise ValueError("missing final outcome")
    if any(v[0] != base[0].choose(row.request()[0]) for row, v in zip(rows, before, strict=True)):
        raise ValueError("zero readout changed BB")

    def hits(values):
        n = len(values)
        return [correct(r, v, t) for r, v, t in zip(rows[:n], values, ref[:n], strict=True)]

    baseline = hits(before)
    scores = {}
    for key, mid, end in zip(weights, midway, after, strict=True):
        immediate, final = hits(mid), hits(end)
        old = final[:len(mid)]
        scores[key] = dict(**compare(baseline, final),
                           first=compare(baseline[:len(mid)], immediate),
                           delayed=compare(immediate, old),
                           changed=sum(v != u for v, u in zip(end, before, strict=True)))
    return dict(seed=seed, pre=diagnostic, success_distinct=distinct,
                bb=sum(baseline), scores=scores,
                output_sha256=hashlib.sha256(json.dumps([before, midway, after]).encode()).hexdigest())


def clears(trial_result, group):
    scores = trial_result["scores"]
    main = scores[group[0]]
    controls = [scores[k] for k in group[1:]]
    d = trial_result["pre"]
    if group == BD2 and (d.get("repair", 0) < 5 or d.get("damage", 0) < 5
                         or d["auc"] is None or d["auc"] <= .6):
        return False
    return (main["ok"] >= 2 + max([trial_result["bb"]] + [s["ok"] for s in controls])
            and main["lost"] <= min(s["lost"] for s in controls))


def run():
    started = time.monotonic()
    base = load(BA, BB)
    trials = [trial(base, seed) for seed in SEEDS]
    if time.monotonic() - started > 120:
        raise TimeoutError("PT11BD CPU budget")
    return dict(episodes=96, updates_per_arm=192, forced_test=96, arms=list(BD1 + BD2),
                isolated_swap=True, trials=trials, release=False,
                continue_bd1=all(clears(t, BD1) for t in trials),
                continue_bd2=all(clears(t, BD2) for t in trials))


if __name__ == "__main__":
    print(json.dumps(run(), allow_nan=False))
