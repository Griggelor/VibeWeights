"""Exact, scoped selection of a single currently adopted semantic fact.

This is a convenience boundary over Application.semantic_fact, not a second
store or a claim that the adopted statement is empirically true.
"""
from .abi import ContractError
from .semantic_dialogue import identity


def current_rule(app, *, world: str, subject: str, relation: str,
                 session: str = 'knowledge06') -> str | None:
    """Return the current adopted value for this exact key, or None.

    Identity uses semantic_fact's NFC, whitespace and case normalization. The
    owner is the one configured on app. Exceptions from the underlying store
    propagate; invalid or inconsistent responses never release a value.
    """
    wanted = identity(world, subject, relation)
    result = app.semantic_fact(
        'Exact scoped fact lookup.', action='recall', world=world,
        query={'subject': subject, 'relation': relation}, session=session,
    )
    if not isinstance(result, dict) or result.get('world') != world:
        raise ContractError('invalid scoped fact response')
    status = result.get('status')
    if status == 'UNKNOWN':
        return None
    if status != 'SCOPED_ASSUMPTION':
        raise ContractError('invalid scoped fact response')
    fact = result.get('statement')
    if (type(fact) is not dict or set(fact) != {'subject', 'relation', 'value'}
            or type(fact['value']) is not str):
        raise ContractError('invalid scoped fact response')
    if identity(world, fact['subject'], fact['relation']) != wanted:
        raise ContractError('invalid scoped fact response')
    return fact['value']
