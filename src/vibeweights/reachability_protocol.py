"""R1 formal reachability fixture protocol, not a learned core or router.

Graph first, paired positive/negative query second. Separate evaluator-only
labels; model-facing numeric input has no task answer, path or trace.
"""
from collections import Counter,deque
from itertools import product
import random
from .fixture_memo import memoized_fixture
from .abi import ContractError
from .qwen3_fragments import _hash

CONTRACT="r1-directed-reachability-v1"
SEEDS=(139001,139002,139003)
SPLITS={"practice":24,"anchors":8,"calibration":8,"selection":8,"holdout":8,
        "length_ood":8,"structure_ood":8}
MAX_EDGES=62
MAX_ATTEMPTS=20000

def graph(n,edges):
    if (type(n) is not int or not 2<=n<=12 or type(edges) not in (list,tuple)
        or not 0<=len(edges)<=MAX_EDGES):raise ContractError("reachability graph bounds")
    out=[]
    for e in edges:
        if (type(e) not in (tuple,list) or len(e)!=2 or any(type(x) is not int or not 0<=x<n for x in e)
            or e[0]==e[1]):raise ContractError("reachability edge")
        out.append(tuple(e))
    if len(set(out))!=len(out):raise ContractError("reachability duplicate edge")
    return tuple(sorted(out))

def encode(n,edges,s,t):
    e=graph(n,edges)
    if any(type(x) is not int or not 0<=x<n for x in (s,t)) or s==t:
        raise ContractError("reachability distinct query")
    return (n,s,t,len(e),*(x for pair in e for x in pair))

def decode(payload):
    if type(payload) not in (list,tuple) or not 4<=len(payload)<=128 or any(type(x) is not int for x in payload):
        raise ContractError("reachability input")
    n,s,t,m=payload[:4]
    if not 0<=m<=MAX_EDGES or len(payload)!=4+2*m:raise ContractError("reachability edge count")
    e=tuple(zip(payload[4::2],payload[5::2]))
    if tuple(payload)!=encode(n,e,s,t):raise ContractError("reachability canonical input")
    return n,e,s,t

def bfs_distances(n,edges,s):
    adj=[[] for _ in range(n)]
    for u,v in edges:adj[u].append(v)
    distances={s:0};queue=deque([s])
    while queue:
        u=queue.popleft()
        for v in adj[u]:
            if v not in distances:distances[v]=distances[u]+1;queue.append(v)
    return distances

def bfs_oracle(payload):
    n,e,s,t=decode(payload)
    return int(t in bfs_distances(n,e,s))

def closure_oracle(payload):
    """Independent Warshall boolean closure, no BFS or generated witness."""
    n,e,s,t=decode(payload);m=[[False]*n for _ in range(n)]
    for u,v in e:m[u][v]=True
    for k in range(n):
        for i in range(n):
            for j in range(n):
                m[i][j]=m[i][j] or (m[i][k] and m[k][j])
    return int(m[s][t])

def cyclic(n,e):
    # Independent Kahn topological elimination.
    incoming=[0]*n;adj=[[] for _ in range(n)]
    for u,v in e:incoming[v]+=1;adj[u].append(v)
    ready=[i for i in range(n) if incoming[i]==0];count=0
    while ready:
        u=ready.pop();count+=1
        for v in adj[u]:
            incoming[v]-=1
            if incoming[v]==0:ready.append(v)
    return count!=n

def structural_signature(n,edges):
    """Directed WL invariant: unequal signatures imply non-isomorphic graphs.

    It is conservative: some non-isomorphic graphs share signatures and are
    discarded. No claim of complete isomorphism canonization.
    """
    e=graph(n,edges);inc=[[] for _ in range(n)];out=[[] for _ in range(n)]
    for u,v in e:out[u].append(v);inc[v].append(u)
    colors=["node"]*n;layers=[]
    for _ in range(n):
        colors=[_hash([colors[u],sorted(colors[v] for v in inc[u]),sorted(colors[v] for v in out[u])]) for u in range(n)]
        layers.append(sorted(Counter(colors).items()))
    return _hash([n,len(e),layers])

def _draw(rng,split):
    n=rng.randrange(9,13) if split=="length_ood" else rng.randrange(6,9)
    order=list(range(n));rng.shuffle(order);p=rng.choice((.20,.30,.40))
    if split=="structure_ood":
        possible=[(u,v) for u,v in product(order,repeat=2) if u!=v]
    else:possible=[(u,v) for i,u in enumerate(order) for v in order[i+1:]]
    e=tuple(sorted((u,v) for u,v in possible if rng.random()<p))
    if len(e)>MAX_EDGES or cyclic(n,e)!=(split=="structure_ood"):return None
    minimum=3 if split=="length_ood" else 2
    pairs=[]
    for s in order:
        d=bfs_distances(n,e,s);pos=[t for t in order if d.get(t,0)>=minimum]
        neg=[t for t in order if t not in d]
        if pos and neg:pairs.append((s,pos,neg))
    if not pairs:return None
    s,pos,neg=rng.choice(pairs)
    queries=[(s,rng.choice(pos),1),(s,rng.choice(neg),0)];rng.shuffle(queries)
    return n,e,queries

