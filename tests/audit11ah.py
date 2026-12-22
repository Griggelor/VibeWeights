"""Cross-check raw outcomes rather than trusting textual summaries."""
from pathlib import Path
import json
import sys
import subprocess

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT/'docs/evidence/pt11/video11ah'
SEEDS = [16521,16522,16523,16524,17521,17522,17523,17524]


def load(key):
    return json.loads((DATA/(key+'.json')).read_text())


def switches():
    records = [load(f'switch{s}') for s in SEEDS]
    out = {}
    for r in records:
        proof = r['proof']
        assert proof['core_checked'] == 1024 and proof['private_checked'] == 256
    for g,n in [('stable',8),('revised',4)]:
        rows = [r['groups'][g] for r in records]
        for r in rows:
            assert r['tasks'] == n and r['paid_per_arm'] == 96*n and r['applications'] == 128*n
            for arm in ['protected','active','guard']:
                assert r[arm+'_switches']+r[arm+'_returns'] == r[arm+'_proposals'] <= n
                for other in ['fixed','open']:
                    pair = r['paired'][arm+'_'+other]
                    assert r['hits'][arm]-r['hits'][other] == pair['gains']-pair['losses']
        out[g] = dict(hits={k:sum(r['hits'][k] for r in rows) for k in rows[0]['hits']},
                      totals={k:sum(r[k] for r in rows) for k in rows[0] if k not in ('hits','paired')},
                      pairs={k:{m:sum(r['paired'][k][m] for r in rows) for m in ['gains','losses']}
                             for k in rows[0]['paired']})
    return out


def audit():
    assert switches() == load('switches')
    for key, program in [('diagram',['diagram11ah.py','--measure'])]+[
            (m,['region11ah.py','--mode',m]) for m in ['history-quarter','history-15deg','new']]:
        assert json.loads(subprocess.check_output([sys.executable,ROOT/'scripts'/program[0],*program[1:]])) == load(key)
    views = load('views')
    for name,value in views['counts'].items():
        assert value == sum(r[name] for r in views['by_actor'])
    video = load('video')
    panel = video['panels']['normal']
    assert panel['n'] == video['counts']['test']['n'] == sum(map(sum,panel['confusion']))
    assert sum(row[i] for i,row in enumerate(panel['confusion'])) == panel['correct']
    assert sum(r[0] for r in panel['people'].values()) == panel['correct']
    for seed in SEEDS[:2]+SEEDS[4:6]:
        row = load(f'course{seed}')
        assert row['protection'] == load(f'switch{seed}')['proof']
        assert row['seed'] == seed and row['restart'] and row['withdrawal'] and row['text'] == 8704
        assert row['steps'] == 960 and [r[0] for r in row['curve']] == [1,5,10,20,30,40]
        assert row['unchanged'] == 40*80+39*load('material')['sizes']['test']
        assert row['conflict_answers'] == 0
        assert row['method']['chosen'] == row['method']['total'] and row['method']['exact'] == 0
        for counts in row['application'].values():
            assert counts['missing'] == 0 and counts['oracle'] == counts['total']
            assert counts['correct']+counts['wrong_branch'] == counts['total']
        q = row['help']
        for name,r in q['arms'].items():
            assert sum(r['actions']) == q['total']
            assert r['hits']+r['wrong']+r['actions'][4] == q['total']
            assert r['hits'] == q['arms']['direct']['hits']+r['gains']-r['losses']
            assert round((r['hits']-r['wrong']-.08*sum(r['actions'][1:4]))/q['total'],6) == r['utility']
    sys.path.insert(0,str(ROOT/'scripts'))
    from summary11ah import summary
    assert summary() == load('summary')
    assert load('commands')['total'] == load('material')['sizes']['test']
    print('PT11AH archive checks passed')


if __name__ == '__main__':
    if '--summary' in sys.argv:
        print(json.dumps(switches(), sort_keys=True, indent=2))
    else:
        audit()
