"""Aggregate completed records only. Costs are capped, never-successes stay visible."""
from collections import Counter
import json
from pathlib import Path
import sys
from lineage11ac import DATA, SEEDS, GROUPS, compare, encode, require
from exam11ad import BUDGETS, TARGET

ARMS = ('start','repeat','broad')


def read_records(folder=None):
    if folder is not None:
        return [json.loads((folder/str(k)/'result.json').read_text()) for k in SEEDS]
    return [r for i in range(8) for r in json.loads((DATA/'long11ad'/f'group{i}.json').read_text())]


def outcome(row, arm, where=slice(None)):
    final = row['arms'][arm]['final'][where]
    costs = [v['goal'][0] for v in final]
    return dict(cost=sum(costs), reached=sum(v['goal'][1] for v in final),
                hits=[sum(v['hits'][j] for v in final) for j in range(len(BUDGETS))],
                stable=sum(all(n>=TARGET for n in v['hits'][BUDGETS.index(v['goal'][0]):])
                           for v in final if v['goal'][1]),
                at_end=sum(v['hits'][-1]>=TARGET for v in final))


def endpoint(rows):
    results = {}
    for family, where in [('all',slice(None)),('composition',slice(4)),('other',slice(4,8))]:
        family_results = {}
        for arm in ARMS:
            records = [outcome(r,arm,where) for r in rows]
            reached = [sum(v['reached'] for v in records[:16]),sum(v['reached'] for v in records[16:])]
            entries = [v for r in rows for v in r['arms'][arm]['final'][where]]
            family_results[arm] = dict(
                cost=sum(v['cost'] for v in records), reached=reached,
                hits=[sum(v['hits'][i] for v in records) for i in range(5)],
                stable=sum(v['stable'] for v in records), at_end=sum(v['at_end'] for v in records),
                first=[sum(v['goal']==[b,1] for v in entries) for b in BUDGETS])
        for control in ('repeat','start'):
            advantage = compare(rows,lambda r:outcome(r,control,where)['cost']-outcome(r,'broad',where)['cost'])
            hits = [compare(rows,lambda r:outcome(r,'broad',where)['hits'][i]-
                            outcome(r,control,where)['hits'][i]) for i in range(5)]
            passed = all(d['passed'] and n>=m for d,n,m in zip(advantage,
                         family_results['broad']['reached'],family_results[control]['reached']))
            family_results['vs_'+control] = dict(advantage=advantage,hits=hits,passed=passed)
        results[family] = family_results
    return results


def checkpoint(r, arm, index):
    return r['arms'][arm]['curve'][index-1] if index else r['arms']['start']['curve'][0]


def trajectory(rows, arm):
    records=[]
    for j in range(17):
        current = [checkpoint(r,arm,j) for r in rows]
        row = dict(turn=j*96, paths=sum(c['paths'] for c in current), bytes=sum(c['bytes'] for c in current))
        for g in ('old','related','unfamiliar','noise','previous','revised'):
            row[g] = [sum(c[g][i] for c in current) for i in range(4)]
        row['retention'] = []
        for i in range(2):
            masks = [(int(checkpoint(r,arm,0)['anchor'][i],16),int(c['anchor'][i],16))
                     for r,c in zip(rows,current)]
            rec = dict(hits=sum(b.bit_count() for a,b in masks),
                       lost=sum((a & ~b).bit_count() for a,b in masks),
                       gained=sum((b & ~a).bit_count() for a,b in masks))
            require(rec['hits']+rec['lost']-rec['gained']==sum(a.bit_count() for a,b in masks),'accounting')
            row['retention'].append(rec)
        records.append(row)
    return records


def diagnostics(rows, arm):
    runs=[r['arms'][arm] for r in rows]
    panels={}
    for g in ('birth','downstream','language'):
        entries = [e for v in runs for e in v['dream']['panels'][g]]
        panels[g] = {k:sum(e[k] for e in entries) for k in ('n','original','merged','lost','gained')}
    def lost(v,g):
        return sum(e['lost'] for e in v['dream']['panels'][g])
    return dict(panels=panels,
                silent_damage=sum(lost(v,'language')==0 and lost(v,'birth')>0 for v in runs),
                exposed=sum(v['dream']['exposure']['language_choices'] for v in runs),
                zero_loss=sum(not any(lost(v,g) for g in panels) for v in runs),
                kinds=dict(sum((Counter(v['kinds'])for v in runs), Counter())),
                reuse=sum(v['reuse'] for v in runs), archive=sum(v['archive_bytes'] for v in runs),
                corrections=sum(v['proof']['changed']for v in runs),
                changed=sum(v['proof']['state_changed']for v in runs),
                removed_additions=sum(v['proof']['added']for v in runs))


def aggregate(rows):
    require([r['seed'] for r in rows]==SEEDS,'incomplete lines')
    return dict(end=endpoint(rows), course={a:trajectory(rows,a) for a in ARMS[1:]},
                diagnostics={a:diagnostics(rows,a) for a in ARMS[1:]})


if __name__ == '__main__':
    data = read_records(Path(sys.argv[1]) if len(sys.argv)>1 else None)
    print(encode(aggregate(data)))

