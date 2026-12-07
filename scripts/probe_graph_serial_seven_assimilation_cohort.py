"""Preregister independent seven-owner assimilation practice and held.

No model calls, social learning, population admission or candidate selection.
Reuse the independent random-graph generator, not previous test structures.
"""
import argparse,json,random,zipfile
from collections import Counter
from pathlib import Path
from vibeweights.factory import digest
from vibeweights.qwen3_fragments import _hash,_write
from vibeweights.social_serial import require
from vibeweights.reachability_protocol import encode,decode,bfs_distances,structural_signature
from vibeweights.serial_shortest_skill import teacher,checker,independent_distance
from probe_graph_serial_independent_topology import draw,cyclic,audit as audit_prior

SOURCE="140c060006efc7d9b988e87e47c15312a2efbb10857aed0a15d88d9d267af032"
ROWS="8ef85b1827b4a7436f6623f1a003ff33d4cfce55a51cc145a41e97780632a68f"
EXCLUDED="1d0062d86effbe4e941e095326765960faab84cc13123e357365555b859c4940"
CONTRACT="dev233-seven-assimilation-cohort-v1"
PHASES=("practice","held")
PAIRS=((1,2),(3,4),(5,6),(7,8),(9,10),(10,11))
OPAQUE=(77,77,98,98,98,99,99,99)

def exclusions(source):
    require(digest(source)==SOURCE,"assimilation exact dev230 archive")
    with zipfile.ZipFile(source) as z:
        old=json.loads(z.read("cohort/excluded.json"));rows=json.loads(z.read("cohort/held.json"))
    require(_hash(old)==EXCLUDED and _hash(rows)==ROWS,"assimilation exact prior cohort pins")
    audit_prior(rows,old);seen=set(old)|{r["structure"] for r in rows}
    require(len(seen)==9149,"assimilation complete structural exclusion")
    return sorted(seen)

def expected(p):
    tag=p[0]
    if tag in OPAQUE:
        require(len(p)==2,"assimilation opaque input")
        return None
    n,e,s,t=decode(p[1:]);reachable={s}
    for _ in range(n):reachable|={v for u,v in e if u in reachable}
    k=len(bfs_distances(n,e,s))
    require(k==len(reachable),"assimilation independent closure")
    if tag==26:
        y=teacher(p);require(checker(p,y) and not checker(p,1-y),"assimilation independent shortest label")
    else:
        require(tag in (21,22,23,24),"assimilation exact known symbol")
        y={21:k%2,22:(n-k)%2,23:int(2*k>n),24:int(k%2==0)}[tag]
    return float(2*y-1)

def row(n,e,s,t,tag,family,pair=None):
    p=[tag,*encode(n,e,s,t)]
    require(len(p)<=128,"assimilation tagged transport bound")
    return {"payload":p,"expected":expected(p),"family":str(tag),"topology":family,
            "structure":structural_signature(n,e),"pair_id":pair,
            "distance":independent_distance(p) if tag==26 else None}

def sample(rng,seen,tag,family,want=None,pair=None,unreachable=False):
    for _ in range(500000):
        n,e=draw(rng,family)
        if len(e)>61 or cyclic(n,e)!=(family=="cyclic"):continue
        sources=list(range(n));rng.shuffle(sources)
        for s in sources:
            d=bfs_distances(n,e,s);by={}
            for t,k in d.items():
                if t!=s:by.setdefault(k,[]).append(t)
            if pair is not None:
                if not all(k in by for k in pair):continue
                targets=[rng.choice(by[k]) for k in pair]
            elif unreachable:
                absent=[t for t in range(n) if t not in d]
                if not absent:continue
                targets=[rng.choice(absent)]
            else:
                k=len(d);y={21:k%2,22:(n-k)%2,23:int(2*k>n),24:int(k%2==0)}[tag]
                if float(2*y-1)!=want:continue
                targets=[rng.choice([t for t in range(n) if t!=s])]
            sig=structural_signature(n,e)
            if sig in seen:break
            ps=[[tag,*encode(n,e,s,t)] for t in targets]
            pid=_hash(sorted(_hash(p) for p in ps)) if pair is not None else None
            result=[row(n,e,s,t,tag,family,pid) for t in targets]
            if pair is not None:
                require(tuple(sorted(r["distance"] for r in result))==pair and {r["expected"] for r in result}=={-1.,1.},
                        "assimilation exact opposite pair")
            seen.add(sig);return result
    raise RuntimeError("assimilation fresh quota exhausted")

