"""Exploratory PT11G6 Brier scores for already frozen final heads.

Run after replay_revision11g.py. Recreate the 512 common exam scenes per seed,
verify the run digests against the report and cross-check all decisions. This
analysis has no training path and does not change the original trial verdict.
"""
import argparse
import json
from math import fsum
from pathlib import Path

from replay11g import draw, infer
from replay_revision11g import (MODES, POLICIES, PREFIXES, ROLES, SEEDS, SETTINGS,
                               VERSION, WORLDS, check, digest, encode, label, stream)


def score(world, core, exam, run, recorded):
    hits, loss = {}, []
    for owner in ROLES:
        pair = run["heads"][owner]
        hits[owner] = set()
        for i, x in enumerate(exam):
            target = label(world, owner, x)
            p = infer(core, pair, x)[1]
            check(0 <= p <= 1, "invalid probability")
            loss.append((p-target)**2)
            if (p >= .5) == target:
                hits[owner].add(i)
    counts = [len(hits["a"]), len(hits["b"]), len(hits["a"] & hits["b"])]
    check(encode(counts) == encode(recorded["after"]) == encode(run["results"]),
          "final exam differs")
    return fsum(loss)/len(loss)


def summarize(rows, prefix):
    methods = {}
    for policy in POLICIES:
        values = [row[f"{prefix}_{policy}"] for row in rows]
        metrics = {"mean_brier": round(fsum(values)/len(values), 12)}
        if policy != "review":
            diffs = [v-row[f"{prefix}_review"] for v, row in zip(values, rows, strict=True)]
            # Positive values favor review. Compare unrounded scores within each seed.
            metrics.update(control_minus_review=round(fsum(diffs)/len(diffs), 12),
                           review_wins=sum(d > 0 for d in diffs), ties=diffs.count(0.))
        methods[policy] = metrics
    return methods


def final_losses(folder, report):
    data = json.loads(report.read_text(encoding="utf-8"))
    groups = data["groups"]
    check(data["protocol"] == VERSION and set(groups) == set(SETTINGS), "wrong report")
    exams = {}
    for seed in SEEDS:
        rng = stream(f"{VERSION}:exam:{seed}")
        exams[seed] = [draw(rng) for _ in range(512)]
        check(len(set(exams[seed])) == 512, seed, "repeated exam input")
    fields, origins = {}, {}
    for setting in SETTINGS:
        check(set(groups[setting]) == set(WORLDS), setting, "worlds")
        fields[setting] = {}
        for world in WORLDS:
            rows = groups[setting][world]
            check([row["seed"] for row in rows] == list(SEEDS), setting, world, "starts")
            scores = []
            for row in rows:
                seed = row["seed"]
                source = folder/f"{seed}-{setting}-{world}.json"
                journal = json.loads(source.read_text(encoding="utf-8"))
                check((journal["seed"], journal["setting"], journal["world"]) ==
                      (seed, setting, world), source, "context")
                base, runs = journal["base"], journal["runs"]
                check(origins.setdefault(seed, digest(base)) == digest(base), source, "base")
                check(set(runs) == set(row["results"]) == MODES and
                      digest(runs) == row["record"], source, "journal")
                scores.append({key: score(world, base["shared"], exams[seed], run,
                                          row["results"][key]) for key, run in runs.items()})
            fields[setting][world] = {s: summarize(scores, s) for s in PREFIXES}
    return dict(protocol="pt11g6-exploratory-final-brier-v1", parent=digest(data),
                starts=len(SEEDS), decisions_per_start=1024, fields=fields)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--journal-dir", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()
    print(encode(final_losses(args.journal_dir, args.report)))
