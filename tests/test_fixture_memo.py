import pytest
from vibeweights.fixture_memo import fixture_cache, memoized_fixture


def test_fixture_cache_is_opt_in_scoped_and_defensive():
    calls = []

    @memoized_fixture
    def draw(*, seed=1, excluded=(), counts=None):
        calls.append(seed)
        return {"rows": [seed], "excluded": sorted(excluded), "counts": counts}

    assert draw() == draw()
    assert calls == [1, 1]
    with fixture_cache():
        result = draw(excluded={"b", "a"}, counts={"x": 1, "y": 2})
        result["rows"].append(99)
        result["counts"]["x"] = 9
        assert draw(counts={"y": 2, "x": 1}, excluded={"a", "b"}, seed=1) == {
            "rows": [1], "excluded": ["a", "b"], "counts": {"x": 1, "y": 2}}
        assert calls == [1, 1, 1]
        assert draw(seed=2)["rows"] == [2]
        with fixture_cache():
            assert draw(seed=2)["rows"] == [2]
        assert draw(seed=2)["rows"] == [2]
    assert draw(seed=2)["rows"] == [2]
    assert calls == [1, 1, 1, 2, 2, 2]


def test_bounded_cache_and_failed_calls_are_not_reused():
    calls = []

    @memoized_fixture
    def draw(seed):
        calls.append(seed)
        if seed == -1:
            raise RuntimeError("fixture failure")
        return [seed]

    with fixture_cache(max_entries=1):
        for seed in (1, 2, 1):
            assert draw(seed) == [seed]
        for _ in range(2):
            with pytest.raises(RuntimeError, match="fixture failure"):
                draw(-1)
    assert calls == [1, 2, 1, -1, -1]
    with pytest.raises(ValueError):
        with fixture_cache(0):
            pass
