from vibeweights.fixture_memo import fixture_cache,memoized_fixture


def test_nested_default_isolation_and_opt_in_sharing():
    calls=[]
    @memoized_fixture
    def rows(seed):
        calls.append(seed)
        return [{"seed":seed,"values":[1,2]}]
    with fixture_cache():
        rows(1)
        with fixture_cache():rows(1)
        rows(1)
    assert calls==[1,1]
    calls.clear()
    with fixture_cache(max_entries=2,share_nested=True):
        a=rows(1)
        a[0]["values"].append(3)
        with fixture_cache():
            b=rows(1)
            assert b==[{"seed":1,"values":[1,2]}]
            b[0]["seed"]=99
            rows(2)
        assert rows(1)==[{"seed":1,"values":[1,2]}]
        rows(3)
        rows(2)
    assert calls==[1,2,3,2]
    rows(1);rows(1)
    assert calls==[1,2,3,2,1,1]