def audit(data,excluded):
    require(set(data)==set(PHASES) and len(excluded)==len(set(excluded))==9149,"assimilation exact partitions")
    seen=set(excluded);payloads=set()
    for phase in PHASES:
        groups={};counts=Counter();dist=Counter()
        require(len(data[phase])==128,"assimilation bounded phase")
        for r in data[phase]:
            p=r["payload"];tag=p[0];sig=r["structure"]
            require(_hash(p) not in payloads and len(p)<=128 and r["expected"]==expected(p),
                    "assimilation exact labels and distinct inputs")
            payloads.add(_hash(p))
            if tag in OPAQUE:
                require(r["family"]=="opaque" and sig is None and r["pair_id"] is None
                        and r["distance"] is None and r["topology"] is None,"assimilation opaque schema")
                counts["opaque",tag]+=1;continue
            n,e,s,t=decode(p[1:])
            require(r["family"]==str(tag) and sig==structural_signature(n,e) and sig not in seen
                    and r["topology"] in ("dag","cyclic") and cyclic(n,e)==(r["topology"]=="cyclic"),
                    "assimilation fresh topology")
            require(r["distance"]==(independent_distance(p) if tag==26 else None),"assimilation exact distance")
            groups.setdefault(sig,[]).append(r);counts[str(tag),r["expected"]]+=1
        require(counts==Counter({(str(t),y):8 for t in (21,22,23,24) for y in (-1.,1.)})
                +Counter({("26",1.):24,("26",-1.):32})+Counter(("opaque",t) for t in OPAQUE),
                "assimilation exact balanced labels")
        for sig,g in groups.items():
            a=g[0]
            if len(g)==2:
                b=g[1];p,q=[decode(r["payload"][1:]) for r in g]
                require(all(r["family"]=="26" for r in g) and p[:3]==q[:3] and p[3]!=q[3]
                        and a["pair_id"]==b["pair_id"]==_hash(sorted(_hash(r["payload"]) for r in g))
                        and {r["expected"] for r in g}=={-1.,1.},"assimilation matched pair identity")
                dist[tuple(sorted(r["distance"] for r in g))]+=1
            else:
                require(len(g)==1 and a["pair_id"] is None and a["distance"] is None,"assimilation single control")
                if a["family"]=="26":dist[None]+=1
            seen.add(sig)
        require(len(groups)==96 and dist==Counter({p:4 for p in PAIRS})+Counter({None:8}),
                "assimilation exact structural and horizon quotas")
    require(len(seen)==9341 and len(payloads)==256,"assimilation complete disjoint cohort")

def prepare(source):
    excluded=exclusions(source);seen=set(excluded);data={}
    for i,phase in enumerate(PHASES):
        rng=random.Random(233101+i);rows=[]
        for tag in (21,22,23,24):
            for y in (-1.,1.):
                for j in range(8):rows+=sample(rng,seen,tag,"dag" if j%2==0 else "cyclic",want=y)
        for pair in PAIRS:
            for j in range(4):
                family="cyclic" if pair==(10,11) or j%2 else "dag"
                rows+=sample(rng,seen,26,family,pair=pair)
        for j in range(8):rows+=sample(rng,seen,26,"dag" if j%2==0 else "cyclic",unreachable=True)
        for j,tag in enumerate(OPAQUE):
            rows.append({"payload":[tag,233000+i*100+j],"expected":None,"family":"opaque","topology":None,
                         "structure":None,"pair_id":None,"distance":None})
        rng.shuffle(rows);data[phase]=rows
    audit(data,excluded)
    pins={"contract":CONTRACT,"status":"PREPARED","source_rows_sha256":ROWS,"excluded_count":9149,
          "excluded_sha256":_hash(excluded),"new_structures":192,"practice_cases":128,"held_cases":128,
          "practice_sha256":_hash(data["practice"]),"held_sha256":_hash(data["held"]),"data_sha256":_hash(data),
          "native_episodes":0,"learning_authorized":False,"admission_authorized":False}
    return excluded,data,pins

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--source",type=Path,required=True);p.add_argument("--output",type=Path,required=True)
    a=p.parse_args();excluded,data,pins=prepare(a.source);a.output.mkdir(parents=True,exist_ok=False)
    for k,v in (("excluded",excluded),("practice",data["practice"]),("held",data["held"]),("pins",pins)):_write(a.output/(k+".json"),v)
    print(json.dumps(pins,indent=2))
