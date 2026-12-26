"""Six-number transfer from a driving task to new shipping interactions."""
import hashlib
import inspect
import json
import math
from pathlib import Path
import random
import shutil
import statistics
import subprocess
import sys
import tempfile

from vibeweights.adaptive11bm import Adaptive, AdaptivePractice, OutcomePolicy


ROOT = Path(__file__).resolve().parents[1]
MODULE = ROOT / "src/vibeweights"
FROZEN = "6099f3323028b492155a9ceec73e63dc0914e7099bc4c9b8fdcc082bf9636aad"
MECHANISMS = ("stable", "reversal", "periodic", "random")


def donor(i):
    cases = random.Random(61000 + i)
    rng = random.Random(63000 + i)
    learner = Adaptive()
    fields = ("halt", "zeit")
    replies = 0
    for _ in range(192):
        speed = cases.choice((2, 6, 14, 18))
        facts = {"tempo": speed}
        values = {"halt": cases.randint(1, 20), "zeit": cases.randint(1, 20)}
        if cases.random() >= .15:
            values[fields[int((speed > 10) ^ (cases.random() < .1))]] = 0
        key = learner.choose(fields, facts, rng)
        closed = values[key] == 0
        learner.observe(fields, facts, key, closed)
        replies += 2 - int(closed)
    return learner.method(), replies


