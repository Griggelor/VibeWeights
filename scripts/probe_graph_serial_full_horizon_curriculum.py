"""Preregister independent full-horizon temporal curriculum after dev227.

Only external evaluator-side graph construction, labels, exclusions and
cohort sealing. No model outputs, inference, training or admission.
"""
import argparse,json,random,zipfile
from collections import Counter,defaultdict
from pathlib import Path
from vibeweights.factory import digest
from vibeweights.qwen3_fragments import _hash,_write
from vibeweights.social_serial import require
from vibeweights.reachability_protocol import encode,decode,bfs_distances,structural_signature
from vibeweights.serial_shortest_skill import teacher,checker,independent_distance

CONTRACT="serial-full-horizon-shortest-curriculum-v1"
PAIR_DISTANCES=((1,2),(3,4),(5,6),(7,8),(9,10),(11,10))
TEACHER_CONTROL=(1,3,5,7,9,9)
HELD_CONTROL=(1,3,5,7,9,1,3,5)
SOURCE_ZIP="05957704f2722390ff790642f35898b273e0cd211db5e080fcaae268b0b23b25"
EXCLUDED_PIN="357cf1f98955668a2b43ff4fddb2a504e008866cfbc3d2c79730a4c5aba8cd51"
DIAGNOSTIC_PIN="56111da94d0f613ac3ae5ba419ce9c97077ddb803129fb25e81eacb5bc5c53f5"

def exclusions(source):
    require(digest(source)==SOURCE_ZIP,"curriculum exact actual dev224 ZIP")
    with zipfile.ZipFile(source) as z:
        old=json.loads(z.read("excluded.json"))
        diagnostics=json.loads(z.read("diagnostics.json"))
        pins=json.loads(z.read("pins.json"))
    require(_hash(old)==EXCLUDED_PIN==pins["excluded_sha256"] and len(old)==len(set(old))==8946
            and _hash(diagnostics)==DIAGNOSTIC_PIN==pins["diagnostics_sha256"]
            and pins["status"]=="PREPARED" and len(diagnostics)==104,
            "curriculum actual dev224 exclusion evidence")
    extra=set()
    for r in diagnostics:
        n,e,s,t=decode(r["payload"][1:]);sig=structural_signature(n,e)
        require(sig==r["structure"] and sig not in old,"curriculum historical structure identity")
        extra.add(sig)
    require(len(extra)==56,"curriculum exact diagnostic structures")
    return sorted(set(old)|extra)

def old_vector(raw):
    n,e,s,t=decode(raw);d=bfs_distances(n,e,s)
    # Independent distances for every non-source vertex check count/closure.
    alt=1+sum(independent_distance([26,*encode(n,e,s,v)]) is not None for v in range(n) if v!=s)
    require(len(d)==alt,"curriculum independent old reachability count")
    return [2*(alt%2)-1,2*((n-alt)%2)-1,2*int(2*alt>n)-1,2*int(alt%2==0)-1,int(t in d)]

def graph_for(rng,distances,unreachable,phase):
    m=max(distances)
    minimum=max(8,m+1+int(unreachable))
    n=12 if phase=="held" else rng.randrange(minimum,13)
    order=list(range(n));rng.shuffle(order);s=order[0]
    targets={d:order[d] for d in distances}
    absent=order[m+1] if unreachable else None
    e={(order[i],order[i+1]) for i in range(m)}
    # Vary topology while preserving prescribed target distances. This is
    # evaluator-side construction only, never a native feature or routing rule.
    possible=[(u,v) for u in range(n) for v in range(n) if u!=v and (u,v) not in e]
    rng.shuffle(possible);quota=rng.randrange(5,24)
    added=0
    for edge in possible:
        trial=e|{edge};d=bfs_distances(n,trial,s)
        if all(d.get(t)==k for k,t in targets.items()) and (absent is None or absent not in d):
            e=trial;added+=1
            if added==quota:break
    return n,tuple(sorted(e)),s,targets,absent

def make_rows(rng,seen,phase,distances,unreachable,kind):
    for _ in range(5000):
        n,e,s,targets,absent=graph_for(rng,distances,unreachable,phase)
        sig=structural_signature(n,e)
        if sig in seen:continue
        targets=[(d,targets[d]) for d in distances]+([(None,absent)] if unreachable else [])
        if kind=="unreachable":targets=[(None,absent)]
        payloads=[[26,*encode(n,e,s,t)] for _,t in targets]
        pid=_hash(sorted(_hash(p) for p in payloads)) if len(payloads)==2 else None
        rows=[]
        for (d,t),p in zip(targets,payloads):
            y=teacher(p)
            require(independent_distance(p)==d and checker(p,y) and not checker(p,1-y),
                    "curriculum independent label and distance")
            rows.append({"payload":p,"expected":y,"distance":d,"structure":sig,
                         "pair_id":pid,"kind":kind,"old_vector":old_vector(p[1:])})
        if kind=="reachable-pair":
            require(len(rows)==2 and {r["expected"] for r in rows}=={0,1}
                    and rows[0]["old_vector"]==rows[1]["old_vector"],"curriculum semantic match")
        elif kind=="mixed-control":
            require(len(rows)==2 and {r["expected"] for r in rows}=={0,1}
                    and rows[0]["old_vector"][:4]==rows[1]["old_vector"][:4],"curriculum mixed control")
        seen.add(sig);return rows
    raise RuntimeError("curriculum fresh structure exhausted")

