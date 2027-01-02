"""N18. Use spare independent decisions for alternative explanations."""
from collections import Counter
from itertools import permutations
from pathlib import Path
from random import Random
import json
import sys
import judge
import switches
import study as s
from vibeweights import explore12 as e

ROOT = Path(__file__).resolve().parent


def candidates(rows,veto,bank):
    # The first hypothesis failed its independent checks. Do not copy it.
    return [cell for n,cell in e.rank(rows) if cell!=veto and cell not in bank]


def schedule(rejected,bank,history,mode):
    # The slot is opaque. No task, source, answer key or verification inputs.
    support = Counter(e.digest(m) for rows,veto in history for m in candidates(rows,veto,bank))
    rng = Random(int(mode[6:])) if mode.startswith('random') else None
    offers = []
    for j,(rows,veto) in enumerate(rejected):
        options = candidates(rows,veto,bank)
        if not options:
            continue
        if mode=='overlap':
            cell = max(options,key=lambda m:support[e.digest(m)])
        elif mode=='next':
            cell = options[0]
        elif rng is not None:
            cell = rng.choice(options)
        else:
            raise ValueError('bad mode')
        offers.append((j,cell))
    return offers


def replay(selection=None):
    data = s.read()
    paths = {}
    for a,b in permutations(s.ORDER,2):
        for k in (0,1):
            if selection and selection!=(a,b,k):
                continue
            previous,current = [],[]
            prior,_ = switches.contact(data,a,k,e.Archive(),rejected=previous)
            baseline,events = switches.contact(data,b,1-k,prior,rejected=current)
            initial = 2*sum(status in ('learned','held') for _,status,_ in events)
            for mode in ['none','next','overlap','replicate']+['random'+str(i) for i in range(8)]:
                if selection and mode!='next':
                    continue
                state = s.restore(baseline)
                used = initial
                added = []
                if mode!='none':
                    offers = schedule([r[1:] for r in current],state.bank(),
                                      [r[1:] for r in previous],'next' if mode=='replicate' else mode)
                    for slot,trial in offers:
                        if used+2>28:
                            break
                        if trial in state.bank():
                            continue
                        i,rows,veto = current[slot]
                        checks = judge.checks(i)[6:8] if mode=='replicate' else judge.checks(i)[4:6]
                        token,out = state.begin(b,trial,rows,checks)
                        state = s.restore(state)
                        passed = [judge.answer(i,x)==y for x,y in zip(checks,out,strict=True)]
                        used += 2
                        if state.settle(token,passed):
                            added.append((i,trial))
                if used>28 or state.bank()[:len(baseline.bank())]!=baseline.bank():
                    raise ValueError('bad continuation')
                paths[mode,a,b,k] = (state.bank(),used,added)
    return paths


def run():
    paths = replay()
    outputs = s.fresh([bank for bank,_,_ in paths.values()])
    original = json.loads((ROOT/'switches.json').read_bytes())['full']['pairs']
    report = {}
    for (mode,a,b,k),(bank,used,added) in paths.items():
        name = f'{a}/{b}/{k}'
        first = original[name]
        score = s.score(bank,outputs)
        gain = sorted(set(score['found'])-set(s.OLD)-set(first['first']))
        if mode=='none' and (gain!=first['gain'] or used!=first['checks']):
            raise ValueError('baseline drift')
        bad = [i for i,trial in added if outputs[e.digest(trial)]!=[judge.answer(i,x) for x in judge.exam(i)]]
        report.setdefault(mode,{})[name] = dict(gain=gain,bits=used,added=[i for i,_ in added],
                                                  bad=bad,wrong=score['wrong'],right=score['right'])
    for mode,cases in report.items():
        print(mode,{key:sum(len(v[key]) if isinstance(v[key],list) else v[key] for v in cases.values())
                    for key in ('gain','bits','added','bad','wrong','right')},
                    [cases['gemma/qwen/'+str(k)]['gain'] for k in (0,1)])
    return report


if __name__=='__main__':
    raw = e.encode(run())+b'\n'
    path = ROOT/'retry.json'
    if sys.argv[1:]==['--record']:
        path.write_bytes(raw)
    elif raw!=path.read_bytes():
        raise ValueError('different replay')
