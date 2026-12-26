"""Paired BO screening with recipient-only memory selection."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path

import numpy as np

from siblings11bo import bn, measure, samples, train_line
from vibeweights.capsule11bo import export_head
from vibeweights.population11bn import Population
from vibeweights.protect11bo import protect
from vibeweights.reserve11bp import pack_reserve, select_reserve, unpack_reserve, winning_gate

RANDOM = tuple(f"random_{i}" for i in range(5))
ARMS = ("receiver", "direct", "full", "targeted", *RANDOM)


def variants(parent, direct, key, reserve, seed, arms):
    original = parent.encode()
    result = {"receiver": (parent, None, 0, 0.), "direct": (direct, key, 0, 0.)}
    for arm in arms[2:]:
        if arm == "int8":
            encoded = pack_reserve(reserve)
            if len(encoded) != 217800:
                raise AssertionError("compressed budget")
            selected = unpack_reserve(encoded)
        else:
            random = arm in RANDOM
            selected = select_reserve(parent, reserve, mode="random" if random else arm,
                                      seed=seed + (1000 * RANDOM.index(arm) if random else 0))
            if selected.nbytes != (1728000 if arm == "full" else 345600):
                raise AssertionError("reserve budget")
        item = result["receiver"]
        if key is not None:
            item = protect(parent, export_head(direct, key), selected)
            guarded, added, _, _ = item
            copy = Population.decode(guarded.encode())
            copy.forget(added)
            if copy.encode() != original:
                raise AssertionError("withdrawal")
        result[arm] = item
    if parent.encode() != original:
        raise AssertionError("parent drift")
    return result


def breakdown(before, after, order, admitted, was_base):
    prior = (order >= 300) & (order < 700)
    has_head = prior & np.where(order < 500, admitted[0], admitted[1])
    counts = measure(before, after, order)
    for name, mask in (("with_head", has_head), ("without_head", prior & ~has_head)):
        counts[name] = dict(n=int(mask.sum()), correct=int((mask & after).sum()),
                            gained=int((mask & ~before & after).sum()),
                            lost=int((mask & before & ~after).sum()),
                            lost_from_base=int((mask & before & ~after & was_base).sum()))
    return counts


def trial(x, bank, eyes, old, seed, arms):
    row, parent, direct, _, key, rng, reserve = train_line(
        x, bank, eyes, old, seed, with_reserve=True)
    models = variants(parent, direct, key, reserve, seed, arms)
    a, b = samples(x, old, 40, 50), samples(x, row["voices"], 30, 50)
    order = rng.permutation(900)
    test = np.vstack((a[0], b[0]))[order]
    gold = np.r_[a[1], b[1]][order]
    scores, owners = parent.predict(test)
    before = scores.argmax(1) == gold
    was_base = np.array([owner is None for owner in owners])
    checked = set()
    for arm, (model, added, changes, shift) in models.items():
        scores, owners = model.predict(test)
        blob = model.encode()
        if blob not in checked:
            if not np.array_equal(bn.restart(blob, test), scores):
                raise AssertionError("restart drift")
            checked.add(blob)
        after = scores.argmax(1) == gold
        counts = breakdown(before, after, order, row["admitted"], was_base)
        row[arm] = dict(counts=counts, shift=shift, changes=changes,
                        model_sha256=sha256(blob).hexdigest())
        lost = before & ~after
        if any(added is None or owners[i] != added for i in np.flatnonzero(lost)):
            raise AssertionError("unexpected loss owner")
        if arm == "int8":
            row[arm]["original_drift"] = int(np.count_nonzero(
                model.predict(reserve)[0].argmax(1) != parent.predict(reserve)[0].argmax(1)))
        if arm == "full":
            prior_loss = lost & (order >= 300) & (order < 700)
            z = test[prior_loss]
            if len(z):
                g = model._heads[added].gate
                margins = np.einsum("ij,j->i", z, g[:-1]) + g[-1] - winning_gate(parent, z)
                if (margins < 0).any():
                    raise AssertionError("gate mismatch")
                row["full"]["remaining_leads"] = sorted(margins.tolist())
    row["unique_restarts"] = len(checked)
    return row


def summarize(rows, arms):
    if len(rows) != 20 or {tuple(r["old"]) for r in rows} != set(combinations(range(6), 3)):
        raise ValueError("incomplete partitions")
    totals = {}
    for arm in arms:
        counts = [r[arm]["counts"] for r in rows]
        totals[arm] = {part: {field: sum(c[part][field] for c in counts)
                              for field in fields} for part, fields in counts[0].items()}
    d = totals["direct"]
    gain = d["third"]["gained"] - d["third"]["lost"]
    for arm, t in totals.items():
        t["net"] = t["third"]["gained"] - t["third"]["lost"]
        t["passed"] = (gain > 0 and 5*t["net"] >= 4*gain
                       and 4*t["prior"]["lost"] <= d["prior"]["lost"]
                       and t["old"]["lost"] <= d["old"]["lost"])
        t["strict"] = t["passed"] and not (t["old"]["lost"] or t["prior"]["lost"])
        t["shifted"] = sum(r[arm]["shift"] > 0 for r in rows)
    return dict(totals=totals, rows=rows)


def run(args):
    data, pocket, offset, arms = args
    x, bank = bn.material(data)
    eyes = bn.Pocket.load(pocket)._sensors["digits"]
    return summarize([trial(x, bank, eyes, old, 27180+offset+i, arms)
                      for i, old in enumerate(combinations(range(6), 3))], arms)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", type=Path, default=Path("data"))
    parser.add_argument("--model", type=Path, default=Path("tmp/bm/pocket/model.vwp"))
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--int8", action="store_true")
    args = parser.parse_args()
    arms = ("receiver", "direct", "full", "int8") if args.int8 else ARMS
    offsets = (600, 700)
    with ProcessPoolExecutor(max_workers=2) as pool:
        report = dict(zip(offsets, pool.map(run, [(args.data, args.model, n, arms) for n in offsets]),
                          strict=True))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("x") as out:
        json.dump(report, out, allow_nan=False, separators=(",", ":"))
        out.write("\n")
