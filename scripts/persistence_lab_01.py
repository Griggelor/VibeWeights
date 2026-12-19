"""Cold-process experiment on Application's scoped fact journal; no model calls."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from vibeweights.application import Application

FACTS = (
    ('blue', {'subject': 'Mira', 'relation': 'transport', 'value': 'boat'}),
    ('blue', {'subject': 'Mira', 'relation': 'drink', 'value': 'tea'}),
    ('red', {'subject': 'Mira', 'relation': 'transport', 'value': 'train'}),
)
KEY = {'subject': 'Mira', 'relation': 'transport'}
OTHER = {'subject': 'Mira', 'relation': 'drink'}


def open_app(directory):
    return Application(ROOT, journal_path=directory / 'journal.sqlite', dialogue_owner='lab-owner')


def propose_adopt(app, world, fact, *, expected=None):
    # The host provides the interpretation. Proposal and adoption are separate turns.
    p = app.semantic_fact('Context supplied by the host.', action='propose', world=world,
                          fact=fact, expected=expected, session='context')
    assert p['status'] == 'HYPOTHESIS' and not p['verified']
    a = app.semantic_fact('I explicitly adopt this exact fictional assumption.', action='adopt',
                          world=world, proposal_id=p['record'], expected=expected, session='context')
    assert a['status'] == 'SCOPED_ASSUMPTION' and not a['empirically_verified']
    return a['record']


def read(app, world, query, session):
    r = app.semantic_fact('New typed question.', action='recall', world=world,
                          query=query, session=session)
    return r['statement']['value'] if r['status'] == 'SCOPED_ASSUMPTION' else None


def phase(directory, name):
    state_file = directory / 'state.json'
    if name == 'seed':
        with open_app(directory) as app:
            # Unadopted proposal cannot answer even an exact query.
            p = app.semantic_fact('Unadopted context.', action='propose', world='blue',
                                  fact={'subject': 'Noah', 'relation': 'drink', 'value': 'water'})
            pre = read(app, 'blue', {'subject': 'Noah', 'relation': 'drink'}, 'probe')
            assert p['status'] == 'HYPOTHESIS' and pre is None
            ids = [propose_adopt(app, w, f) for w, f in FACTS]
        state_file.write_text(json.dumps(ids))
        return {'unadopted': pre}
    ids = json.loads(state_file.read_text())
    if name == 'cold':
        # New process and session; no teacher is configured and no source text is resent.
        with open_app(directory) as app:
            return {'new_blue_transport': read(app, 'blue', KEY, 'new-task'),
                    'new_blue_drink': read(app, 'blue', OTHER, 'new-task'),
                    'counterworld_transport': read(app, 'red', KEY, 'new-task'),
                    'unknown_world': read(app, 'green', KEY, 'new-task'),
                    'unknown_property': read(app, 'blue', {'subject': 'Mira', 'relation': 'job'}, 'new-task')}
    if name == 'change':
        with open_app(directory) as app:
            new = propose_adopt(app, 'blue', {**FACTS[0][1], 'value': 'bicycle'}, expected=ids[0])
            withdrawn = app.semantic_fact('I withdraw this assumption.', action='withdraw', world='red',
                                          query=KEY, expected=ids[2], session='revision')
            assert withdrawn['status'] == 'WITHDRAWN'
        return {'corrected': new != ids[0], 'withdrawn': True}
    if name == 'after':
        with open_app(directory) as app:
            return {'corrected_transport': read(app, 'blue', KEY, 'later-task'),
                    'retained_drink': read(app, 'blue', OTHER, 'later-task'),
                    'withdrawn_counterworld': read(app, 'red', KEY, 'later-task')}
    raise ValueError(name)


EXPECTED = {
    'seed': {'unadopted': None},
    'cold': {'new_blue_transport': 'boat', 'new_blue_drink': 'tea',
             'counterworld_transport': 'train', 'unknown_world': None, 'unknown_property': None},
    'change': {'corrected': True, 'withdrawn': True},
    'after': {'corrected_transport': 'bicycle', 'retained_drink': 'tea', 'withdrawn_counterworld': None},
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--phase', choices=tuple(EXPECTED), help=argparse.SUPPRESS)
    parser.add_argument('--workdir', type=Path, help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.phase:
        print(json.dumps(phase(args.workdir, args.phase), sort_keys=True))
        return
    actual = {}
    with tempfile.TemporaryDirectory(prefix='persistence-lab-') as tmp:
        for name in EXPECTED:
            child = subprocess.run([sys.executable, str(Path(__file__).resolve()), '--phase', name,
                                    '--workdir', tmp], capture_output=True, text=True, check=True)
            actual[name] = json.loads(child.stdout)
    cases = [{'phase': phase_name, 'case': case, 'expected': expected,
              'actual': actual[phase_name][case], 'pass': actual[phase_name][case] == expected}
             for phase_name, checks in EXPECTED.items() for case, expected in checks.items()]
    report = {'contract': 'persistence-lab-01', 'evaluation': 'controlled-host-typed-facts',
              'model_calls': 0, 'weight_updates': 0, 'fresh_processes': 4,
              'passed': sum(c['pass'] for c in cases), 'total': len(cases), 'cases': cases}
    print(json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True))
    if report['passed'] != report['total']:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
