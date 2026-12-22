"""Audit one reproducible record per line, independent of host timing."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
from lineage11ac import DATA, SEEDS, rebuild, encode, digest, require
from train11ad import ARMS, COUNT, STEP, run as train
from trial_long11ad import run as score
from exam11ad import goal


def validate(row):
    seed = row['seed']
    reference = json.loads((DATA/'learning11ac.json').read_text())['rows'][SEEDS.index(seed)]
    p = row['proof']
    require(row['origin'] == reference['arms']['active']['seal'] and
            p['parent'] == reference['proof']['parent'] and p['core_checked']==1024 and
            p['private_checked']==256 and p['core']==reference['proof']['core']
            and p['private']==reference['proof']['private'], 'not the original learner')
    require(set(row['arms']) == set(ARMS)|{'start'}, 'missing control')
    for arm,a in row['arms'].items():
        require(len(a['final']) == 8, 'incomplete final exam')
        for result in a['final']:
            require(result['goal']==goal(result['hits']), 'wrong cost')
        turns = [0] if arm=='start' else list(range(STEP, COUNT+1, STEP))
        require([v['turn'] for v in a['curve']]==turns, 'missing checkpoint')
        for v in a['curve']:
            require(len(v['anchor']) == 2 and all(len(bytes.fromhex(m))==48 for m in v['anchor']),
                    'wrong anchor budget')
            for g,n in [('old',12),('related',4),('unfamiliar',4),('previous',4),('revised',4),('noise',1)]:
                pre, post, flags, withheld = v[g]
                require(0 <= pre <= 32*n and 0 <= post <= 32*n and 0 <= flags <= n
                        and 0 <= withheld <= min(32*flags, 32*n-post), 'checkpoint score')
        if arm=='start':
            continue
        require(len(set(row['snapshots'][arm]))==16 and a['blocks']==256
                and a['proof']['restart'] and a['proof']['withdrawal']
                and 1440 <= a['proof']['removed'] < 1488, 'missing growth proof')
        prior = row['arms']['start']['curve'][0]['paths']
        for c in a['curve']:
            require(c['paths'] >= prior, 'lost path')
            prior = c['paths']
        require(sum(a['kinds'].values()) == prior-row['arms']['start']['curve'][0]['paths'],
                'wrong number of additions')
        d = a['dream']
        panels = d['panels']
        require([e['path'] for e in panels['birth']] == d['pair'] and len(set(d['pair']))==2 and
                [e['path'] for e in panels['downstream']] == d['exposure']['downstream_paths']
                and len(panels['language'])==40, 'missing dream check')
        for category, items in panels.items():
            for e in items:
                require(e['n'] == (64 if category=='birth' else 32) and 0 <= e['lost'] <= e['original']
                        <= e['n'] and 0 <= e['gained'] <= e['n']-e['original']
                        and e['original']-e['lost']+e['gained']==e['merged'] and
                        e['changed']==e['lost']+e['gained'], 'incorrect loss accounting')


def fingerprint(row):
    # The correlation is the only non-discrete measured value.
    copy = json.loads(encode(row))
    for arm in ARMS:
        d = copy['arms'][arm]['dream']
        d['correlation'] = round(d['correlation'], 9)
    return digest(copy)


def check(row):
    validate(row)
    i = SEEDS.index(row['seed'])
    ref = DATA/'long11ad'/f'group{i//4}.json'
    if ref.exists():
        target = json.loads(ref.read_text())[i%4]
        require(fingerprint(row)==fingerprint(target), 'archived record drift')
    return row['seed'],fingerprint(row)


def reproduce(seed):
    with TemporaryDirectory() as name:
        folder = Path(name)
        lineage = json.loads(encode(rebuild(seed, folder)))
        ref = json.loads((DATA/'lineage11ac.json').read_text())[SEEDS.index(seed)]
        require(lineage == ref, 'lineage drift')
        train(seed, folder, folder)
        row, _ = score(seed, folder, folder)
        return check(row)


if __name__ == '__main__':
    if sys.argv[1] == '--shard':
        shard = int(sys.argv[2])
        require(0 <= shard < 8, 'invalid shard')
        with ProcessPoolExecutor(4) as pool:
            for seed, fingerprint_value in pool.map(reproduce, SEEDS[shard::8]):
                print('PT11AD checked', seed, fingerprint_value, flush=True)
    else:
        folder = Path(sys.argv[1])
        for seed in SEEDS:
            row = json.loads((folder/str(seed)/'result.json').read_text())
            require(row['seed']==seed, 'reordered records')
            print('PT11AD checked', *check(row))

