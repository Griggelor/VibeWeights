from vibeweights.serial_expansion_qualification import _mapping


def test_expansion_requires_original_coverage_and_one_complete_candidate_context():
    cohort=[{"payload":[t]} for t in (21,22) for _ in range(16)]
    old={"21":["a"],"22":["z"]};peers=["a","b","z"]
    good={21:{"a":16,"b":16,"z":0},22:{"a":0,"b":0,"z":16}}
    assert _mapping(cohort,peers,good,old,"b")==({"21":["a","b"],"22":["z"]},True)
    for altered in (
        {21:{"a":0,"b":16,"z":0},22:good[22]},
        {21:{"a":16,"b":15,"z":0},22:good[22]},
        {21:{"a":16,"b":0,"z":0},22:good[22]},
        {21:good[21],22:{"a":0,"b":16,"z":16}},
    ):
        assert _mapping(cohort,peers,altered,old,"b")[1] is False
