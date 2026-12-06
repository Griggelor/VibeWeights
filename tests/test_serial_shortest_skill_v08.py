"""Reference semantics, not a neural competence test."""
import pytest
from vibeweights.abi import ContractError
from vibeweights.reachability_protocol import encode
from vibeweights.serial_shortest_skill import TAG,teacher,checker,independent_distance
from vibeweights.serial_second_skill import teacher as even_count

def test_same_graph_source_old_count_parity_new_target_distance_differs():
    e=((0,1),(1,2),(2,3),(3,4),(4,1))
    a=[TAG,*encode(8,e,0,2)];b=[TAG,*encode(8,e,0,3)];c=[TAG,*encode(8,e,0,7)]
    assert independent_distance(a)==2 and independent_distance(b)==3 and independent_distance(c) is None
    assert (teacher(a),teacher(b),teacher(c))==(0,1,0)
    assert even_count([24,*a[1:]])==even_count([24,*b[1:]])
    for p,y in ((a,0),(b,1),(c,0)):
        assert checker(p,y) and not checker(p,1-y) and not checker(p,bool(y))

def test_shortest_not_arbitrary_odd_walk():
    # Direct edge has shortest length1 despite an additional path length2.
    p=[TAG,*encode(8,((0,1),(0,2),(2,1)),0,1)]
    assert teacher(p)==1 and independent_distance(p)==1 and checker(p,1)
    # A cycle gives longer walks, not a different shortest distance.
    p=[TAG,*encode(8,((0,1),(1,2),(2,3),(3,1)),0,2)]
    assert independent_distance(p)==2 and teacher(p)==0

def test_malformed_and_wrong_symbol_refused():
    for p in ([24,1],[TAG,1],[TAG,8,0,0,0],None,[26.0,8,0,1,0]):
        assert teacher(p) is None and not checker(p,0)
        with pytest.raises(ContractError):independent_distance(p)
