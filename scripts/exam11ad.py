"""Read-only panels and private, discarded copies for measuring learning speed."""
import json
import numpy as np
from course11ad import encode, digest, require, lesson
from teaching11ad import phrase
from vibeweights.learning11ac import extend, apply, proposals, ask
from vibeweights.lesson11ab import Reader

BUDGETS = (0, 12, 156, 312, 468)
FINAL = range(52, 60)
TARGET = 103


def choices(state, text, rules, x, old, reply):
    """The host supplies 64 unlabeled offers and no examination material."""
    require(len(x) == len(old) == 64, 'wrong question pool')
    p = extend(x, old, state['paths'])
    prior = Reader(state['reader']).risk(text, p.shape[1])
    before = int(prior.round(12).argmin())
    panel, offers = proposals(x, p, rules)
    risks = np.pad(prior, (0,len(offers)), constant_values=.5)
    pick, ids, _ = ask(panel, risks, reply)
    require(len(set(ids)) == len(ids) == 12 and 0 <= min(ids) <= max(ids) < 64, 'bad questions')
    return before, pick, offers[pick-p.shape[1]] if pick >= p.shape[1] else None, ids


def score(x, original, paths, before, pick, selected):
    p = extend(x, original, paths)
    chosen = p[:,pick] if selected is None else apply(selected, x, p)
    return np.column_stack((p[:,before], chosen)) >= .5


def probe(t, state, task, turn, anchor=False):
    key = f'anchor/{task}' if anchor else f'fresh/{turn}/{task}'
    x,p,y = t.draw(task,272,key+'/ask',True)
    prior,pick,link,_ = choices(state, phrase(t.names[task], 2), t.rules, x[:64], p[:64],
                                lambda ids: y[ids].tolist())
    xx,pp,yy = t.draw(task,32,key+'/test')
    pred = score(np.vstack((xx,x[64:80])), np.vstack((pp,p[64:80])), state['paths'], prior,pick,link)
    errors = int((pred[32:,1] != y[64:80]).sum())
    return pred[:32] == yy[:,None], errors >= 5


def checkpoint(t, state, turn):
    frozen = digest(state)
    groups = dict(old=range(12), related=range(44,48), unfamiliar=range(48,52),
                  previous=range(16,20), revised=range(36,40), noise=[43])
    record = {}
    anchor = []
    for group, ids in groups.items():
        total = [0,0,0,0]
        for k in ids:
            right, flag = probe(t,state,k,turn)
            total[0] += int(right[:,0].sum())
            total[1] += int(right[:,1].sum())
            total[2] += int(flag)
            total[3] += int(flag)*int((~right[:,1]).sum())
            if group == 'old':
                anchor.append(probe(t,state,k,turn,True)[0])
        record[group] = total
    masks = np.vstack(anchor).T
    record.update(anchor=[np.packbits(v).tobytes().hex() for v in masks],
                  paths=len(state['paths']), bytes=len(encode(state).encode()), turn=turn)
    require(digest(state) == frozen, 'measurement feedback')
    return record


def goal(scores):
    require(len(scores) == len(BUDGETS) and all(0 <= n <= 128 for n in scores), 'bad curve')
    passed = [budget for budget,n in zip(BUDGETS,scores) if n >= TARGET]
    return [min(passed) if passed else BUDGETS[-1], int(bool(passed))]


def acquire_task(t, snapshot, task):
    require(task in FINAL, 'not a final task')
    state = json.loads(snapshot)
    text = phrase(t.names[task], 2)
    xx,pp,yy = t.draw(task,128,f'final/{task}/test')
    output, journal = [], []
    for j in range(3):
        x,p,y = t.draw(task,272,f'final/{task}/learn/{j}',True)
        if j == 0:
            pre, pick, link, ids = choices(state, text, t.rules, x[:64], p[:64],
                                            lambda ix: y[ix].tolist())
            output.extend(score(xx,pp,state['paths'],pre,pick,link).T)
        paid = set()
        def reply(indices):
            require(not paid.intersection(indices) and 0 <= min(indices) <= max(indices) < 272,
                    'paid twice or leaked')
            paid.update(indices)
            return y[indices].tolist()
        # At the last position in a fresh six-lesson window, the existing
        # active schedule guarantees exactly one full block.
        e = lesson(state, 'active', t.seed, 6005+6*j, text, x, p, t.rules, reply)
        require(len(paid)==156 and e['block'], 'acquisition budget drift')
        if j == 0:
            require(e['queries']==ids and e['pre']==pre and e['pick']==pick, 'different prefix')
        history = state['paths'][:-1] if e['added'] else state['paths']
        output.append(score(xx,pp,history,e['pre'],e['pick'],e['selected'])[:,1])
        journal.append([e['queries'],e['train'],e['added']])
    # Only the host now opens the fixed test answers.
    hits = (np.asarray(output) == yy[None,:]).sum(axis=1).tolist()
    return dict(hits=hits, goal=goal(hits), questions=digest(journal))


def final_exam(t, state):
    snapshot = encode(state)
    results = [acquire_task(t,snapshot,k) for k in FINAL]
    require(encode(state)==snapshot, 'final copy drift')
    return results

