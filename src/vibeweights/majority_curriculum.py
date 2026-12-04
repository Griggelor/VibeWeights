"""dev161: fresh, degree-matched majority curriculum protocol.

Fixed allocation before evaluation. Both curricula share 16 base labels;
each receives 32 additional labels. No held graph is training material.
Only fixture construction and evaluator use symbolic graph algorithms.
"""
from collections import Counter, defaultdict
import random

from .abi import ContractError
from .qwen3_fragments import _hash
from .reachability_protocol import (decode, encode, bfs_distances, closure_oracle,
    bfs_oracle, cyclic, structural_signature)
from .reachability_counterfactual import _draw, degrees, edge_swap

SEED = 161101
PLAN = (
    ("shared", 8, 8),
    ("narrow", 8, 4), ("narrow", 9, 12),
    ("diverse", 10, 8), ("diverse", 11, 8),
    ("holdout", 8, 8), ("holdout", 10, 8), ("holdout", 11, 8),
    ("size_ood", 9, 12), ("size_ood", 12, 12),
    ("structure_ood", 8, 12), ("structure_ood", 9, 12),
)
HELD = ("holdout", "size_ood", "structure_ood")


def require(ok, why):
    if not ok:
        raise ContractError(why)


def label(payload):
    n, e, s, _ = decode(payload)
    k = len(bfs_distances(n, e, s))
    alt = 1 + sum(closure_oracle(encode(n, e, s, i)) for i in range(n) if i != s)
    require(k == alt, "curriculum independent majority oracles")
    return int(2*k > n), k


def draw_rows(excluded, plan=PLAN, *, seed=SEED, max_payload=None):
    require(max_payload is None or type(max_payload) is int and 4<=max_payload<=128,"curriculum transport cap")
    require(type(seed) is int and 0<=seed<2**63,"curriculum fixture seed")
    seen = set(excluded)
    rows = []
    for split, size, goal in plan:
        rng = random.Random(int(_hash([seed, split, size])[:16], 16))
        family = "structure_ood" if split == "structure_ood" else "length_ood" if size >= 10 else "holdout"
        made = 0
        for _ in range(60000):
            if made == goal:
                break
            pair = _draw(rng, family)
            if pair is None or pair[0][0][0] != size or (max_payload is not None and any(len(p)>max_payload for p,_ in pair)):
                continue
            counts = [len(bfs_distances(*decode(p)[:3])) for p, _ in pair]
            if set(counts) != {size//2, size//2+1}:
                continue
            sigs = [structural_signature(*decode(p)[:2]) for p, _ in pair]
            if len(set(sigs)) != 2 or set(sigs) & seen:
                continue
            pair_id = _hash(sorted(_hash(p) for p, _ in pair))
            for (p, reach), sig in zip(pair, sigs):
                expected, count = label(p)
                rows.append({"split": split, "size": size, "structure": sig, "pair_id": pair_id,
                    "payload": list(p), "expected": expected, "reachability": reach, "reachable_count": count})
            seen.update(sigs)
            made += 1
        require(made == goal, f"curriculum fixture exhaustion {split}/{size}")
    audit_rows(rows, excluded, plan)
    return rows


def audit_rows(rows, excluded, plan=PLAN):
    seen = set(excluded)
    groups = defaultdict(list)
    counts = Counter()
    for row in rows:
        require(set(row) == {"split", "size", "structure", "pair_id", "payload", "expected",
            "reachability", "reachable_count"}, "curriculum row schema")
        n, e, s, t = decode(row["payload"])
        sig = structural_signature(n, e)
        expected, count = label(row["payload"])
        require(row["size"] == n and row["structure"] == sig and sig not in seen,
            "curriculum structure exclusion")
        require(row["expected"] == expected and row["reachable_count"] == count and
            row["reachability"] == bfs_oracle(row["payload"]) == closure_oracle(row["payload"]),
            "curriculum independent labels")
        require(cyclic(n,e) == (row["split"] == "structure_ood"), "curriculum structural split")
        require((s,t) not in e, "curriculum direct-edge shortcut")
        seen.add(sig)
        counts[(row["split"], n, expected)] += 1
        groups[row["pair_id"]].append(row)
    for pair_id, pair in groups.items():
        require(len(pair) == 2, "curriculum pair cardinality")
        a,b = pair
        na,ea,sa,ta = decode(a["payload"])
        nb,eb,sb,tb = decode(b["payload"])
        require((na,sa,ta) == (nb,sb,tb) and a["split"] == b["split"] and
            {a["expected"],b["expected"]} == {0,1} and {a["reachability"],b["reachability"]} == {0,1} and
            {a["reachable_count"],b["reachable_count"]} == {na//2,na//2+1} and
            degrees(na,ea) == degrees(nb,eb) and edge_swap(ea,eb) and
            pair_id == _hash(sorted(_hash(r["payload"]) for r in pair)), "curriculum matched pair")
    wanted = Counter({(split, n, y): goal for split,n,goal in plan for y in (0,1)})
    require(counts == wanted, "curriculum exact size/label allocation")


def split_rows(rows):
    arms = {name:[r for r in rows if r["split"] in ("shared",name)] for name in ("narrow","diverse")}
    held = [r for r in rows if r["split"] in HELD]
    require(all(len(a)==48 and sum(r["expected"] for r in a)==24 for a in arms.values()) and len(held)==144,
        "curriculum equal teacher budget")
    a,b = ({r["structure"] for r in arms[k]} for k in ("narrow","diverse"))
    require(len(a & b)==16 and (a | b).isdisjoint(r["structure"] for r in held), "curriculum isolation")
    return arms,held


def breakdown(rows, pred, rel):
    require(len(rows)==len(pred)==len(rel), "curriculum prediction cardinality")
    result = {}
    for key in ("split","size"):
        by = {}
        for row,p,q in zip(rows,pred,rel):
            value = str(row[key] if key=="split" else row["payload"][0])
            m = by.setdefault(value,{"cases":0,"correct":0,"relabel_correct":0,"false_positive":0,"false_negative":0})
            y=row["expected"]
            m["cases"]+=1
            m["correct"]+=p==y
            m["relabel_correct"]+=q==y
            m["false_positive"]+=p==1 and y==0
            m["false_negative"]+=p==0 and y==1
        result[key]=by
    return result
