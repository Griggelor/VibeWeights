"""Rebuild each FT classroom from its starts using only stdlib evidence checkers."""
from copy import deepcopy
from fractions import Fraction
from itertools import permutations, product
import json
from pathlib import Path
from random import Random
import runpy

HERE = Path(__file__).resolve().parent
hw = runpy.run_path(str(HERE.parent/'choice11ht/verify_hw.py'))
ia = runpy.run_path(str(HERE/'verify_ia.py'))
raw, digest = hw['raw'], hw['digest']


def optimum(menus, cap):
    pairs = [(sum(p[0] for p in plans), -sum(p[1] for p in plans), plans)
             for plans in product(*menus) if sum(p[1] for p in plans) <= cap]
    best = max(pairs, key=lambda x: x[:2])
    if sum(p[:2] == best[:2] for p in pairs) != 1:
        raise ValueError('unresolved price tie')
    return [menu.index(p) if p[2] else -1 for menu, p in zip(menus, best[2], strict=True)]


def course(index):
    roster = [[2992+4*index+i, 46500+24*index+6*i] for i in range(4)]
    start = Random(f'hb-budget-{1740+index}').randrange(2)
    caps = [4+4*(start ^ (k % 2)) for k in range(3)]
    contract = dict(arm='ia-local', caps=caps, hosts=hw['HOSTS'], policy=digest(raw([hw['HEAD'], hw['GS']])),
                    roster=roster, schema='vw-price-1', probe=[0, 1], withdrawal=4)
    intro = []
    for n, s in roster:
        words = Random(f'gk-gap-{s}').sample(hw['WORDS'], 4)[1:]*2
        intro.append([n, s, [hw['lesson'](s, w, j//3, hw['need'](s, w)) for j, w in enumerate(words)]])

    def one(t, learners, opening, *, probe=False, model=None):
        menus, states = zip(*(hw['terms'](n, s, t, history) for (n, s), (history, _) in
                              zip(roster, learners, strict=True)), strict=True)
        rates = [[(p, v) for v, p, k, _ in menu if k] for menu in menus]
        x = ia['features'](rates, opening) if not t % 2 else None
        value = hw['round_away'](hw['dot'](x, model), 100) if x and model else None
        flex = optimum(menus, opening)
        slots = optimum(menus, opening-1) if probe and t == 0 or value and value > 0 else flex
        receipts = [hw['settle'](roster[j][1], t, states[j], slot, menus[j][slot], *learners[j])
                    for j, slot in enumerate(slots)]
        left = opening-sum(r['charge'][2] for r in receipts)
        return dict(opening=opening, left=left, flex=flex, receipts=receipts), x, value

    def tip(rows):
        current = digest(raw(contract)+b'\n'+raw(intro))
        for row in rows:
            current = digest(current.encode()+raw(row))
        return current

    main = [(r[2].copy(), [None, None]) for r in intro]
    control = deepcopy(main)
    rows = []
    totals = [0, 0]
    model = []
    for t in (0, 1):
        a, x, _ = one(t, main, a['left'] if t else caps[0])
        b, _, _ = one(t, control, b['left'] if t else caps[0], probe=True)
        for i, batch in enumerate((a, b)):
            totals[i] += sum(sum(r['counts']) for r in batch['receipts'])
        if t == 0:
            design = x
        else:
            # A single paired observation has this closed-form ridge solution.
            denom = 320000+sum(v*v for v in design)
            model = [round(Fraction(100000000*v*(totals[1]-totals[0]), denom)) for v in design]
        after = dict(t=t+1, design=design, visible=totals.copy(), model=model, retired=False)
        rows.append(dict(t=t, main=a, probe=b, prediction=None, withdraw=False, after=after))

    def window(t, learners, retire=False):
        policy = [] if retire else model
        result = []
        opening = caps[t//2]
        for k in (t, t+1):
            batch, _, value = one(k, learners, opening, model=policy)
            opening = batch['left']
            after = dict(t=k+1, design=design, visible=totals, model=policy, retired=retire)
            result.append(dict(t=k, main=batch, prediction=value, withdraw=retire and k == 4, after=after))
        return result
    rows += window(2, main)
    alt = window(4, deepcopy(main), True)
    withdrawn = dict(rows=alt, tip=tip(rows+alt))
    rows += window(4, main)
    return dict(index=index, stop=index+1, exits=[71, 72, 0],
                race=dict(entered=[index+2], winners=[0, 1], stale=index+1),
                arrivals=list(permutations(range(4)))[6*index:6*index+6],
                contract=contract, intro=intro, rows=rows, withdrawn=withdrawn, tip=tip(rows),
                reference=digest(raw([intro, rows])))


def verify(data):
    groups = [course(i) for i in range(4)]
    def account(batches):
        receipts = [r for batch in batches for r in batch['receipts']]
        return dict(decisions=len(receipts), paid=sum(b['opening']-b['left'] for b in batches),
                    lessons=sum([0, 1, 2, 0, 1][r['charge'][0]] for r in receipts),
                    imports=sum(r['charge'][3] != -1 for r in receipts),
                    visible=sum(v for r in receipts for v in r['counts']), right=sum(r['right'] for r in receipts))
    rows = [r for g in groups for r in g['rows']]
    early = [r for r in rows if r['t'] in (2, 4)]
    summary = dict(main=account([r['main'] for r in rows]), probe=account([r['probe'] for r in rows if r['t'] < 2]),
                   withdrawn=account([r['main'] for g in groups for r in g['withdrawn']['rows']]),
                   predicted=8, positive=sum(r['prediction'] > 0 for r in early),
                   changed=sum(any(a != b['slot'] for a, b in zip(r['main']['flex'], r['main']['receipts'], strict=True))
                               for r in early))
    if raw(dict(schema='vw-price-1', published=0, groups=groups, summary=summary)) != raw(data):
        raise ValueError('inconsistent IB evidence')
    return summary


if __name__ == '__main__':
    print(verify(json.loads((HERE/'ib.json').read_bytes())))
