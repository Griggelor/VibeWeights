"""PT11LW. Omit whole training schools. Never use LV outcomes to fit a decision."""
from itertools import combinations
import json
from pathlib import Path
import policy
import check_policy
import report

HERE = Path(__file__).resolve().parent


def replay():
    raw = json.loads((HERE/'lv.json').read_bytes())
    rows = report.audit(raw,'lv')
    train, ref = policy.fit(), check_policy.training()
    features = {}
    for r in rows:
        if r['t']==0:
            x = policy.features({k:a['ids'] for k,a in r['arms'].items()})
            if x != check_policy.features(r['arms']):
                raise ArithmeticError('different signature')
            features[r['f'],r['mode']] = x
    for n in range(3):
        for omit in combinations(range(12),n):
            reduced = [g for j,g in enumerate(train) if j not in omit]
            other = [g for j,g in enumerate(ref) if j not in omit]
            decisions = {}
            for key,x in features.items():
                answer = policy.select(reduced,x)
                if answer != check_policy.choose(other,x):
                    raise ArithmeticError('different rule')
                decisions[key] = answer
            view = [dict(r,choice=decisions[r['f'],r['mode']]) for r in rows]
            if not n and view!=rows:
                raise ArithmeticError('different original')
            for rule,price,control in [('learn',1,'calibrated'),('safe',4,'own')]:
                changes = [r for r,v in zip(rows,view,strict=True) if r['t']==0
                           and r['choice'][rule]!=v['choice'][rule]]
                changed = sum(r['arms'][r['choice'][rule]]['head']!=
                              r['arms'][decisions[r['f'],r['mode']][rule]]['head']
                              for r in changes)
                def delta(phase,mode,baseline):
                    return report.metrics(view,mode,rule,phase,price,baseline)['difference']
                margins = [delta(p,'combined',control) for p in ('later','fixed')]
                foreign = [delta(p,'none','own') for p in ('later','fixed')]
                yield dict(omit=[12+j for j in omit],rule=rule,methods=len(changes),
                           heads=changed,vs_control=margins,foreign=foreign)


if __name__ == '__main__':
    print(json.dumps(list(replay()),sort_keys=True,indent=1))
