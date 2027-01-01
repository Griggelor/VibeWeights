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


def _digest(value):
    return (type(value) is str and len(value)==64
            and all(c in '0123456789abcdef' for c in value))


def _winner(scores):
    return scores.index(max(scores))


def _check(state):
    """Check internal consistency only. A log cannot authenticate its own origin."""
    if (type(state)!=dict or set(state)!={'revision','cell','history'}
            or type(state['revision']) is not int or type(state['history']) is not list
            or state['revision']!=len(state['history']) or not valid(state['cell'])
            or (not state['history'] and state['cell'] is not None)):
        raise ValueError('bad revision')
    empty = previous = fingerprint(None)
    for row in state['history']:
        if (type(row) is not dict or set(row)!={'receipt','count','cells','scores','selected','retained'}
                or not _digest(row['receipt'])):
            raise ValueError('bad decision record')
        count,cells,scores,index = (row[k] for k in ('count','cells','scores','selected'))
        if (type(count) is not int or count<1 or type(cells) is not list
                or len(cells)<2 or not all(map(_digest,cells)) or cells[0]!=previous
                or type(scores) is not list or len(scores)!=len(cells)
                or any(type(v) is not int or abs(v)>count for v in scores)
                or type(index) is not int or index!=_winner(scores)
                or row['retained']!=cells[index]):
            raise ValueError('inconsistent decision')
        known = {empty:0}
        for cell,score in zip(cells,scores):
            if known.setdefault(cell,score)!=score:
                raise ValueError('inconsistent cell scores')
        previous = row['retained']
    if previous!=fingerprint(state['cell']):
        raise ValueError('detached from history')


def ask(state,candidates,questions):
    """Record all predictions before the examiner is consulted."""
    _check(state)
    questions = list(questions)
    if any(type(q) not in (tuple,list) for q in questions):
        raise ValueError('expected operand pairs')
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
    if (type(ticket) is not dict or type(ticket.get('cells')) is not list
            or type(ticket.get('questions')) is not list or ticket.get('parent')!=fingerprint(state)
            or receipt!=fingerprint(ticket)
            or receipt!=fingerprint(ask(state,ticket['cells'][1:],ticket['questions']))):
        raise ValueError('stale or changed decision')
    if type(judgments) not in (tuple,list) or len(judgments)!=len(ticket['cells']):
        raise ValueError('missing comparisons')
    scores = []
    reviews = [{} for _ in ticket['questions']]
    for answers,marks in zip(ticket['answers'],judgments):
        if (type(marks) not in (tuple,list) or len(answers)!=len(marks)
                or any(type(m) is not bool for m in marks)):
            raise ValueError('need one binary mark per answer')
        for review,a,m in zip(reviews,answers,marks):
            if (m and a is None) or review.setdefault(a,m)!=m:
                raise ValueError('invalid or contradictory mark')
        scores.append(sum((1 if m else -1) for m,a in zip(marks,answers) if a is not None))
    if any(sum(review.values())>1 for review in reviews):
        raise ValueError('multiple correct values for one question')
    selected = _winner(scores)
    chosen = json.loads(encode(ticket['cells'][selected]))
    record = dict(receipt=receipt,count=len(reviews),cells=list(map(fingerprint,ticket['cells'])),
                  scores=scores,selected=selected,retained=fingerprint(chosen))
    return dict(revision=state['revision']+1,cell=chosen,
                history=json.loads(encode(state['history']))+[record])
