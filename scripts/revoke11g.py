"""Audit two independent PT11G withdrawals on a frozen classroom.

A missing teaching label removes one local update. A missing probe invalidates
the entire paired reward. In either case all subsequent choices are replayed.
"""
from math import fsum

from vibeweights import guard11e
from vibeweights.school10 import digest, require


def _record(run):
    # Diagnostic caches need not exist when resuming from the eighth round.
    return digest([run[k] for k in ("origin", "checkpoint", "events", "heads", "proof")])


def _verify(base, run):
    prefix, proof = run["checkpoint"]
    events = run["events"]
    require(digest(prefix) == digest(events[:8]), "foreign lesson prefix")
    guard11e.restore(base, run["origin"], 8, prefix, *proof)
    heads = guard11e.restore(base, run["origin"], 24, events, *run["proof"])
    require(digest(heads) == digest(run["heads"]), "unsealed final weights")


def _targets(events):
    # Mixed batches teach the three own questions first. An unavailable or
    # infeasible construction has no evidence to withdraw. Zero is evidence.
    mix = next(((n, "a", "train", i)
                for n, event in enumerate(events[8:], 9)
                if event["a"]["source"] == "mix" and event["a"]["axis"] is not None
                for i in range(3, 6) if event["a"]["labels"][i] is not None), None)
    probe = (9, "a", "probe", 0) if events[8]["a"]["probe"][0] is not None else None
    return {"train": mix, "probe": probe}


def _choices(events, owner):
    # Reconstruct the fixed order from the four compulsory opening rounds.
    # This intentionally uses neither progress11g nor a stored estimate cache.
    order = [e[owner]["source"] for e in events[:4]]
    require(set(order) == {"own", "peer", "mix", "make"}, "wrong exploration order")
    observations = {source: [] for source in order}
    forced = dict(enumerate(order, 1)) | dict(zip((5, 10, 15, 20), order, strict=True))
    for n, event in enumerate(events, 1):
        row = event[owner]
        scores = {s: fsum(values[-8:]) / (1 + min(len(values), 8))
                  for s, values in observations.items()}
        expected = forced.get(n) or max(order, key=lambda s: round(scores[s], 12))
        require(row["source"] == expected and row["estimate"] == scores[expected],
                "source or estimate used stale feedback")
        if row["gain"] is not None:
            observations[expected].append(row["gain"])


def _verify_change(original, revised, key):
    n, owner, kind, i = key
    old, new = original["events"], revised["events"]
    require(original["origin"] == revised["origin"] and
            digest(original["checkpoint"]) == digest(revised["checkpoint"]) and
            digest(old[:n-1]) == digest(new[:n-1]), "changed past")
    require(digest([e["b"] for e in old]) == digest([e["b"] for e in new]) and
            digest(original["heads"]["b"]) == digest(revised["heads"]["b"]),
            "withdrawal affected independent partner")
    require(all(x["a"]["offer"] == y["a"]["offer"] and x["a"]["axis"] == y["a"]["axis"]
                for x, y in zip(old, new, strict=True)), "changed menu-based request or offer")

    before, after = old[n-1][owner], new[n-1][owner]
    field = "labels" if kind == "train" else "probe"
    answers = list(before[field])
    require(type(answers[i]) is int and answers[i] in (0, 1), "missing withdrawal evidence")
    answers[i] = None
    # The sources, order, questions and all other labels were already fixed.
    reward = after["gain"] if kind == "train" else None
    if kind == "train":
        require(type(reward) in (float, int) and abs(reward) <= 1, "missing revised reward")
    require(digest(before | {field: answers, "gain": reward}) == digest(after),
            "incorrect intervention or same-round leak")


def revoke(base, run, rerun, grade):
    """Check clean restart, each replay from round 8 and complete retraining."""
    stamp, clean = digest(base), _record(run)
    _verify(base, run)
    for owner in ("a", "b"):
        _choices(run["events"], owner)
    saved = run["checkpoint"]
    require(_record(rerun(resume=saved)) == clean, "clean restart differs")

    # Finish both interventions before calling the external exam adapter.
    corrected = {}
    for kind, key in _targets(run["events"]).items():
        if key is None:
            continue
        revised = rerun(resume=saved, remove=key)
        require(_record(revised) == _record(rerun(remove=key)), "retraining differs")
        _verify(base, revised)
        _verify_change(run, revised, key)
        _choices(revised["events"], "a")
        try:
            guard11e.restore(base, run["origin"], 24, revised["events"], *run["proof"])
        except ValueError:
            pass
        else:
            raise ValueError("stale authorization survived withdrawal")
        corrected[kind] = key[0], revised

    result = {"train": None, "probe": None}
    reference = grade(run["heads"])
    for kind, (n, revised) in corrected.items():
        scores = grade(revised["heads"])
        require(all(len(s[o]) == 512 for s in (reference, scores) for o in ("a", "b"))
                and reference["b"] == scores["b"], "inconsistent withdrawal exam")
        later = list(zip(run["events"][n:], revised["events"][n:], strict=True))
        result[kind] = dict(
            round=n,
            switches=sum(x["a"]["source"] != y["a"]["source"] for x, y in later),
            questions=sum(x["a"]["points"] != y["a"]["points"] for x, y in later),
            changed=sum(x != y for x, y in zip(reference["a"], scores["a"], strict=True)),
            exact=True)
    require(_record(run) == clean and digest(base) == stamp, "modified original lesson or core")
    return result
