"""Summarise the two archived PT11JG reports, without images or project imports."""
from hashlib import sha256
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
PINS = {
    'jg.json': '951a65323bc37d1ede771cd0378c5ba87447ed1cb2254a27f64fbd8dd7559860',
    'jg_mnist.json': '293055a701455403878d8d92a638e23a38a1c5da72eef2d86e18db8689d78b6e',
}


def paired(a, b):
    changes = [left-right for left, right in zip(a, b, strict=True)]
    return dict(delta=sum(changes), wins=sum(v > 0 for v in changes),
                ties=changes.count(0), losses=sum(v < 0 for v in changes))


def summarize(raw, pin):
    if sha256(raw).hexdigest() != pin:
        raise ValueError('unexpected JG archive')
    data = json.loads(raw)
    schools = data['schools']
    result = dict(answers=len(schools)*data['size'], local_bytes=schools[0]['after']['bytes'],
                  mistakes=sum(n for s in schools for k, row in enumerate(s['confusion'])
                               for j, n in enumerate(row) if k != j))
    for stage in ['before', 'after']:
        result[stage] = sum(s[stage]['hit'] for s in schools)
    for name in schools[0]['arms']:
        models = [s['arms'][name] for s in schools]
        arm = result[name] = dict(unseen=sum(m['unseen'] for m in models),
                                  agreement=list(map(sum, zip(*(m['agreement'] for m in models)))),
                                  request=models[0]['request'], offer=models[0]['offer'])
        for mode in ('clean', 'near', 'copy', 'naive'):
            entries = [m['conditions'][mode] for m in models]
            group = arm[mode] = {stage: sum(e[stage]['hit'] for e in entries)
                                 for stage in ('before', 'after', 'group', 'single', 'none')}
            group.update(transfer=entries[0]['transfer'], deployed=entries[0]['after']['bytes'],
                         distinct=sum(e['distinct'] for e in entries),
                         late_hit=sum(e['late_hit'] for e in entries))
            final = [e['after'] for e in entries]
            for key in ('gain', 'loss', 'outside', 'missed', 'failed', 'routes',
                        'tied', 'votes', 'repeated'):
                group[key] = sum(f[key] for f in final)
            group['errors'] = list(map(sum, zip(*(f['errors'] for f in final), strict=True)))
            hits = [f['hit'] for f in final]
            def series(arm_name):
                return [s['arms'][arm_name]['conditions'][mode]['after']['hit'] for s in schools]
            group['learn3_vs_arm'] = paired(series('learn3'), hits)
            group['arm_vs_fixed2'] = paired(hits, series('fixed2'))
            group['arm_vs_local'] = paired(hits, [s['after']['hit'] for s in schools])
            if any(e['none'] != s['after'] or e['after']['hit'] !=
                   s['after']['hit'] + e['after']['gain'] - e['after']['loss']
                   for e, s in zip(entries, schools, strict=True)):
                raise ArithmeticError('withdrawal or correction balance')
        if any(m['conditions']['clean'][t] != m['conditions']['copy'][t]
               for m in models for t in ('before', 'after', 'group', 'none')):
            raise ArithmeticError('copy bias')
    return result


if __name__ == '__main__':
    print(json.dumps({key: summarize((HERE/key).read_bytes(), pin) for key, pin in PINS.items()},
                     sort_keys=True, indent=2))
