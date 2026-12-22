"""Rebuild historical and fresh lines independently, including the parent world."""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
from lineage11ac import DATA, SEEDS, rebuild, digest, require, encode
from lineage11ae import FRESH, prepare_line
from train11ad import run as train
from diagnose11ae import run as diagnose, ARMS, MODES
from confirm11ae import run as confirm

ARCHIVE = DATA/'block11ae'


def validate(row):
    seed = row['seed']
    historic = seed in SEEDS
    require(historic or seed in FRESH, 'unknown seed')
    proof = row['proof']
    require(proof['core_checked'] == 1024 and proof['private_checked'] == 256, 'incomplete protection')
    arms = ARMS if historic else ('broad',)
    require(set(row['arms']) == set(arms), 'unexpected arms')
    for arm in arms:
        tasks = row['arms'][arm]
        first = 52 if historic else 60
        require([t['task'] for t in tasks] == list(range(first, first+8)), 'task order')
        for t in tasks:
            for m in MODES if historic else ('active', 'wide'):
                r = t[m]
                a, b, c, d, f = r['hits']
                require(b == c and f == b-r['lost']+r['gained'] and 0 <= r['lost'] <= b
                        and 0 <= r['gained'] <= 128-b and r['ceiling'] == max([b]+r['pool'])
                        and d == r['pool'][r['fit']] and f == (r['pool']+[b])[r['choice']]
                        and all(0 <= v <= 128 for v in [a, b]+r['pool']), 'stage mismatch')
                require(len(set(r['queries'])) == len(r['queries']) == 12
                        and len(set(r['train'])) == len(r['train']) == 96
                        and set(r['queries']) <= set(range(64)) and set(r['train']) <= set(range(80, 240)),
                        'budget drift')
                if not historic:
                    z = r['pause']
                    require(z['replay_checked'] == (t['task'] == 60) and
                            all(0 <= v <= 128 for v in (z['direct'], z['immediate'][1], z['later'][1])),
                            'pause drift')
            a, w = t['active'], t['wide']
            require(a['queries'] == w['queries'] and a['train'] == w['train']
                    and a['pool'] == w['pool'][:len(a['pool'])] and
                    w['ceiling'] >= a['ceiling'], 'unpaired extension')
            for audit in [t['audit']] if historic else [a['audit'], w['audit']]:
                for group, r in audit.items():
                    require(r['a'] == r['b']-r['loss']+r['gain'] and r['a'] <= r['n'], 'audit drift')
                    if group in ('rare', 'dependent'):
                        require(r['changed'] == r['missing'] == 0, 'old predictions changed')


def check(row):
    validate(row)
    seed = row['seed']
    group, seeds = ('diag', SEEDS) if seed in SEEDS else ('confirm', FRESH)
    i = seeds.index(seed)
    path = ARCHIVE/f'{group}{i//4}.json'
    if path.exists():
        require(json.loads(path.read_text())[i%4] == row, 'archive drift')
    return seed, digest(row)


def reproduce(seed):
    with TemporaryDirectory() as name:
        folder = Path(name)
        if seed in SEEDS:
            lineage = json.loads(encode(rebuild(seed, folder)))
            ref = json.loads((DATA/'lineage11ac.json').read_text())[SEEDS.index(seed)]
            require(lineage == ref, 'lineage drift')
            train(seed, folder, folder)
            row, _ = diagnose(seed, folder, folder)
        else:
            prepare_line(seed, folder)
            row, _ = confirm(seed, folder)
        return check(row)


if __name__ == '__main__':
    shard = int(sys.argv[1])
    require(0 <= shard < 16, 'invalid shard')
    with ProcessPoolExecutor(4) as pool:
        for seed, seal in pool.map(reproduce, (SEEDS+FRESH)[shard::16]):
            print('PT11AE checked', seed, seal, flush=True)
