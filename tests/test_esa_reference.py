import itertools
import numpy as np
import pytest
from vibeweights.esa_reference import StreamingSubspace, cases, relative_error, run_report


def fit(xs, mode="sum", residual="none", rank=1):
    tracker = StreamingSubspace(rank, mode, residual, int(residual != "none"))
    for x in xs:
        tracker.add(x)
    return tracker


def test_cancellation_scatter_retains_opposite_deltas():
    xs = cases()["cancellation"]
    a, b = fit(xs), fit(xs, "scatter")
    assert relative_error(xs[0], a.reconstruct(0)) == pytest.approx(1)
    assert relative_error(xs[1], a.reconstruct(1)) == pytest.approx(1)
    for i in (0, 1):
        np.testing.assert_allclose(b.reconstruct(i), xs[i], atol=1e-12)
    assert relative_error(xs[2], b.reconstruct(2)) == pytest.approx(1)


def test_drift_rescue_protects_later_lost_component():
    xs = cases()["drift"]
    plain = fit(xs)
    arrival = fit(xs, residual="arrival")
    rescue = fit(xs, residual="rescue")
    assert relative_error(xs[0], plain.reconstruct(0)) == pytest.approx(1)
    assert relative_error(xs[0], arrival.reconstruct(0)) == pytest.approx(1)
    for i, x in enumerate(xs):
        np.testing.assert_allclose(rescue.reconstruct(i), x, atol=1e-12)


@pytest.mark.parametrize("case", ["cancellation", "drift"])
@pytest.mark.parametrize("mode", ["sum", "scatter"])
def test_rescue_rank_one_cases_all_orders(case, mode):
    xs = cases()[case]
    for order in itertools.permutations(range(3)):
        t = fit([xs[i] for i in order], mode, "rescue")
        for j, i in enumerate(order):
            np.testing.assert_allclose(t.reconstruct(j), xs[i], atol=1e-12)


def test_mixed_rank_budget_not_magic():
    x = cases()["mixed"][0]
    t = fit([x], residual="rescue")
    assert relative_error(x, t.reconstruct(0)) == pytest.approx(1 / np.sqrt(14))
    assert np.linalg.matrix_rank(t.reconstruct(0)) <= 2


def test_rectangular_common_row_space_exact_and_input_not_retained():
    x = np.array([[1., 2., 0.], [3., 4., 0.]])
    y = np.array([[0., 5., 0.], [2., 1., 0.]])
    saved = x.copy()
    t = fit([x, y], rank=2)
    x[:] = 0
    np.testing.assert_allclose(t.reconstruct(0), saved, atol=1e-12)
    np.testing.assert_allclose(t.reconstruct(1), y, atol=1e-12)
    out = t.reconstruct(0)
    out[:] = 0
    np.testing.assert_allclose(t.reconstruct(0), saved, atol=1e-12)


def test_rectangular_max_rank_can_still_lose_shared_row_space():
    x = np.array([[1., 0., 0.], [0., 1., 0.]])
    y = np.array([[0., 0., 2.], [0., 0., 0.]])
    t = fit([x, y], rank=2)
    assert relative_error(x, t.reconstruct(0)) > 0.5


def test_validation_and_state_unchanged_after_rejection():
    t = fit([np.eye(3)])
    before = t.reconstruct(0).copy()
    size = t.state_bytes()
    for x in (np.eye(2), np.ones(3), np.full((3, 3), np.nan), np.eye(3, dtype=complex)):
        with pytest.raises(ValueError):
            t.add(x)
        assert t.state_bytes() == size
        np.testing.assert_array_equal(t.reconstruct(0), before)
    with pytest.raises(IndexError):
        t.reconstruct(-1)
    with pytest.raises(ValueError):
        StreamingSubspace(0)
    with pytest.raises(ValueError):
        StreamingSubspace(1, residual="rescue")


def test_report_complete_and_cost_accounting():
    r = run_report()
    assert not r["full_sst_replication"] and not r["native_semantic_evidence"]
    assert len(r["rows"]) == 3 * 6 * 6
    assert len(r["summary"]) == 18
    assert len({(x["case"], tuple(x["order"]), x["arm"]) for x in r["rows"]}) == 108
    for row in r["rows"]:
        assert [len(s["errors"]) for s in row["steps"]] == [1, 2, 3]
        assert all(np.isfinite(e) and e >= 0 for s in row["steps"] for e in s["errors"])
        assert all(s["state_bytes"] > 0 for s in row["steps"])
    assert fit(cases()["drift"]).state_bytes() == 144
    assert fit(cases()["drift"], "scatter", "rescue").state_bytes() == 384
