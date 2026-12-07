"""Fresh topology qualification, independent of path-constrained dev228 generator.

Sample edges without knowing the queried distance. Choose external test
queries after generating a graph. No candidate outputs in cohort generation.
"""
import argparse,json,random,zipfile
from collections import Counter
from pathlib import Path
from vibeweights.factory import digest
from vibeweights.qwen3_fragments import _hash,_write
from vibeweights.social_serial import require
from vibeweights.reachability_protocol import encode,decode,bfs_distances,structural_signature
from vibeweights.serial_shortest_skill import teacher,checker,independent_distance

SOURCE="debbd5313bd903f496a1feecda971247a46440ba16aeeba18f8e0b7a626adfde"
DATA="0ebe7e6e8c37dd5006f170e7c9a9ebfc90e7e262ee069dfc53700c43f7ec62bb"
EXCLUDED="99bba69b5f757594d30078409c96132f07f0be32b810fef52990baa712e15c8f"
CONTRACT="dev230-independent-topology-cohort-v1"
SEED=230101
DISTANCES=((1,2),(3,4),(5,6),(7,8),(9,10),(10,11))
QUOTA=6

def quota(family,pair):
    # With n<=12, a DAG of diameter11 is uniquely the directed chain.
    return 1 if family=="dag" and pair==(10,11) else QUOTA

def exclusions(source):
    require(digest(source)==SOURCE,"dev230 exact dev228 archive")
    with zipfile.ZipFile(source) as z:
        old=json.loads(z.read("excluded.json"))
        data={k:json.loads(z.read(k+".json")) for k in ("teacher","held")}
    require(_hash(old)==EXCLUDED and len(old)==len(set(old))==9002 and _hash(data)==DATA,
            "dev230 exact previous cohorts")
    seen=set(old);extra=set()
    for rows in data.values():
        for r in rows:
            n,e,s,t=decode(r["payload"][1:]);sig=structural_signature(n,e)
            require(sig==r["structure"] and sig not in seen,"dev230 previous structure identity")
            extra.add(sig)
    require(len(extra)==56,"dev230 exact previously used structures")
    return sorted(seen|extra)

def cyclic(n,e):
    adj=[[] for _ in range(n)];indeg=[0]*n
    for u,v in e:adj[u].append(v);indeg[v]+=1
    ready=[i for i in range(n) if indeg[i]==0];count=0
    while ready:
        u=ready.pop();count+=1
        for v in adj[u]:
            indeg[v]-=1
            if indeg[v]==0:ready.append(v)
    return count!=n

def draw(rng,family):
    # Random recursive directed forest + random edges, without any distance
    # condition during construction. Long-distance graphs are rare; sample
    # tree branching probabilities broadly rather than plant a query path.
    n=rng.randrange(8,13);order=list(range(n));rng.shuffle(order)
    bias=rng.choice((0.,.5,.85,.98))
    e=set()
    for i in range(1,n):
        if rng.random()<.93:
            j=i-1 if rng.random()<bias else rng.randrange(i)
            e.add((order[j],order[i]))
    p=rng.choice((.005,.02,.08,.2))
    possible=[(order[i],order[j]) for i in range(n) for j in range(n) if i!=j and (family=="cyclic" or i<j)]
    for edge in possible:
        if rng.random()<p:e.add(edge)
    if family=="cyclic":
        # Independent cycle insertion, not selected using path labels.
        u,v=rng.sample(order,2);e.update(((u,v),(v,u)))
    return n,tuple(sorted(e))

def rows_for(n,e,s,targets,family):
    sig=structural_signature(n,e);ps=[[26,*encode(n,e,s,t)] for t in targets]
    pid=_hash(sorted(_hash(p) for p in ps)) if len(ps)==2 else None
    rows=[]
    for p in ps:
        d=independent_distance(p);y=teacher(p)
        require(checker(p,y) and not checker(p,1-y),"dev230 independent label")
        rows.append({"payload":p,"distance":d,"expected":y,"structure":sig,"pair_id":pid,"family":family})
    return rows

