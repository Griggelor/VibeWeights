"""Independently rebuild PT11AE controls and new continuous PT11AF lines."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
from lineage11ae import FRESH as OLD, prepare_line as old_course
from diagnose11af import run as diagnose, DATA
from lineage11af import FRESH, prepare_line, digest, require
from teach11af import train, TURNS
from trial_recall11af import run as evaluate
from exam11af import TARGETS, STRATEGIES

ARCHIVE = DATA/'recall11af'


def check(row):
    seed = row['seed']
    historic = seed in OLD
    group, seeds = ('diag', OLD) if historic else ('course', FRESH)
    i = seeds.index(seed)
    proof = row['proof']
    require(proof['core_checked'] == 1024 and proof['private_checked'] == 256, 'incomplete defense')
    if historic:
        require([r['task'] for r in row['tasks']] == list(range(60, 68)), 'missing original')
        for r in row['tasks']:
            for m in ('active', 'wide'):
                t = r[m]
                require(not t['admitted'] or t['route'] == t['n'], 'admission drift')
                for e in ('now', 'end'):
                    require(0 <= t[e]['hits'] <= 128 and (t[e]['rank'] is None) == (t['route'] is None),
                            'wrong rank')
    else:
        require(row['answers'] == 8*156+28*TURNS[-1]+128*(TURNS[-1]//6)
                and row['replay']['restart'] and row['replay']['removed'] in TARGETS
                and len(set(row['seals'])) == len(TURNS), 'incomplete replay')
        require([z['turn'] for z in row['curve']] == [-1, *TURNS], 'incomplete curriculum')
        width = 0
        for z in row['curve']:
            require(z['width'] >= width and [r['task'] for r in z['tasks']] == list(TARGETS), 'lost path')
            width = z['width']
            for r in [*z['tasks'], *z['groups'].values()]:
                a, b = r['against_base']
                require(r['hits']['base']-a+b == r['hits']['full'], 'pair mismatch')
            for r in z['tasks']:
                require(r['cost'] == (0 if z['turn'] == -1 else 48)
                        and all(0 <= v < width for v in r['selected'].values())
                        and all(0 <= v <= 128 for v in r['hits'].values()), 'invalid route evidence')
            if z['turn'] in (96, TURNS[-1]):
                for v in row['safety'][str(z['turn'])].values():
                    require(v['missing'] == v['changed'] == v['loss'] == v['gain'] == 0,
                            'protected route changed')
                for q in [z['noise']]+[r[mode] for r in z['tasks'] for mode in ('ask', 'clear')]:
                    require(set(q) == set(STRATEGIES), 'missing question arm')
                    for route, hits, flag, ids in q.values():
                        require(0 <= route < width and 0 <= hits <= 128 and isinstance(flag, bool)
                                and len(set(ids)) == len(ids) == 4 and 0 <= min(ids) <= max(ids) < 64,
                                'query budget drift')
        require(all(0 <= n <= 1024 for n in z['bridge'].values()), 'RGB score')
    path = ARCHIVE/f'{group}{i//4}.json'
    if path.exists():
        require(json.loads(path.read_text())[i%4] == row, 'archive drift')
    return seed, digest(row)


def reproduce(seed):
    with TemporaryDirectory() as name:
        folder = Path(name)
        if seed in OLD:
            old_course(seed, folder)
            row, _ = diagnose(seed, folder)
        else:
            prepare_line(seed, folder)
            train(seed, folder)
            row, _ = evaluate(seed, folder)
        return check(row)


if __name__ == '__main__':
    shard = int(sys.argv[1])
    require(0 <= shard < 16, 'wrong shard')
    with ProcessPoolExecutor(4) as pool:
        for seed, seal in pool.map(reproduce, (OLD+FRESH)[shard::16]):
            print('PT11AF checked', seed, seal, flush=True)
