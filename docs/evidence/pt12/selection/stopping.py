"""Simulate nested budgets without seeing the test outcomes until stopping."""
import json
from pathlib import Path
from collections import defaultdict, Counter


def main():
    rows = json.loads((Path(__file__).resolve().parents[1]/'guard'/'budget.json').read_bytes())
    grouped = defaultdict(dict)
    for item in rows:
        key = item['op'], item['arm'], item['host'], item['seed']
        if item['size'] in grouped[key]:
            raise ValueError('duplicate trajectory')
        grouped[key][item['size']] = item
    for op in 'AB':
        for arm in ('fixed','active','focused'):
            sets = [v for k,v in grouped.items() if k[:2]==(op,arm)]
            if len(sets)!=15 or any(sorted(v)!=[8,16,32,96] for v in sets):
                raise ValueError('missing budgets')
            totals = Counter()
            selected = []
            for group in sets:
                for size in (8,16,32,96):
                    row = group[size]
                    totals['questions'] += row['questions']
                    totals['checks'] += row['checks']
                    totals['compared'] += row['compared']
                    if row['status']=='accepted':
                        selected.append(row)
                        break
                    if row['status']!='ambiguous':
                        raise ValueError('no reuse after exposed controls')
                totals['host'] += size
                totals['end_'+str(size)] += 1
            totals['correct'] = sum(r['right']==192 for r in selected)
            totals['errors'] = len(selected)-totals['correct']
            print(op,arm,json.dumps(totals,sort_keys=True))


if __name__=='__main__':
    main()
