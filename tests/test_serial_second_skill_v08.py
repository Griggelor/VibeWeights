from vibeweights.reachability_protocol import encode
from vibeweights.serial_second_skill import teacher,checker

def test_independent_even_reachable_count_not_majority_or_reachability():
    # Both queries unreachable, both below majority, different reachable parity.
    a=[24,*encode(8,[(0,1)],0,7)]
    b=[24,*encode(8,[(0,1),(1,2)],0,7)]
    assert teacher(a)==1 and teacher(b)==0
    assert checker(a,1) and checker(b,0)
    assert not checker(a,0) and not checker(b,1)
    assert teacher([25,1]) is None and not checker([25,1],1)
    assert teacher([24,1]) is None and not checker([24,1],1)
