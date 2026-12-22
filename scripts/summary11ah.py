"""Descriptive totals. These are repeated measurements on shared scenes."""
import json
from pathlib import Path

DATA = Path(__file__).resolve().parents[1]/'docs/evidence/pt11/video11ah'


def load(name):
    return json.loads((DATA/(name+'.json')).read_text())


def total(rows):
    return {key:sum(r[key] for r in rows) for key in rows[0]}


def summary():
    rows = [load(f'course{k}') for k in [16521,16522,17521,17522]]
    applications = {channel:total([r['application'][channel] for r in rows])
                    for channel in rows[0]['application']}
    curves = [[block[0][0],sum(a[1] for a in block),sum(a[2] for a in block)]
              for block in zip(*(r['curve'] for r in rows))]
    decisions = sum(r['help']['total'] for r in rows)
    arms = {}
    for method in rows[0]['help']['arms']:
        chosen = [r['help']['arms'][method] for r in rows]
        fields = ['hits','wrong','gains','losses']
        data = total([{k:r[k] for k in fields} for r in chosen])
        counts = list(map(sum, zip(*(r['actions'] for r in chosen))))
        value = (data['hits']-data['wrong']-.08*sum(counts[1:4]))/decisions
        arms[method] = dict(data, actions=counts, utility=round(value,6))
    return dict(curve=curves, applications=applications, decisions=decisions, help=arms,
                route=rows[0]['method'], text=sum(r['text'] for r in rows),
                unchanged=sum(r['unchanged'] for r in rows),
                conflict=sum(r['conflicting_views'] for r in rows),
                unsafe=sum(r['conflict_answers'] for r in rows))


if __name__ == '__main__':
    print(json.dumps(summary(), indent=2, sort_keys=True))
