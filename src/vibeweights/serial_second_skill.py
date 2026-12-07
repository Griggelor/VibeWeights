"""Independent teaching/checking services for a second bounded graph skill.

The binary target is even reachable-count (including the source). Teacher
uses BFS; checker separately computes Warshall closure. These are external
research services, not native peer computations or task-owner routing.
"""
from .abi import ContractError
from .reachability_protocol import decode,bfs_distances,encode,closure_oracle
from .social_serial import require

TAG=24
CONTRACT="serial-even-reachable-count-v1"


def teacher(payload):
    if type(payload) not in (tuple,list) or not payload or payload[0]!=TAG:return None
    try:n,e,s,_=decode(payload[1:])
    except ContractError:return None
    return int(len(bfs_distances(n,e,s))%2==0)


def checker(payload,value):
    if type(value) is not int or value not in (0,1):return False
    if type(payload) not in (tuple,list) or not payload or payload[0]!=TAG:return False
    try:n,e,s,_=decode(payload[1:])
    except ContractError:return False
    count=1+sum(closure_oracle(encode(n,e,s,i)) for i in range(n) if i!=s)
    return value==int(count%2==0)
