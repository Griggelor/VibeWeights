"""Portable inference and delayed selection for two distinct kinds of learned digit cell."""
from hashlib import sha256
import json

from . import discover12


def encode(value):
    return json.dumps(value,sort_keys=True,allow_nan=False,separators=(',',':')).encode('ascii')


def fingerprint(value):
    return sha256(encode(value)).hexdigest()


def valid(cell):
    if cell is None:
        return True
    if type(cell) is not dict:
        return False
    if set(cell)=={'linear'}:
        w = cell['linear']
        return type(w) is list and len(w)==4 and all(type(x) is int for x in w)
    return (set(cell)=={'matches','examples','runner_up','program'}
            and discover12.solve(cell,'0','0') is not None)


def predict(cell,a,b):
    if not valid(cell) or cell is None or not all(map(discover12._canonical,(a,b))):
        return None
    if 'linear' not in cell:
        return discover12.solve(cell,a,b)
    bias,l,r,gain = cell['linear']
    width = max(len(a),len(b))
    result = []
    state = 0
    for x,y in zip(a.zfill(width)[::-1],b.zfill(width)[::-1]):
        signal = bias+l*int(x)+r*int(y)+gain*state
        if signal<0:
            return None
        state,digit = divmod(signal,10)
        result.append(str(digit))
    return (str(state)+''.join(reversed(result))).lstrip('0') or '0'


def start():
    return dict(revision=0,cell=None,history=[])


def _check(state):
    if (type(state)!=dict or set(state)!={'revision','cell','history'}
            or type(state['revision']) is not int or type(state['history']) is not list
            or state['revision']!=len(state['history']) or not valid(state['cell'])
            or (not state['history'] and state['cell'] is not None)):
        raise ValueError('bad revision')
    if state['history'] and state['history'][-1]['retained']!=fingerprint(state['cell']):
        raise ValueError('detached from history')


def ask(state,candidates,questions):
    """Record all predictions before the examiner is consulted."""
    _check(state)
    questions = [list(q) for q in questions]
    if (not questions or any(len(q)!=2 or not all(map(discover12._canonical,q)) for q in questions)
            or len(set(map(tuple,questions)))!=len(questions)):
        raise ValueError('invalid review')
    cells = [state['cell'],*candidates]
    if len(cells)<2 or not all(map(valid,cells)):
        raise ValueError('invalid proposal')
    # Copy to freeze the compared models across delayed feedback and JSON restart.
    return json.loads(encode(dict(parent=fingerprint(state),questions=questions,cells=cells,
                     answers=[[predict(cell,*q) for q in questions] for cell in cells])))


def settle(state,ticket,receipt,judgments):
    """Keep earlier cell on a tie. Give abstentions zero and errors minus one."""
    _check(state)
    if (receipt!=fingerprint(ticket) or ticket['parent']!=fingerprint(state)
            or ticket!=ask(state,ticket['cells'][1:],ticket['questions'])):
        raise ValueError('stale or changed decision')
    if len(judgments)!=len(ticket['cells']):
        raise ValueError('missing comparisons')
    scores = []
    for answers,marks in zip(ticket['answers'],judgments):
        if len(answers)!=len(marks) or any(type(m) is not bool for m in marks):
            raise ValueError('need one binary mark per answer')
        if any(m and a is None for m,a in zip(marks,answers)):
            raise ValueError('credited empty answer')
        scores.append(sum((1 if m else -1) for m,a in zip(marks,answers) if a is not None))
    selected = scores.index(max(scores))
    chosen = json.loads(encode(ticket['cells'][selected]))
    record = dict(receipt=receipt,scores=scores,selected=selected,retained=fingerprint(chosen))
    return dict(revision=state['revision']+1,cell=chosen,history=state['history']+[record])
