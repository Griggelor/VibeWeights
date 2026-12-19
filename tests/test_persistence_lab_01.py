import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / 'scripts' / 'persistence_lab_01.py'


def run_report():
    result = subprocess.run([sys.executable, str(SCRIPT)], cwd=ROOT, text=True,
                            capture_output=True, check=True)
    return json.loads(result.stdout)


def test_cold_scoped_fact_lifecycle_is_deterministic():
    report = run_report()
    assert report == run_report()
    assert (report['passed'], report['total']) == (11, 11)
    assert report['model_calls'] == report['weight_updates'] == 0
    assert report['fresh_processes'] == 4
    cases = {(c['phase'], c['case']): c for c in report['cases']}
    assert all(c['pass'] and c['actual'] == c['expected'] for c in cases.values())
    assert cases['seed', 'unadopted']['actual'] is None
    assert cases['cold', 'counterworld_transport']['actual'] == 'train'
    assert cases['cold', 'unknown_world']['actual'] is None
    assert cases['cold', 'unknown_property']['actual'] is None
    assert cases['after', 'corrected_transport']['actual'] == 'bicycle'
    assert cases['after', 'withdrawn_counterworld']['actual'] is None
    assert cases['after', 'retained_drink']['actual'] == 'tea'
