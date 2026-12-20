"""Prüft Auswertung und Versuchsaufbau ohne Modellaufrufe."""
import importlib.util
from pathlib import Path
from unittest.mock import patch

spec = importlib.util.spec_from_file_location('trial_links05', Path(__file__).resolve().parents[1] / 'scripts' / 'trial_links05.py')
trial = importlib.util.module_from_spec(spec)
spec.loader.exec_module(trial)


def test_fixtures_are_distinct_and_counterfactual():
    for domain, d in trial.DOMAINS.items():
        rows = trial.facts(domain)
        assert len(rows) == 12
        assert len(set(d['targets'])) == len(set(d['probe'])) == 4
        assert set(d['targets']).isdisjoint(d['probe'])
        assert all(not d['question'] in row for row in rows)
        assert len(trial.facts(domain, incomplete=True)) == 11


def test_runner_records_failures_and_strictly_checks_lines():
    class Result:
        returncode = 0
        stdout = 'Vorschlag Ja/Nein\nGelernt.\nzusätzlich\n'
        stderr = ''
    with patch.object(trial.subprocess, 'run', return_value=Result()):
        result = trial.invoke('link_chat', [], [('Fakt', 'vorschlag'), ('Ja', 'Gelernt.')])
    assert not result['ok']
    assert all(c['ok'] for c in result['dialog'])
    Result.stdout = 'Kein Vorschlag\nFalsch\n'
    with patch.object(trial.subprocess, 'run', return_value=Result()):
        result = trial.invoke('link_chat', [], [('Fakt', 'vorschlag'), ('Ja', 'Gelernt.')])
    assert not result['ok'] and not any(c['ok'] for c in result['dialog'])
