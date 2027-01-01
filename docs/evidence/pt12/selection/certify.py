"""Certify a sufficient equivalence relation for PT12I cells, independently of training."""
from itertools import product
from pathlib import Path
import sys
import numpy as np
from vibeweights import discover12 as d

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"reason"))
from lessons import lessons
from exams import cases


def certificate(p):
    # All states are nonnegative and <= 54 by induction on the digit stream.
    step,l,r,gain,scale = p
    pending = {0}
    seen = {}
    while pending:
        state = pending.pop()
        assert 0<=state<=54
        row = bytearray()
        for a,b in product(range(10),repeat=2):
            z = l*a+r*b+gain*state
            nxt = z//scale
            row.extend((z%10,nxt))
            if nxt!=state and nxt not in seen:
                pending.add(nxt)
        seen[state] = bytes(row)
    # If the only reachable state is zero, reversing read AND write cancels.
    return step if len(seen)>1 else 0,tuple(sorted(seen.items()))


def outputs(p,inputs):
    return tuple(d._run(p,cols) for cols in inputs)


def main():
    programs = list(product(*d._DOMAINS))
    base = [d._columns(*k.split("/")[1:]) for op,k,_ in lessons()
            if op=="A" and k.startswith("whole/")]
    assert len(base)==96
    groups = {}
    representatives = {}
    for p in programs:
        key = certificate(p)
        original = representatives.setdefault(key,p)
        sig = outputs(p,base)
        assert sig==outputs(original,base)
        groups.setdefault(sig,set()).add(original)
    print("programs / observations / certificates",len(programs),len(groups),len(representatives))
    print("mixed groups",sum(len(g)>1 for g in groups.values()))
    # Synthesize additional contrast probes without seeing any held-out example.
    candidates = [d._columns(str(x),str(y)) for x in range(100,1000,11)
                  for y in (0,1,7,9,10,19,51,90,100,111,888,999)]
    # Include the swapped contrasts too, otherwise one operand is poorly covered.
    candidates = list(dict.fromkeys(candidates + [tuple((b,a) for a,b in q) for q in candidates]))
    assert set(base).isdisjoint(candidates)
    print("available probes",len(candidates))
    edges = [(p,q) for g in groups.values() for i,p in enumerate(sorted(g)) for q in sorted(g)[:i]]
    print("uncertified pairs",len(edges))
    predictions = {p:np.array(outputs(p,candidates),dtype=int) for edge in edges for p in edge}
    left = np.array([predictions[p]!=predictions[q] for p,q in edges],dtype=bool)
    ids = np.arange(len(edges))
    while len(left) and left.any():
        j = int(left.sum(axis=0).argmax())
        ids = ids[~left[:,j]]
        left = left[~left[:,j]]
        digits = candidates[j]
        print("probe",*(int("".join(map(str,col))) for col in zip(*digits)), "unresolved",len(left))
    for i in ids:
        print("unresolved pair",edges[i])
    assert not len(ids)
    # Design a short separating panel de novo. Disallow use of the 96 original inputs.
    reps = list(representatives.values())
    step,l,r,gain,scale = np.array(reps,dtype=np.int64).T
    def predict(cols):
        state = number = 0
        for i in range(3):
            a,b = (np.where(step<0,y,x) for x,y in zip(cols[i],cols[-1-i]))
            z = l*a+r*b+gain*state
            number += (z%10)*np.where(step<0,10**i,10**(2-i))
            state = z//scale
        return state*1000+number
    table = np.stack([predict(x) for x in candidates])
    sig = np.zeros(len(reps),dtype=np.int64)
    chosen = []
    rest = list(range(len(candidates)))
    assert table.max()<100000
    while len(np.unique(sig))<len(reps):
        ambiguous = np.flatnonzero(np.bincount(sig)[sig]>1)
        def work(j):
            _,n = np.unique(sig[ambiguous]*100000+table[j,ambiguous],return_counts=True)
            return int(n@n)
        j = min(rest,key=work)
        assert work(j) < int(np.sum(np.bincount(sig[ambiguous])**2)), "pool exhausted"
        chosen.append(j)
        rest.remove(j)
        _,sig = np.unique(sig*100000+table[j],return_inverse=True)
        print("panel",*(int("".join(map(str,col))) for col in zip(*candidates[j])),
              "separate",len(np.unique(sig)))
    from random import Random
    random = Random(12032)
    baseline = [len(np.unique(table[random.sample(range(len(candidates)),len(chosen))].T,axis=0))
                for _ in range(100)]
    print("random min/median/max",min(baseline),np.median(baseline),max(baseline))
    # Verify original scalar execution and reconstruct the grouping independently.
    all_keys = {}
    for p in programs:
        key = tuple(int(d._run(p,candidates[i])) for i in chosen)
        assert all_keys.setdefault(key,certificate(p))==certificate(p)
    assert len(all_keys)==len(reps)
    for i in chosen:
        assert table[i].tolist()==[int(d._run(p,candidates[i])) for p in reps]
    counts = [len(np.unique(np.delete(table[chosen],i,axis=0).T,axis=0))
              for i in range(len(chosen))]
    print("after one missing probe",counts)
    # Given an exact answer, ask only about the remaining alternatives.
    # Restrict follow-ups to the precomputed panel. Compare to stopping
    # at the first singleton in the same fixed panel order.
    def traverse(group, depth, adaptive):
        if len(group)==1:
            return [depth]
        def score(j):
            n = np.unique(table[j,group],return_counts=True)[1]
            return int(n@n)
        j = min(chosen,key=score) if adaptive and depth else chosen[depth]
        subgroups = {}
        for i in group:
            y = int(d._run(reps[i],candidates[j]))
            assert table[j,i]==y
            subgroups.setdefault(y,[]).append(i)
        assert not adaptive or len(subgroups)>1
        return [v for part in subgroups.values() for v in traverse(part,depth+1,adaptive)]

    for adaptive in (False,True):
        depths = traverse(list(range(len(reps))),0,adaptive)
        assert len(depths)==len(reps)
        print("adaptive",adaptive,"depth counts from zero",np.bincount(depths).tolist(),
              "mean",round(float(np.mean(depths)),5))
    # Inject exactly one error in the first answer. A singleton can
    # force an immediate false identification even before probe two.
    first = table[chosen[0]]
    freq = np.bincount(first,minlength=int(first.max())+2)
    false = int((freq[first+1]==1).sum())
    assert false==sum(np.count_nonzero(first==v+1)==1 for v in first)
    print("first answer +1, immediate false singleton",false)
    # Negative control outside the library. A three-digit input register
    # that truncates its operands is indistinguishable from addition here.
    def truncated(cols):
        return sum(int("".join(map(str,col))) % 1000 for col in zip(*cols))
    add = (-1,1,1,1,10)
    assert all(truncated(q)==int(d._run(add,q)) for q in candidates)
    witness = d._columns("1000","1")
    assert truncated(witness)!=int(d._run(add,witness))
    print("truncated vs full addition",len(candidates),"equal, 1000 1",
          truncated(witness),d._run(add,witness))
    # Verification only after the contrast design is sealed.
    trial = [d._columns(a,b) for _,op,a,b,_ in cases() if op=="A"]
    assert len(trial)==648 and set(trial).isdisjoint(candidates)
    verified = 0
    for p in programs:
        q = representatives[certificate(p)]
        if p!=q:
            assert outputs(p,trial)==outputs(q,trial)
            verified += 1
    print("checked reductions",verified,"cases",verified*len(trial))


if __name__=="__main__":
    main()
