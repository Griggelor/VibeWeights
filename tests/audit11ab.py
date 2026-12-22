"""Cross-check stored outcomes and reproduce either all files or a CI shard."""
from concurrent.futures import ProcessPoolExecutor
from importlib import import_module
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from audit11q import ROOT, match, read

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
from lineage11ab import SEEDS, rebuild, require, encode

TRIALS = ('joint', 'pack', 'compete', 'scope', 'switch', 'resolve', 'transfer')


def verify_course(row, storage):
    schedule = row['schedule']
    require(len(schedule) == 144 and schedule[:8] == ['floor','mirror']*4
            and schedule[-8:] == ['mirror','floor']*4 and len(set(schedule[8:-8])) == 10
            and set(schedule[:8]).isdisjoint(schedule[8:-8]), 'wrong gap')
    require(row['proof']['blind'] and 0 <= row['proof']['changed_questions'] < 144, 'hidden exam')
    for arm, result in row['arms'].items():
        events = result['search']
        require([v['j'] for v in events] == [*range(8,18),*range(30,136,16)], 'training budget')
        n, size, capacity = 2, 0, []
        for j in range(144):
            for e in events:
                if e['j'] != j:
                    continue
                require(e['tried'] == 29 and e['kind'] in e['hits'] and
                        all(0 <= i < n for i in e['inputs']), 'future input')
                if arm == 'single_cut':
                    require(None in e['bounds'][1:], 'unfair interval')
                if e['added']:
                    n += 1
                    size += e['bytes']
            capacity.append(n)
        require(size == result['weight_bytes'], 'parameter bytes')
        strategy = result['strategies']['dream']
        log = strategy['events']
        require(len(log) == 144, 'missing lecture')
        for k, event in enumerate(log):
            j, pre, pick, error, early, hits, transfer, raw, best, ids = event
            require(k == j and all(0 <= i < capacity[k] for i in (pre, pick, error))
                    and 0 <= min(early,hits,raw) <= max(early,hits,raw) <= best <= 32
                    and 0 <= transfer <= 32 and len(ids) == len(set(ids)) == 4
                    and min(ids) >= 4 and max(ids) < 68, 'application or query')
        for key, i in [('pre',4),('hits',5),('transfer',6),('brier',7),('best',8)]:
            require(sum(e[i] for e in log) == strategy[key], 'totals')
        require(sum(e[5] for e in log[136:138]) == strategy['delayed'] and
                strategy['optimal'] == sum(e[5] == e[8] for e in log), 'return or selection')
    full = row['arms']['open']
    require(storage['reader'] == full['strategies']['dream']['reader'] and
            storage['weights'] == full['weights'] and storage['full_bytes'] == full['weight_bytes']
            and storage['proof']['cold'], 'different repertoire')
    require(storage['descriptions'] == 24 and storage['answers'] == 384 and
            all(len(x)*4 == 24*64 for x in storage['masks']), 'storage trials')
    for m in ['random','sensitive']:
        require(0 <= storage['provisional'][m] <= storage['choices'][m] <= 2, 'release')


def verify_controls(c, s, w, r):
    for arm in c['arms'].values():
        pool = {tuple(x) for x in arm['pool']}
        held = {tuple(x) for x in arm['held']}
        require(len(pool) == len(held) == 4 and pool.isdisjoint(held) and
                arm['initial_answers'] == 1024 and arm['answers_per_question'] == 128
                and arm['competing'] >= 2, 'competing explanations')
        for name, pair in arm['questions'].items():
            require(tuple(pair) not in held and (name == 'repeat' or tuple(pair) in pool)
                    and 0 <= arm['scores'][name] <= 4, 'test leak')
    for arm in s['arms'].values():
        require(arm['answers'] == 2160 and len(arm['scores']) == 3, 'scope budget')
        for phase in arm['scores']:
            for groups in phase.values():
                require(sum(groups['all'].values()) == 36 and sum(groups['heldout'].values()) == 6
                        and sum(groups['newly_heldout'].values()) <= 6, 'held out pairs')
    require(w['episodes'] == r['episodes'] == 16 and w['pause_lessons'] == r['pause_lessons'] == 128
            and r['proof']['replanning'], 'return setup')
    for condition in w['results'].values():
        require(all(v['answers'] == 32 for v in condition.values()), 'initial questions')
    for condition in r['results'].values():
        require(condition['adaptive']['answers'] == condition['random']['answers']
                == condition['error']['answers'] and condition['always']['answers'] == 48,
                'third query budget')
        for v in condition.values():
            require(v['answers'] == 32+v['third'] and 0 <= v['effective_corruptions'] <= 16
                    and v['correct']+v['false_switches']+v['missed_switches'] == 16,
                    'return accounting')


def trial(name):
    return import_module('trial_'+name+'11ab')


def archived(folder=None):
    ref = read(ROOT/'lineage11ab.json')
    require([v['trial'] for v in ref] == SEEDS and len({v['parent'] for v in ref}) == 32, 'origins')
    groups = []
    if folder:
        match(ref, read(folder/'lineage.json'))
    for name in TRIALS:
        v = read(ROOT/(name+'11ab.json'))
        match(v['comparisons'], trial(name).contrasts(v['rows']), name)
        if folder:
            match(v, read(folder/(name+'.json')), name)
        groups.append(v['rows'])
    for parent, *all_rows in zip(ref, *groups, strict=True):
        for row in all_rows:
            p = row['proof']
            require(parent['trial'] == row['seed'] and p['parent'] == parent['parent']
                    and p['restart'] and p['withdrawal'] and p['core_checked'] == 1024
                    and p['private_checked'] == 256 and p['core'] == all_rows[0]['proof']['core']
                    and p['private'] == all_rows[0]['proof']['private'], 'protection')
        verify_course(*all_rows[:2])
        verify_controls(*all_rows[2:6])
        transfer = all_rows[6]
        require(transfer['weights'] == all_rows[0]['arms']['open']['weights']
                and len(transfer['results']) == 7, 'different transfer stock')
        for probes in transfer['results'].values():
            require(probes['reuse']['options'] == probes['shifted']['options']
                    == probes['random']['options'] >= probes['original']['options'], 'unequal pool')
            for v in probes.values():
                require(len(v['ids']) == len(set(v['ids'])) == 12 and 0 <= min(v['ids'])
                        and max(v['ids']) < 96 and all(0 <= k < v['options'] for k in v['picks'])
                        and all(0 <= hits <= 64 for hits in v['hits']), 'transfer test leakage')


def reproduce(i):
    seed = SEEDS[i]
    with TemporaryDirectory() as name:
        folder = Path(name)
        actual = json.loads(encode(rebuild(seed, folder)))
        match(read(ROOT/'lineage11ab.json')[i], actual, f'origin/{seed}')
        for k in TRIALS:
            row, _ = trial(k).run(seed, folder)
            match(read(ROOT/(k+'11ab.json'))['rows'][i], json.loads(encode(row)), f'{k}/{seed}')
    return seed


if __name__ == '__main__':
    if sys.argv[1] == '--shard':
        shard = int(sys.argv[2])
        require(0 <= shard < 4, 'unknown shard')
        archived()
        with ProcessPoolExecutor(4) as pool:
            for seed in pool.map(reproduce, range(shard,len(SEEDS),4)):
                print('PT11AB reproduced', seed, flush=True)
    else:
        archived(Path(sys.argv[1]))
    print('PT11AB matched seven trials, growth, language, questions, recovery and protection checks.')