def prepare(source):
    excluded=exclusions(source);seen=set(excluded);rows=[]
    rng=random.Random(SEED)
    for family in ("dag","cyclic"):
        pending={p:quota(family,p) for p in DISTANCES};unreachable=12
        for _ in range(500000):
            if not any(pending.values()) and not unreachable:break
            n,e=draw(rng,family)
            if len(e)>62 or cyclic(n,e)!=(family=="cyclic"):continue
            sources=list(range(n));rng.shuffle(sources);choice=None
            for s in sources:
                d=bfs_distances(n,e,s);by={}
                for t,k in d.items():
                    if t!=s:by.setdefault(k,[]).append(t)
                options=[p for p,v in pending.items() if v and all(k in by for k in p)]
                if options:
                    p=max(options,key=lambda p:(max(p),p))
                    choice=(s,[rng.choice(by[k]) for k in p],p);break
                if unreachable and len(d)<n:
                    choice=(s,[rng.choice([t for t in range(n) if t not in d])],None)
            if choice is None:continue
            sig=structural_signature(n,e)
            if sig in seen:continue
            s,targets,p=choice;batch=rows_for(n,e,s,targets,family)
            if p is None:unreachable-=1
            else:
                require(tuple(sorted(r["distance"] for r in batch))==p and {r["expected"] for r in batch}=={0,1},
                        "dev230 opposite matched targets")
                pending[p]-=1
            seen.add(sig);rows.extend(batch)
        require(not any(pending.values()) and unreachable==0,"dev230 fresh family exhausted")
    rng.shuffle(rows);audit(rows,excluded)
    pins={"contract":CONTRACT,"status":"PREPARED","source_data_sha256":DATA,
          "excluded_count":9058,"excluded_sha256":_hash(excluded),"new_structures":91,
          "cases":158,"matched_pairs":67,"unreachable":24,"seed":SEED,
          "rows_sha256":_hash(rows),"learning_authorized":False,"admission_authorized":False}
    return excluded,rows,pins

def audit(rows,excluded):
    require(len(excluded)==len(set(excluded))==9058 and len(rows)==158,"dev230 bounds")
    groups={};payloads=set();counts=Counter()
    for r in rows:
        n,e,s,t=decode(r["payload"][1:]);sig=structural_signature(n,e)
        require(r["payload"][0]==26 and sig==r["structure"] and sig not in excluded
                and _hash(r["payload"]) not in payloads and r["family"] in ("dag","cyclic")
                and cyclic(n,e)==(r["family"]=="cyclic")
                and independent_distance(r["payload"])==r["distance"]
                and teacher(r["payload"])==r["expected"] and checker(r["payload"],r["expected"]),
                "dev230 independent row audit")
        payloads.add(_hash(r["payload"]));groups.setdefault(sig,[]).append(r)
    for group in groups.values():
        a=group[0];family=a["family"]
        if len(group)==1:
            require(a["pair_id"] is None and a["distance"] is None,"dev230 unreachable control")
            counts[family,None]+=1
        else:
            require(len(group)==2,"dev230 pair cardinality");b=group[1]
            x,y=[decode(r["payload"][1:]) for r in group]
            p=tuple(sorted(r["distance"] for r in group))
            require(x[:3]==y[:3] and x[3]!=y[3] and a["family"]==b["family"]
                    and {a["expected"],b["expected"]}=={0,1}
                    and a["pair_id"]==b["pair_id"]==_hash(sorted(_hash(r["payload"]) for r in group)),
                    "dev230 matched pair identity")
            counts[family,p]+=1
    require(len(groups)==91 and counts==Counter({(f,p):quota(f,p) for f in ("dag","cyclic") for p in DISTANCES})
            +Counter({(f,None):12 for f in ("dag","cyclic")}),"dev230 exact full horizon quotas")
    return True

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source",type=Path,required=True);p.add_argument("--output",type=Path,required=True)
    a=p.parse_args();excluded,rows,pins=prepare(a.source);a.output.mkdir(parents=True,exist_ok=False)
    for k,v in (("excluded",excluded),("held",rows),("pins",pins)):_write(a.output/(k+".json"),v)
    print(json.dumps(pins,indent=2))

if __name__=="__main__":main()
