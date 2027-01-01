"""Independent PT12C full-budget replay. Run python -I check.py [--self-test]."""
import hashlib
import itertools
import json
from pathlib import Path
import sys

import numpy as np


DOMAINS = ("capital", "german", "symbol")
HOSTS = ("base", "instruct", "short")


def _partition(lines):
    facts = {}
    for line in lines:
        domain, subject, *answers = line.split("\t")
        key = (domain, subject)
        if domain not in DOMAINS or key in facts or not answers or not all(answers):
            raise ValueError(f"invalid fact {key}")
        facts[key] = "|".join(answers).split("|")
    audit, old, new = {}, [], []
    for domain in DOMAINS:
        keys = sorted((k for k in facts if k[0] == domain),
                      key=lambda k: hashlib.sha256(f"PT12/{domain}/{k[1]}".encode()).hexdigest())
        if len(keys) != 60:
            raise ValueError(f"incomplete {domain}")
        audit.update((k, facts[k]) for k in keys[:12])
        old.extend(keys[12:36])
        new.extend(keys[36:54])
    return set(facts), audit, old, new


def _correct(domain, reply, options):
    if domain == "symbol":
        return reply in options
    return reply.casefold() in {s.casefold() for s in options}


def _features(row):
    gaps = np.asarray(row["gaps"], dtype=float)
    z = np.asarray(row["features"], dtype=float).reshape(2, 96)
    lengths = np.linalg.norm(z, axis=1, keepdims=True)
    if (gaps.ndim != 1 or not 1 <= gaps.size <= 8 or not np.isfinite(gaps).all()
            or np.any(gaps < 0) or not np.isfinite(lengths).all() or np.any(lengths == 0)
            or not isinstance(row["stopped"], bool)):
        raise ValueError("invalid observation")
    g = np.array([gaps[0], gaps.min(), gaps.mean()])
    return np.concatenate(([1.0], [row["domain"] == d for d in DOMAINS],
                           g / (1 + g), [row["stopped"]], (z / lengths).ravel()))


def _fit(x, y):
    u, s, vt = np.linalg.svd(x, full_matrices=False)
    return vt.T @ ((s / (s*s + 1)) * (u.T @ y))


def _evaluate(rows, partition):
    keys, audit, old, new = partition
    indexed = {(r["domain"], r["subject"]): r for r in rows}
    if len(rows) != len(keys) or indexed.keys() != keys:
        raise ValueError("incomplete or duplicate observations")
    if any(not isinstance(r["answer"], str) for r in rows):
        raise ValueError("invalid answer")
    x = np.stack([_features(indexed[k]) for k in audit])
    y = np.array([1 if _correct(k[0], indexed[k]["answer"], audit[k]) else -1
                  for k in audit])
    coefficients = _fit(x, y)
    return {k: (indexed[k]["answer"], _features(indexed[k]) @ coefficients)
            for k in old + new}


def _choose(previous, offer):
    old, baseline = previous
    answer, score = offer
    if answer and score > 0 and (not old or score > baseline):
        return answer
    return old or None


def verify():
    """Return prospective answers only, without test labels or learner imports."""
    folder = Path(__file__).resolve().parent
    partition = _partition((folder / "facts.tsv").read_text("utf8").splitlines())
    _, _, old, new = partition
    hosts = {}
    for name in HOSTS:
        capture = json.loads((folder / (name + ".json")).read_text("utf8"))
        if capture["name"] != name:
            raise ValueError(f"wrong host in {name}.json")
        hosts[name] = _evaluate(capture["rows"], partition)
    return {f"{a}>{b}": {k: _choose(hosts[a][k] if k in old else (None, 0), hosts[b][k])
                          for k in old + new}
            for a, b in itertools.permutations(HOSTS, 2)}


def _test():
    # One row has squared norm 3. Unit penalty gives weights x/4.
    np.testing.assert_allclose(_fit(np.array([[1., 1., -1.]]), [1]), [.25, .25, -.25])
    row = dict(domain="symbol", stopped=True, gaps=[3, 0, 3],
               features=[3, 4] + [0]*94 + [-12] + [0]*95)
    np.testing.assert_allclose(_features(row), [1, 0, 0, 1, .75, 0, 2/3, 1, .6, .8]
                               + [0]*94 + [-1] + [0]*95)
    for before, after, expected in [
        (("A", .6), ("B", .6), "A"), (("A", .6), ("B", .7), "B"),
        (("A", -.4), ("B", 0), "A"), (("", .8), ("B", .1), "B"),
        (("A", -.2), ("", .8), "A"), ((None, 0), ("B", -.1), None),
    ]:
        if _choose(before, after) != expected:
            raise AssertionError((before, after))
    if _correct("symbol", "fe", ["Fe"]) or not _correct("german", "ROSS", ["Roß"]):
        raise AssertionError("case handling")

    # Balance labels within each domain. Only the first latent coordinate
    # separates good from bad. Reverse order and change every taught label.
    lines = [f"{d}\t{i}\tX\tY|Z" for d in DOMAINS for i in range(60)]
    partition = _partition(lines)
    _, audit, old, new = partition
    held = sorted(partition[0].difference(audit, old, new))
    rows = [dict(row, domain=d, subject=q, answer="Z" if i % 2 else "bad",
                 features=[1 if i % 2 else -1] + [0]*95 + [1] + [0]*95)
            for i, (d, q) in enumerate(list(audit) + old + new + held)]
    scores = _evaluate(rows, partition)
    if len(scores) != 126 or any((s > 0) != (a == "Z") for a, s in scores.values()):
        raise AssertionError("latent separation")
    changed = _partition([line if tuple(line.split("\t")[:2]) in audit
                          else line.replace("X\tY|Z", "bad") for line in reversed(lines)])
    if _evaluate(rows[::-1], changed) != scores:
        raise AssertionError("order dependence or label leakage")


if __name__ == "__main__":
    _test()
    if sys.argv[1:] != ["--self-test"]:
        for pair, replies in verify().items():
            print(pair, sum(a is not None for a in replies.values()), "/", len(replies))
