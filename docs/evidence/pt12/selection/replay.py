"""PT12M2 exploratory replay. Run at repository root with PYTHONPATH=src."""
import sys
from functools import lru_cache
from hashlib import sha256
from itertools import product
from pathlib import Path
from random import Random
import json
import numpy as np
from vibeweights import discover12 as d
from vibeweights import induce12
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"reason"))
from lessons import lessons
from exams import cases

root = Path("docs/evidence/pt12/reason")
hashes = json.loads((root / "captures.json").read_bytes())
pool = [tuple(k.split("/")[1:]) for op,k,_ in lessons()
        if op == "A" and k.startswith("whole/")]
assert len(set(pool)) == len(pool) == 96
programs = list(product(*d._DOMAINS))
table = np.array([[int(d._run(p, d._columns(*q))) for p in programs]
                  for q in pool], dtype=np.int32)
budgets = (8,12,16,24,96)

def choose(scores, available):
    # Largest disagreement between the leading alternatives.
    lead = np.flatnonzero(scores == scores.max())
    if len(lead) == 1:
        lead = np.flatnonzero(scores >= np.partition(scores,-2)[-2])
    def collisions(i):
        counts = np.bincount(table[i,lead])
        return int(counts @ counts)
    return min(available,key=collisions),len(lead)*len(available)

def static_design():
    # Separate as many still indistinguishable pairs of programs as possible.
    signatures = np.zeros(len(programs),dtype=np.int64)
    assert np.max(table)<10000
    rest = list(range(len(pool)))
    order = []
    for _ in range(24):
        def collision(i):
            _,n = np.unique(signatures*10000+table[i],return_counts=True)
            return int(n@n)
        j = min(rest,key=collision)
        _,signatures = np.unique(signatures*10000+table[j],return_inverse=True)
        order.append(j)
        rest.remove(j)
    return order+rest

def play(order, active, ask):
    scores = np.zeros(len(programs),dtype=int)
    rest = list(order)
    trace, cost, states = [], 0, {}
    while rest:
        if active and len(trace)<24:
            i,n = choose(scores,rest)
            cost += n
        else:
            i = rest[0]
        rest.remove(i)
        value = ask(i)
        trace.append((*pool[i], value))
        scores += table[i] == int(value)
        n = len(trace)
        if n in budgets:
            best,second = sorted(map(int,np.partition(scores,-2)[-2:]),reverse=True)
            selected = list(programs[int(scores.argmax())]) if d._supported(n,best,second) else None
            if n==12:
                assert d.learn(trace)["program"] == selected
            states[n] = (selected,cost)
    return states,trace


@lru_cache(None)
def evaluate(op,program):
    if program is None:
        return None
    exam = [(a,b,y) for _,label,a,b,y in cases() if label==op]
    assert len(exam)==648 and set(pool).isdisjoint((a,b) for a,b,y in exam)
    return sum(d._run(program,d._columns(a,b))==y for a,b,y in exam)

def direct(rows,op):
    coeff = induce12.fit([(int(a),int(b),0) for a,b,y in rows],[int(y) for a,b,y in rows])
    return sum(str(induce12.predict(coeff,(int(a),int(b),0)))==y
               for _,label,a,b,y in cases() if label==op)

design = static_design()
def collision_audit(indices):
    buckets = {}
    witness = None
    for j,key in enumerate(table[indices].T):
        k = key.tobytes()
        if k not in buckets:
            buckets[k] = j
        elif witness is None:
            a = programs[buckets[k]]
            b = programs[j]
            for _,label,x,y,_ in cases():
                if label!="A":
                    continue
                cols = d._columns(x,y)
                if d._run(a,cols)!=d._run(b,cols):
                    witness = (a,b,x,y,d._run(a,cols),d._run(b,cols))
                    break
    print("fingerprints",len(indices),len(buckets),witness)
for n in (2,4,8,12,24,96):
    collision_audit(design[:n])

for host in ("base","instruct","large"):
    path = root / (host+".json")
    assert sha256(path.read_bytes()).hexdigest()==hashes[path.name]
    data = json.loads(path.read_bytes())["rows"]
    for op in "AB":
        items = [r for r in data if r["domain"]==op and r["subject"].startswith("whole/")]
        assert [tuple(r["subject"].split("/")[1:]) for r in items]==pool
        def ask(i):
            y = items[i]["answer"]
            assert d._canonical(y)
            return y
        for arm in ("fixed","active","static"):
            results = []
            for s in range(1 if arm=="static" else 10):
                order = design if arm=="static" else Random(12030+s).sample(range(96),96)
                states,trace = play(order,arm=="active",ask)
                assert len(set((a,b) for a,b,y in trace))==96
                counts = [evaluate(op,tuple(p) if p else None) for p,cost in states.values()]
                results.append(dict(hits=counts,work=states[12][1],direct=direct(trace[:12],op),
                                    asked=[pool.index((a,b)) for a,b,y in trace[:12]]))
            print(host,op,arm,len(results),
                  [sum(r["hits"][k]==648 for r in results) for k in range(len(budgets))],
                  sum(r["hits"][1] is None for r in results),
                  sum(r["direct"]==648 for r in results),
                  len(set(tuple(r["asked"]) for r in results)),
                  sum(r["work"] for r in results)//len(results))

