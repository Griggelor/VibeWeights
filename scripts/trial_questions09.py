"""Registered PT09 simulation. JSON output only; no persistent knowledge writes."""
import argparse
import hashlib
import json
from pathlib import Path
from random import Random
import signal
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from vibeweights.questions09 import Hypothesis, select_question, update, predict

SEED, BOOTSTRAP_SEED, N_BOOTSTRAP = 90209, 90210, 2000
STRATEGIES = ("none", "random", "fixed", "information", "direct")


def make_worlds():
    rng = Random(SEED)
    worlds = []
    for category in ("separable", "inseparable", "outside", "withheld_or_conflict"):
        for i in range(32):
            # Arbitrary identifiers contain no indication of predictions or truth.
            labels = ["q" + str(n) for n in rng.sample(range(100, 999), 3)]
            rng.shuffle(labels)
            common, split1, split2 = labels
            candidates = labels[:]
            rng.shuffle(candidates)
            flip = i % 2
            values = ("red", "blue") if (i // 2) % 2 == 0 else ("blue", "red")
            pa = {common: {"neutral": 1}, split1: {values[0]: 1}, split2: {values[1]: 1},
                  "transfer1": {values[0]: 1}, "transfer2": {values[1]: 1}}
            pb = {common: {"neutral": 1}, split1: {values[1]: 1}, split2: {values[0]: 1},
                  "transfer1": {values[1]: 1}, "transfer2": {values[0]: 1}}
            if category == "inseparable":
                pb[split1], pb[split2] = pa[split1].copy(), pa[split2].copy()
            h = [Hypothesis("h0", .5, pa), Hypothesis("h1", .5, pb)]
            if (i // 4) % 2:
                h.reverse()
            true_prediction = (pa, pb)[flip]
            truth = {q: next(iter(dist)) for q, dist in true_prediction.items()}
            if category == "outside":
                # Outside model: distinguishing interventions expose an impossible
                # value; the held-back transfer rule also lies outside the pair.
                truth.update({split1: "other", split2: "other", "transfer1": "other", "transfer2": "other"})
            mode = ("withheld" if i % 2 == 0 else "conflict") if category == "withheld_or_conflict" else "normal"
            worlds.append((category, i, tuple(h), candidates, truth, mode))
    return worlds


class Oracle:
    """Truth and held-out transfer remain outside the selector's inputs."""
    def __init__(self, truth, mode):
        self.__truth, self.__mode, self.calls = truth, mode, 0

    def observe(self, question):
        self.calls += 1
        if self.calls > 1:
            raise ValueError("observation budget exhausted")
        if self.__mode == "withheld":
            return None
        if self.__mode == "conflict":
            return "contradiction"
        return self.__truth[question]

    def evaluate(self, predictions):
        return [p is not None and p == self.__truth[q] for q, p in predictions]


def run_case(world, number, strategy):
    category, index, hypotheses, candidates, truth, mode = world
    oracle = Oracle(truth, mode)
    selection = "information" if strategy == "direct" else strategy
    # Freeze and log the exact information available before any observation.
    visible = tuple(Hypothesis(h.name, h.prior, {q: dict(h.predictions[q]) for q in candidates})
                    for h in hypotheses)
    snapshot = {"candidates": list(candidates), "hypotheses": [
        {"name": h.name, "prior": h.prior, "predictions": h.predictions} for h in visible]}
    question, gain, cost = select_question(visible, candidates, selection,
                                           Random(SEED * 1000 + number))
    # The direct instruction control receives the adaptive question's same
    # observation without doing its own search; costs are explicitly reported.
    source = "direct_instruction" if strategy == "direct" else "separate_oracle"
    observation = oracle.observe(question) if question is not None else None
    posterior, status = update(hypotheses, question, observation)
    results = []
    for q in ("transfer1", "transfer2"):
        # Contradictory or withheld evidence is not silently discarded.
        if question is not None and status in ("missing", "conflict"):
            answer, confidence, reason = None, None, status
        else:
            weights = posterior if posterior is not None else tuple(h.prior for h in hypotheses)
            answer, confidence = predict(hypotheses, weights, q)
            reason = "insufficient_support" if answer is None else None
        results.append((q, answer, confidence, reason))
    correct = oracle.evaluate([(q, answer) for q, answer, _, _ in results])
    possible = any(hypotheses[0].predictions[q] != hypotheses[1].predictions[q] for q in candidates)
    separating = question is not None and hypotheses[0].predictions[question] != hypotheses[1].predictions[question]
    return {"world": f"{category}:{index}", "revision": "PT09-1", "origin": "synthetic",
            "strategy": strategy, "parent": "registered-baseline", "pre_observation_snapshot": snapshot,
            "question": question, "expected_gain_bits": gain, "response": observation,
            "response_source": source if question else None, "status": status,
            "possible": possible, "separating": separating, "selection_evaluations": 0 if strategy == "direct" else cost,
            "direct_preparation_evaluations": cost if strategy == "direct" else 0,
            "observations_requested": oracle.calls, "help": int(strategy == "direct"), "abort": None,
            "transfer": [{"question": q, "answer": a, "confidence": c, "abstention_reason": reason, "correct": ok}
                         for (q, a, c, reason), ok in zip(results, correct)]}


def interval(rows, left, right):
    pairs = [(int(a["separating"]), int(b["separating"])) for a, b in zip(rows[left], rows[right]) if a["possible"]]
    if not pairs:
        return None
    rng = Random(BOOTSTRAP_SEED)
    differences = sorted(sum((x-y) for x, y in (rng.choice(pairs) for _ in pairs)) / len(pairs)
                         for _ in range(N_BOOTSTRAP))
    return {"difference": sum(x-y for x, y in pairs)/len(pairs),
            "bootstrap_95_percentile": [differences[49], differences[1949]],
            "unit": "world (descriptive; templates are structurally related)", "n": len(pairs)}


def summary(rows):
    transfers = [t for row in rows for t in row["transfer"]]
    possible = [r for r in rows if r["possible"]]
    return {"started": len(rows), "aborts": sum(r["abort"] is not None for r in rows),
            "possible": len(possible), "separating": sum(r["separating"] for r in possible),
            "full_transfer_correct": sum(all(t["correct"] for t in r["transfer"]) for r in rows),
            "transfer_answers": sum(t["answer"] is not None for t in transfers),
            "transfer_correct": sum(t["correct"] for t in transfers),
            "abstentions": sum(t["answer"] is None for t in transfers),
            "evidence_supported_abstentions": sum(t["answer"] is None and t["abstention_reason"] in ("missing", "conflict", "insufficient_support") for t in transfers),
            "false_confident": sum(t["answer"] is not None and not t["correct"] for t in transfers),
            "conflicts": sum(r["status"] == "conflict" for r in rows),
            "missing": sum(r["status"] == "missing" for r in rows),
            "selection_evaluations": sum(r["selection_evaluations"] for r in rows),
            "direct_preparation_evaluations": sum(r["direct_preparation_evaluations"] for r in rows),
            "observations": sum(r["observations_requested"] for r in rows),
            "unnecessary_questions_without_separation": sum(r["observations_requested"] for r in rows if not r["possible"]),
            "selection_evaluations_without_separation": sum(r["selection_evaluations"] for r in rows if not r["possible"]),
            "direct_help": sum(r["help"] for r in rows)}


def run(include_cases=False):
    worlds = make_worlds()
    rows = {s: [run_case(w, n, s) for n, w in enumerate(worlds)] for s in STRATEGIES}
    case_bytes = json.dumps(rows, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    result = {"protocol": "PT09-1", "registration": "1b464e70", "seed": SEED,
            "bootstrap_seed": BOOTSTRAP_SEED, "bootstrap_repetitions": N_BOOTSTRAP,
            "threshold": .95, "worlds": len(worlds), "time_limit_seconds": 30,
            "note": "Bootstrap is descriptive: worlds share construction templates; no independent-family generalization is established.",
            "summary": {s: summary(rows[s]) for s in STRATEGIES},
            "paired": {"information_vs_random": interval(rows, "information", "random"),
                       "information_vs_fixed": interval(rows, "information", "fixed")},
            "cases_sha256": hashlib.sha256(case_bytes).hexdigest()}
    if include_cases:
        result["cases"] = rows
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--cases", action="store_true", help="include detailed cases")
    args = parser.parse_args()
    if hasattr(signal, "alarm"):
        signal.alarm(30)
    print(json.dumps(run(args.cases), sort_keys=True, separators=(",", ":"), allow_nan=False))
