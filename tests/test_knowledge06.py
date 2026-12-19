"""Exercise the selector through the real Application and persistent journal."""
from pathlib import Path

import pytest

from vibeweights.application import Application
from vibeweights.abi import ContractError
from vibeweights.knowledge06 import current_rule

ROOT = Path(__file__).resolve().parents[1]


def propose(app, world, subject, relation, value, expected=None):
    return app.semantic_fact(
        'Host supplies an observation.', action='propose', world=world,
        fact={'subject': subject, 'relation': relation, 'value': value},
        expected=expected, session='seed',
    )['record']


def adopt(app, world, proposal, expected=None):
    result = app.semantic_fact(
        'I explicitly adopt this assumption.', action='adopt', world=world,
        proposal_id=proposal, expected=expected, session='seed',
    )
    assert result['status'] == 'SCOPED_ASSUMPTION'
    assert result['empirically_verified'] is False
    return result['record']


def get(app, world='blue', subject='Mira', relation='rule'):
    return current_rule(app, world=world, subject=subject, relation=relation)


def test_scoped_lifecycle_survives_reopen(tmp_path):
    journal = tmp_path / 'journal.sqlite'
    def opened(owner='alice'):
        return Application(ROOT, journal_path=journal, dialogue_owner=owner)

    with opened() as app:
        draft = propose(app, 'blue', 'Mira', 'rule', 'old rule')
        assert get(app) is None
        original = adopt(app, 'blue', draft)
        adopt(app, 'red', propose(app, 'red', 'Mira', 'rule', 'red secret'))
        adopt(app, 'blue', propose(app, 'blue', 'Nora', 'rule', 'Nora secret'))
        adopt(app, 'blue', propose(app, 'blue', 'Mira', 'other', 'other secret'))
        assert get(app, subject='  MIRA  ', relation=' RULE ') == 'old rule'
        assert get(app, world='green') is None
        assert get(app, subject='Miri') is None
        assert get(app, relation='missing') is None
        correction = propose(app, 'blue', 'Mira', 'rule', 'new rule', expected=original)
        # A proposed correction cannot supersede the adopted head.
        assert get(app) == 'old rule'
        new = adopt(app, 'blue', correction, expected=original)
        assert get(app) == 'new rule'
        with pytest.raises(ContractError):
            propose(app, 'blue', 'Mira', 'rule', 'stale', expected=original)
        assert get(app, world='red') == 'red secret'
        assert get(app, subject='Nora') == 'Nora secret'
    with opened() as app:
        assert get(app) == 'new rule'
        result = app.semantic_fact(
            'I withdraw this assumption.', action='withdraw', world='blue',
            query={'subject': 'Mira', 'relation': 'rule'}, expected=new, session='revision',
        )
        assert result['status'] == 'WITHDRAWN'
        assert get(app) is None
        assert get(app, world='red') == 'red secret'
        assert get(app, subject='Nora') == 'Nora secret'
        assert get(app, relation='other') == 'other secret'
    # The journal binds its owner and rejects attempts to reopen it as another.
    with pytest.raises(ContractError):
        opened('bob')
    with opened() as app:
        assert get(app) is None
        assert get(app, world='red') == 'red secret'


def test_exact_lookup_does_not_scan_model_candidates(tmp_path):
    with Application(ROOT, journal_path=tmp_path / 'many.sqlite', dialogue_owner='alice') as app:
        for i in range(18):
            subject = f'Person {i}'
            adopt(app, 'blue', propose(app, 'blue', subject, 'rule', f'rule {i}'))
        # More than the linguistic model's 16-candidate limit; exact selection
        # should still work, even without a configured model or text adapter.
        assert get(app, subject='Person 17') == 'rule 17'
        assert get(app, subject='Person 18') is None


def test_invalid_inputs_fail_closed(tmp_path):
    with Application(ROOT, journal_path=tmp_path / 'invalid.sqlite', dialogue_owner='alice') as app:
        with pytest.raises(ContractError):
            get(app, world='bad world')
        with pytest.raises(ContractError):
            get(app, subject='')
        with pytest.raises(ContractError):
            current_rule(app, world='blue', subject='Mira', relation='rule', session='bad session')


def test_inconsistent_response_never_releases_another_subject():
    class InconsistentApplication:
        def semantic_fact(self, text, **kwargs):
            return {'world': 'blue', 'status': 'SCOPED_ASSUMPTION',
                    'statement': {'subject': 'Nora', 'relation': 'rule',
                                  'value': 'foreign secret'}}
    with pytest.raises(ContractError) as error:
        get(InconsistentApplication())
    assert 'foreign secret' not in str(error.value)