@memoized_fixture
def generate():
    """Fixed public benchmark development fixtures; not secret final holdout."""
    seen=set();rows=[]
    for seed in SEEDS:
        for split,count in SPLITS.items():
            rng=random.Random(int(_hash([CONTRACT,seed,split])[:16],16));accepted=0
            for _ in range(MAX_ATTEMPTS):
                if accepted==count:break
                draw=_draw(rng,split)
                if draw is None:continue
                n,e,queries=draw;sig=structural_signature(n,e)
                if sig in seen:continue
                seen.add(sig)
                graph_id=_hash([n,e])
                for s,t,label in queries:
                    payload=encode(n,e,s,t)
                    if bfs_oracle(payload)!=label or closure_oracle(payload)!=label:
                        raise ContractError("reachability independent oracle disagreement")
                    rows.append({"seed":seed,"split":split,"graph_id":graph_id,"structure":sig,
                                 "payload":list(payload),"case":_hash(payload),"expected":label})
                accepted+=1
            if accepted!=count:raise ContractError("reachability fixture generation exhausted")
    return {"contract":CONTRACT,"seeds":list(SEEDS),"splits":SPLITS.copy(),"rows":rows}

def audit(dataset):
    if (dataset.get("contract")!=CONTRACT or dataset.get("seeds")!=list(SEEDS)
        or dataset.get("splits")!=SPLITS or type(dataset.get("rows")) is not list
        or len(dataset["rows"])!=2*len(SEEDS)*sum(SPLITS.values())):
        raise ContractError("reachability dataset contract")
    counts=Counter();groups={};structures={};cases=set();control=Counter()
    for r in dataset["rows"]:
        if set(r)!={"seed","split","graph_id","structure","payload","case","expected"} or r["seed"] not in SEEDS or r["split"] not in SPLITS:
            raise ContractError("reachability row contract")
        n,e,s,t=decode(r["payload"]);split=r["split"];label=r["expected"]
        g=_hash([n,e]);sig=structural_signature(n,e);case=_hash(r["payload"])
        if (r["graph_id"]!=g or r["structure"]!=sig or r["case"]!=case or case in cases
            or type(label) is not int or label not in (0,1) or bfs_oracle(r["payload"])!=label or closure_oracle(r["payload"])!=label
            or not (9<=n<=12 if split=="length_ood" else 6<=n<=8)
            or cyclic(n,e)!=(split=="structure_ood") or (s,t) in e):
            raise ContractError("reachability identity/oracle/split")
        if label and bfs_distances(n,e,s)[t]<(3 if split=="length_ood" else 2):
            raise ContractError("reachability path length")
        key=(r["seed"],split,g)
        if sig in structures and structures[sig]!=key:raise ContractError("reachability cross-graph structural overlap")
        structures[sig]=key;cases.add(case);groups.setdefault(key,[]).append((s,t,label));counts[(r["seed"],split,label)]+=1
        control[(split,"always_zero")]+=int(label==0)
        control[(split,"direct_edge")]+=int(int((s,t) in e)==label)
    for k,items in groups.items():
        if len(items)!=2 or items[0][0]!=items[1][0] or {v[2] for v in items}!={0,1}:
            raise ContractError("reachability paired graph")
    for seed in SEEDS:
        for split,count in SPLITS.items():
            if any(counts[(seed,split,y)]!=count for y in (0,1)):
                raise ContractError("reachability balance")
    return {"status":"PROTOCOL_PASS","dataset_sha256":_hash(dataset),"graphs":len(groups),"cases":len(cases),
            "structural_signatures":len(structures),"oracle_agreement":len(cases),
            "splits":{k:{"graphs":v*len(SEEDS),"cases":2*v*len(SEEDS),
                         "always_zero_correct":control[(k,"always_zero")],"direct_edge_correct":control[(k,"direct_edge")]}
                      for k,v in SPLITS.items()},
            "scope":"public paired development fixtures; independent evaluator needed for future unseen final tests"}

def model_input(row):
    """Only numeric problem data; never hand an entire labeled row to a core."""
    decode(row["payload"]);return tuple(row["payload"])