def audit(data,excluded):
    require(len(excluded)==len(set(excluded))==9002,"curriculum exact prior exclusion")
    seen=set(excluded);all_payloads=set();hist={}
    for phase in ("teacher","held"):
        rows=data[phase];groups=defaultdict(list);counts=Counter()
        require(len(rows)==(48 if phase=="teacher" else 56),"curriculum exact partition size")
        for r in rows:
            p=r["payload"];n,e,s,t=decode(p[1:]);sig=structural_signature(n,e)
            require(p[0]==26 and _hash(p) not in all_payloads and sig not in seen and sig==r["structure"]
                    and independent_distance(p)==r["distance"] and teacher(p)==r["expected"]
                    and checker(p,r["expected"]) and old_vector(p[1:])==r["old_vector"],
                    "curriculum independent complete audit")
            all_payloads.add(_hash(p));groups[sig].append(r);counts[str(r["distance"])]+=1
        require(set(counts)=={str(i) for i in range(1,12)}|{"None"},"curriculum full supported horizon coverage")
        require(len(groups)==(24 if phase=="teacher" else 32),"curriculum exact structure partition")
        kinds=Counter();pair_distances=Counter()
        for sig,group in groups.items():
            first=group[0];kind=first["kind"];kinds[kind]+=1
            require(all(r["kind"]==kind for r in group),"curriculum structure role")
            if kind=="unreachable":
                require(phase=="held" and len(group)==1 and first["distance"] is None and first["pair_id"] is None,
                        "curriculum held unreachable control")
            else:
                require(len(group)==2 and first["pair_id"]==group[1]["pair_id"]
                        ==_hash(sorted(_hash(r["payload"]) for r in group))
                        and {r["expected"] for r in group}=={0,1},
                        "curriculum exact pair identity")
                a,b=[decode(r["payload"][1:]) for r in group]
                require(a[:3]==b[:3] and a[3]!=b[3],"curriculum same graph and source")
                if kind=="reachable-pair":
                    require(all(r["distance"] is not None for r in group)
                            and first["old_vector"]==group[1]["old_vector"],"curriculum reachable semantic pair")
                    pair_distances[tuple(sorted(r["distance"] for r in group))]+=1
                else:
                    require(phase=="teacher" and kind=="mixed-control"
                            and sum(r["distance"] is None for r in group)==1
                            and first["old_vector"][:4]==group[1]["old_vector"][:4],
                            "curriculum teacher mixed control")
            seen.add(sig)
        quota=3 if phase=="teacher" else 4
        require(pair_distances==Counter({tuple(sorted(x)):quota for x in PAIR_DISTANCES})
                and kinds==({"reachable-pair":18,"mixed-control":6} if phase=="teacher"
                             else {"reachable-pair":24,"unreachable":8})
                and sum(r["expected"] for r in rows)==24,"curriculum exact quotas and label balance")
        hist[phase]=dict(sorted(counts.items()))
    require(len(seen)==9058 and len(all_payloads)==104,"curriculum exact structural novelty")
    return hist

def prepare(source):
    excluded=exclusions(source);seen=set(excluded);data={}
    for phase,quota in (("teacher",3),("held",4)):
        rng=random.Random(228101 if phase=="teacher" else 228102);rows=[]
        for pair in PAIR_DISTANCES:
            for _ in range(quota):rows.extend(make_rows(rng,seen,phase,pair,False,"reachable-pair"))
        for d in (TEACHER_CONTROL if phase=="teacher" else HELD_CONTROL):
            rows.extend(make_rows(rng,seen,phase,(d,),True,"mixed-control" if phase=="teacher" else "unreachable"))
        rng.shuffle(rows);data[phase]=rows
    hist=audit(data,excluded)
    pins={"contract":CONTRACT,"status":"PREPARED","source_diagnostics_sha256":DIAGNOSTIC_PIN,
          "excluded_count":9002,"excluded_sha256":_hash(excluded),"new_structures":56,
          "teacher_cases":48,"held_cases":56,"teacher_reachable_pairs":18,"teacher_mixed_controls":6,
          "held_reachable_pairs":24,"held_unreachable_controls":8,"distance_histogram":hist,
          "teacher_sha256":_hash(data["teacher"]),"held_sha256":_hash(data["held"]),
          "data_sha256":_hash(data),"native_episodes":0,"learning_authorized":False,
          "admission_authorized":False,"scope":"structural generalization within full supported horizons, not length extrapolation"}
    return excluded,data,pins

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source",type=Path,required=True);p.add_argument("--output",type=Path,required=True)
    a=p.parse_args();excluded,data,pins=prepare(a.source);a.output.mkdir(parents=True,exist_ok=False)
    for k,v in (("excluded",excluded),("teacher",data["teacher"]),("held",data["held"]),("pins",pins)):
        _write(a.output/(k+".json"),v)
    print(json.dumps(pins,indent=2))

if __name__=="__main__":main()
