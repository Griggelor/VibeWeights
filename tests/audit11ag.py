"""Cross-check archived counts, source isolation gates and deterministic RGB panels."""
from pathlib import Path
import sys
import json
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
from retention11ag import OUT, SEEDS, reference
import graphs11ag
import events11ag
import transfer11ag


def load(key):
    return json.loads((OUT/(key+'.json')).read_text())


def aggregate(rows):
    results = {}
    for family in rows[0]['results']:
        results[family] = {m:sum(r['results'][family][m] for r in rows)
                           for m in ['base', 'latest', 'checks', 'full']}
    for r in rows:
        assert r['protection'] == reference(r['seed'])['proof']
        assert r['restart'] and r['withdrawal'] and r['text'] == 68*128
        for g in ['rare', 'dependent']:
            assert r['routes'][g]['changed'] == r['routes'][g]['missing'] == 0
    discovery = {}
    for g, tasks in [('targets', range(68, 76)), ('revised', range(36, 40))]:
        for r in rows:
            assert [v['task'] for v in r[g]] == list(tasks)
        items = [v for r in rows for v in r[g]]
        for v in items:
            assert v['paid'] == 48 and v['fixed']+v['gains']-v['losses'] == v['open']
            assert 0 <= v['routes'][0] < v['width'] <= v['final']
            assert (v['routes'][1] >= v['width']) == v['later']
        discovery[g] = {k:sum(v[k] for v in items) for k in ('fixed', 'open', 'gains', 'losses', 'later', 'paid')}
        discovery[g]['total'] = len(items)*128
        discovery[g]['delta_by_seed'] = [sum(v['open']-v['fixed'] for v in r[g]) for r in rows]
    return dict(text=sum(r['text'] for r in rows), results=results, discovery=discovery,
                retention={g:sum(r['routes'][g]['n'] for r in rows) for g in ('rare','dependent')})


def main():
    rows = [load(f'line{s}') for s in SEEDS]
    assert [r['seed'] for r in rows] == SEEDS
    result = aggregate(rows)
    if '--summary' in sys.argv:
        print(json.dumps(result, sort_keys=True, indent=2))
        return
    assert result == load('summary')
    assert load('events') == events11ag.run()
    assert load('legacy') == graphs11ag.run_original()
    assert load('graphs') == graphs11ag.run()
    assert load('transfer') == transfer11ag.run()
    photo = load('photos')
    assert photo['passed'] and photo['withdraw_exact']
    assert photo['correct'] == sum(photo['per_class'])
    assert photo['correct'] >= photo['total']*.7 and photo['correct']-photo['raster'] >= .1*photo['total']
    paired = photo['paired']
    assert paired['together']-max(paired['language'], paired['image']) >= .1*paired['questions']
    for row in paired['policies'].values():
        assert sum(row['actions']) == paired['trials']
        assert row['correct'] == paired['policies']['none']['correct']+row['gains']-row['losses']
        assert round((row['correct']-.08*sum(row['actions'][1:]))/paired['trials'], 6) == row['utility']
    print('Archived line counts, photo accounting and regenerated graph and temporal panels match.')


if __name__ == '__main__':
    main()
