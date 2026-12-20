"""Checks on the controlled population-head comparison and real episode probe."""
import importlib.util
import math
from pathlib import Path

import pytest

spec = importlib.util.spec_from_file_location('trial_population07', Path(__file__).parents[1] / 'scripts/trial_population07.py')
trial = importlib.util.module_from_spec(spec)
spec.loader.exec_module(trial)


def test_data_and_schedules_are_balanced_paired_and_disjoint():
    datasets = {s: trial.examples(s, 'train', 4, 12) for s in trial.TAUGHT}
    for rows in datasets.values():
        assert sum(y > 0 for _, y in rows) == 6
        assert all(abs(v) <= 1 for x, _ in rows for v in x)
    assert trial.examples('old_a', 'train', 4, 12) != trial.examples('old_a', 'held', 4, 12)
    for order in (0, 1):
        a = trial.schedule(4, order, 'mixed', 12)
        b = trial.schedule(4, order, 'block', 12)
        assert sorted(a) == sorted(b)
        assert {s for s, _ in a} == set(trial.TAUGHT)
        assert a != b
    with pytest.raises(ValueError):
        trial.schedule(4, 2, 'block', 12)
    with pytest.raises(ValueError):
        trial.examples('new', 'held', 4, 3)


def test_frozen_group_untouched_head_and_restart(tmp_path):
    path = tmp_path / 'heads.db'
    store, pop = trial.open_population(path)
    trial.pretrain(pop, 0, count=4)
    store.close()
    result = trial.run_arm(path, 0, 0, 'block', (0., 1.), count=4)
    assert result['reopen_and_continue_equal'] and result['untouched_head_equal']
    assert result['frozen_activation_equal']
    assert result['movement']['alpha>'] == 0
    assert result['movement']['alpha>beta'] > 0
    assert result['movement']['beta>'] == 0
    for s in trial.SUBJECTS:
        for h in ('alpha>', 'alpha>beta'):
            row = result['final'][s][h]
            assert all(math.isfinite(v) for v in row.values())
            assert row['accuracy'] == pytest.approx(result['baseline'][s][h]['accuracy'] - row['lost'] + row['gained'])
    assert set(result['last_seen']) == set(trial.TAUGHT)


def test_bad_updates_rejected_without_writes(tmp_path):
    store, pop = trial.open_population(tmp_path / 'bad.db')
    try:
        before = trial.heads(pop)
        with pytest.raises(ValueError):
            trial.update(pop, 'bad', ((0., 0., 0., 0.), 1.), (float('nan'), 1.))
        with pytest.raises(ValueError):
            trial.update(pop, 'bad', ((0., 0., 0., 2.), 1.), (1., 1.))
        assert trial.heads(pop) == before
    finally:
        store.close()


def test_real_cooperation_switch_and_no_recall_control():
    result = trial.cooperation_switch()
    for name in ('normal', 'slow'):
        assert result[name]['before']['members'] == ['alpha', 'beta']
        assert result[name]['before']['verified']
        assert result[name]['without_recall']['members'] == ['alpha']
        assert not result[name]['without_recall']['verified']
        assert result[name]['after']['updates'] == 0
    assert result['normal']['after']['members'] == ['alpha', 'gamma']
    assert result['normal']['after']['verified']
    assert result['slow']['after']['members'] == ['alpha', 'beta']
    assert not result['slow']['after']['verified']


def test_diagnostic_tolerance_is_not_an_accuracy_tolerance(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).parents[1] / "scripts"))
    from compare_population07 import compare
    for field in ("mse", "accuracy"):
        def row(v):
            return {"summary": {"a": {field: v}}}
        if field == "mse":
            compare(row(.5), row(.500001))
        else:
            with pytest.raises(ValueError):
                compare(row(.5), row(.500001))
        with pytest.raises(ValueError):
            compare(row(.5), row(.50001))
