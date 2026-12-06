"""External reference services for a semantically independent graph task.

Tag 26 is a proposed unused transport symbol, not a population admission.
Answer 1 iff the queried target has a finite odd shortest directed path
length from the source. Unreachable targets have answer 0. No symbolic
teacher/checker may be used in a native peer or learned input transform.
"""
from .abi import ContractError
from .reachability_protocol import decode,bfs_distances

TAG=26
CONTRACT="serial-odd-shortest-path-v1"


def _decode(payload):
    if type(payload) not in (tuple,list) or not payload or type(payload[0]) is not int or payload[0]!=TAG:
        return None
    try:return decode(payload[1:])
    except ContractError:return None


def teacher(payload):
    g=_decode(payload)
    if g is None:return None
    n,e,s,t=g;d=bfs_distances(n,e,s).get(t)
    return int(d is not None and d%2==1)


def independent_distance(payload):
    """Min-plus all-pairs shortest paths, separate from BFS teacher."""
    g=_decode(payload)
    if g is None:raise ContractError("shortest-path valid task payload required")
    n,e,s,t=g;inf=n+1
    d=[[0 if i==j else inf for j in range(n)] for i in range(n)]
    for u,v in e:d[u][v]=1
    for k in range(n):
        for i in range(n):
            for j in range(n):
                d[i][j]=min(d[i][j],d[i][k]+d[k][j])
    return None if d[s][t]==inf else d[s][t]


def checker(payload,value):
    if type(value) is not int or value not in (0,1) or _decode(payload) is None:return False
    d=independent_distance(payload)
    return value==int(d is not None and d%2==1)
