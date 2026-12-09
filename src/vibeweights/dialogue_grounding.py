"""Opt-in literal entity grounding for the bounded numeric dialogue domain.

Aliases only encode occurrence order, never temporal order. The language model
still proposes direction or abstention. Unsupported literal profiles fail
closed; no host semantic repair, default v2 behavior unchanged.
"""
import re
from .abi import ContractError

PROFILE='dialogue-relation-extraction-v3-literal-alias'
DIRECT_PROFILE='dialogue-relation-extraction-v4-literal-guard'
# Digits embedded in identifiers, decimals, signed values or mixed numeral
# forms are outside this deliberately narrow numeric profile.
NUMERAL=re.compile(r'\d+')
LITERAL=re.compile(r'(?<![\w+\-.,])(?:[1-9]|[1-5][0-9]|6[0-4])(?!\w|[.,][0-9])')


def ground(excerpts):
    if type(excerpts) is not list or not 1<=len(excerpts)<=4:
        raise ContractError('literal grounding excerpt bounds')
    ids=[];normalized=[]
    for excerpt in excerpts:
        if type(excerpt) is not dict or set(excerpt) not in ({'actor','text'},{'id','actor','text'}) or type(excerpt['text']) is not str:
            raise ContractError('literal grounding excerpt shape')
        text=excerpt['text']
        if not 0<len(text)<=4096:
            raise ContractError('literal grounding text bounds')
        matches=list(LITERAL.finditer(text))
        if [m.span() for m in matches]!=[m.span() for m in NUMERAL.finditer(text)]:
            raise ContractError('unsupported literal entity format')
        def alias(m):
            value=int(m.group())
            if value not in ids:ids.append(value)
            return str(ids.index(value)+1)
        normalized.append({**excerpt,'text':LITERAL.sub(alias,text)})
    if len(ids) not in (2,3):
        raise ContractError('literal grounding requires two or three distinct entity IDs')
    return normalized,tuple(ids)


def restore(proposal,ids):
    if proposal is None:return None
    if type(proposal) is not tuple or len(proposal)!=2 or any(type(i) is not int or not 1<=i<=len(ids) for i in proposal) or proposal[0]==proposal[1]:
        raise ContractError('teacher proposed entity outside literal alias set')
    return tuple(ids[i-1] for i in proposal)


def guard(proposal,ids):
    """Validate identities only; retain the exact proposed direction."""
    if proposal is None:return None
    if type(proposal) is not tuple or len(proposal)!=2 or any(type(i) is not int or i not in ids for i in proposal) or proposal[0]==proposal[1]:
        raise ContractError('teacher proposed entity outside literal source set')
    return proposal