def shipping(i, j):
    rng = random.Random(62000 + 100*j + i)
    tasks = []
    for t in range(96):
        x = rng.choice((11, 24, 64, 78))
        if j == 0:
            limit = x > 50
        elif j == 1:
            limit = (x > 50) ^ (t >= 48)
        elif j == 2:
            limit = (t // 12) % 2 == 1
        elif j == 3:
            limit = rng.random() < .5
        else:
            raise ValueError("condition")
        cost = rng.randint(1, 20)
        threshold = rng.randint(x+1, 100)
        if rng.random() >= .15:
            if limit ^ (rng.random() < .1):
                threshold = rng.randint(0, x)
            else:
                cost = 0
        tasks.append((x, cost, threshold))
    return tasks


def play(tasks, seed, *, prior=None, counter=None, dialog=False):
    rng = random.Random(seed)
    agent = Adaptive(prior)
    if agent.banks:
        raise ValueError("state leak")
    if dialog:
        live = AdaptivePractice(None, None, None, seed, prior=prior)
    groups = {}
    choices, costs = [], []
    fields = ("porto", "freigrenze")
    for x, cost, threshold in tasks:
        facts = {"warenwert": x}
        if counter is None:
            action = agent.choose(fields, facts, rng)
        else:
            rule, decay = counter
            side = {"global": 0, "half": int(x > 50), "exact": x}[rule]
            if side not in groups:
                groups[side] = OutcomePolicy(decay)
            policy = groups[side]
            action = policy.choose(fields, rng)
        closed = cost == 0 if action == "porto" else x >= threshold
        if counter is None:
            agent.observe(fields, facts, action, closed)
        else:
            policy.observe(fields, action, closed)
        choices.append(action)
        costs.append(2 - int(closed))
        if dialog:
            values = {"porto": cost, "freigrenze": threshold}
            reply = live.execute(f"Versand Warenwert {x} Euro")
            if reply.get("field") != action:
                raise ValueError("dialog action")
            for _ in range(costs[-1]):
                key = reply["field"]
                reply = live.execute(f"Angabe {key} {values[key]} Euro")
            expected = 0 if x >= threshold else cost
            if (reply["kind"] != "result" or reply["value"] != expected
                    or live.policy.export() != agent.export() or live.updates != len(choices)):
                raise ValueError("dialog result or state")
    return choices, costs


def recipient(i, prior):
    if type(prior) is not list or len(prior) != 6:
        raise ValueError("six weights required")
    result = []
    for j in range(4):
        tasks = shipping(i, j)
        seed = 64000 + 100*j + i
        runs = {}
        for name, p in (("neutral", None), ("learned", prior), ("swapped", prior[3:]+prior[:3])):
            runs[name] = play(tasks, seed, prior=p)
        for rule, decay in (("global", 1.), ("global", .85), ("half", 1.), ("half", .85), ("exact", 1.)):
            runs[f"{rule}_{decay}"] = play(tasks, seed, counter=(rule, decay))
        # Secondary diagnostic interventions added after the confirmatory run.
        # Preserve one marginal of the six weights and flatten the other.
        mass = sum(prior[3:])
        context = [(1-mass)/3]*3 + [mass/3]*3
        rates = [(prior[r]+prior[r+3])/2 for r in range(3)]*2
        fixed = [1/60]*6
        fixed[3] += .9
        diagnostics = {}
        for tag, weights in (("context_only", context), ("rates_only", rates), ("fixed", fixed)):
            _, costs = play(tasks, seed, prior=weights)
            diagnostics[tag] = sum(costs)
        base, before = runs["neutral"]
        choices, after = runs["learned"]
        if base[:2] != choices[:2] or base[:2] != runs["swapped"][0][:2]:
            raise ValueError("premature use of split")
        if i == 0:
            probe = tasks[:12] + tasks[45:52]
            play(probe, seed, prior=prior, dialog=True)
        result.append(dict(
            diagnostics=diagnostics,
            first_half={k: sum(c[:48]) for k, (_, c) in runs.items()},
            costs={k: sum(c) for k, (_, c) in runs.items()},
            early={k: sum(c[:24]) for k, (_, c) in runs.items()},
            changed=sum(a != b for a, b in zip(base, choices, strict=True)),
            saved=sum(a > b for a, b in zip(before, after, strict=True)),
            extra=sum(a < b for a, b in zip(before, after, strict=True)),
        ))
    return result


def isolated_source():
    # The fresh process has no donor generator or training seed. Only the six
    # numbers travel on stdin. The line number on argv seeds the new experiment.
    return """import json, random, sys
sys.path.insert(0, ".")
from vibeweights.adaptive11bm import Adaptive, AdaptivePractice, OutcomePolicy

def audit(event, args):
    if event == "open" or event.startswith(("socket.", "subprocess.", "os.system", "import", "ctypes.")):
        raise RuntimeError(event)
sys.addaudithook(audit)
""" + "\n".join(inspect.getsource(f) for f in (shipping, play, recipient)) + """
json.dump(recipient(int(sys.argv[1]), json.load(sys.stdin)), sys.stdout, allow_nan=False)
"""


def restart(i, prior):
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        pkg = root / "vibeweights"
        pkg.mkdir()
        (pkg / "__init__.py").write_bytes(b"")
        for name in ("adaptive11bm", "questions11bc", "outcomes11bl", "access11bc", "compiler11bb"):
            shutil.copyfile(MODULE / (name + ".py"), pkg / (name + ".py"))
        (root / "worker.py").write_text(isolated_source(), encoding="utf-8")
        run = subprocess.run(
            [sys.executable, "-I", "-S", "-B", "-X", "utf8", "worker.py", str(i)],
            input=json.dumps(prior, allow_nan=False), text=True, capture_output=True,
            cwd=root, env={}, timeout=60, check=False,
        )
        if run.returncode:
            raise RuntimeError(run.stderr[:500])
        return json.loads(run.stdout)


def paired(diff):
    avg = statistics.mean(diff)
    radius = 2.039514 * statistics.stdev(diff) / math.sqrt(len(diff))
    return dict(mean=avg, interval=[avg-radius, avg+radius],
                wins=sum(d > 0 for d in diff), ties=diff.count(0), losses=sum(d < 0 for d in diff))


def summary(rows):
    if len(rows) != 32:
        raise ValueError("incomplete cohort")
    totals = {k: sum(row["costs"][k] for row in rows) for k in rows[0]["costs"]}
    simple = min((k for k in totals if k not in ("neutral", "learned", "swapped")), key=totals.get)
    def gain(field, control):
        return paired([r[field][control]-r[field]["learned"] for r in rows])
    effect = gain("costs", "neutral")
    evidence = (effect["mean"] >= 1 and effect["interval"][0] > 0 and totals["learned"] < totals["swapped"])
    return dict(totals=totals, best_simple=simple, vs_simple=gain("costs", simple),
                diagnostics={k: sum(row["diagnostics"][k] for row in rows) for k in rows[0]["diagnostics"]},
                first_half={k: sum(row["first_half"][k] for row in rows) for k in totals},
                vs_neutral=effect, vs_swapped=gain("costs", "swapped"),
                early_totals={k: sum(row["early"][k] for row in rows) for k in totals},
                early_vs_neutral=gain("early", "neutral"),
                differences={k: sum(r[k] for r in rows) for k in ("changed", "saved", "extra")},
                evidence=evidence, practical=evidence and totals["learned"] < totals[simple])


def main():
    code = (MODULE / "adaptive11bm.py").read_bytes().replace(b"\r\n", b"\n")
    if hashlib.sha256(code).hexdigest() != FROZEN:
        raise ValueError("not the frozen Adaptive")
    lines = []
    for i in range(32):
        prior, cost = donor(i)
        lines.append(dict(line=i, prior=prior, donor_cost=cost, outcomes=restart(i, prior)))
    report = dict(frozen=FROZEN, lines=lines,
                  mean_prior=list(map(statistics.mean, zip(*(r["prior"] for r in lines), strict=True))),
                  conditions={name: summary([r["outcomes"][j] for r in lines])
                              for j, name in enumerate(MECHANISMS)})
    target = ROOT / "tmp/bm/method.json"
    target.parent.mkdir(exist_ok=True, parents=True)
    target.write_text(json.dumps(report, allow_nan=False, separators=(",", ":")) + "\n", encoding="utf-8")
    print(json.dumps(report["conditions"], indent=2))


if __name__ == "__main__":
    main()
