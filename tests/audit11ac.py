"""Cross-check stored outcomes and reproduce either all files or a CI shard."""
from concurrent.futures import ProcessPoolExecutor
from importlib import import_module
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from audit11q import ROOT, match, read

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
from lineage11ac import SEEDS, rebuild, require, encode, digest
import check_routes11ac as routes

TRIALS = ('learning', 'dream', 'stop', 'semester')


def verify_learning(row, dream):
    require(row['weights'] == dream['weights'] and row['reader'] == dream['reader'], 'not the same pupil')
    arms = row['arms']
    require(row['proof']['blind'] and len(arms) == 8, 'missing course controls')
    for name, a in arms.items():
        limit = 8 if name in ('fixed','active','random_examples') else 0
        require(a['blocks'] == len(a['spent']) == limit and
                [i//6 for i in a['spent']] == list(range(limit)), 'allocation')
        require(sum(a['accepted'].values()) == a['added'] and
                len(a['phases']) == 4 and len(a['groups']) == 3, 'missing outcome')
        for idx, total in enumerate(a['totals']):
            require(total == sum(g[idx] for g in a['groups'].values()) ==
                    sum(g[idx] for g in a['phases']) and 0 <= total <= 48*32, 'course totals')
    require(arms['stock']['offered'] == 0 and arms['temporary']['offered'] ==
            arms['detached']['offered'] == arms['shifted']['offered'], 'unequal proposals')
    active = arms['active']
    log = active['log']
    width = row['original']
    require(len(log) == 48, 'incomplete course')
    for j,e in enumerate(log):
        require(e['j'] == j and e['width'] == width and 0 <= e['pick'] < width+e['offers']
                and 0 <= e['pre'] < width and (e['source'] is None or 0 <= e['source'] < width)
                and len(set(e['queries'])) == len(e['queries']) == 12
                and 0 <= min(e['queries']) <= max(e['queries']) < 64
                and (e['study'] is not None) == (j in active['spent'])
                and 0 <= min(e['scores']) <= max(e['scores']) <= 32, 'unavailable input')
        width += int(e['added'])
    require(width == row['original']+active['added'], 'growth')
    for i in range(4):
        epoch = log[12*i:12*i+12]
        require(sorted(e['task'] for e in epoch) == list(range(12)) and
                [sum(e['scores'][k] for e in epoch) for k in range(3)] == active['phases'][i], 'phase')


def verify_dream(row):
    require(row['records'] == len(row['routes']) == 24 and row['proof']['cold']
            and len(row['later_lessons']) == 8, 'dream checks')
    for panel in row['panels'].values():
        require(panel['accepted'] == (not panel['probe_lost'] and not panel['confirm_lost'] and
                row['parameter_bytes_candidate'] < row['parameter_bytes_original']), 'unsafe release')
        require(panel['later_lost'] == len(panel['loss_cases']) and
                panel['later_gained'] == len(panel['gain_cases']) and
                panel['old_hits']-panel['later_lost']+panel['later_gained'] == panel['new_hits']
                and panel['used_later_hits'] == panel['new_hits' if panel['accepted'] else 'old_hits'],
                'lost application')
    for lesson in row['later_lessons']:
        require(lesson['new_hits']-lesson['old_hits'] == len(lesson['gained'])-len(lesson['lost']),
                'return loss')


def verify_controls(stop, semester):
    require(stop['episodes'] == 16 and stop['pause_lessons'] == 128 and
            len(stop['cold']) == len(stop['results']) == 8 and stop['proof']['replanning'], 'return')
    for modes in stop['results'].values():
        require(len(modes) == 6, 'missing policy')
        for name, r in modes.items():
            require(r['correct']+r['wrong']+r['abstained'] == 16 and
                    0 <= r['application'] <= r['application_total'] == 64*(16-r['abstained']) and
                    32 <= r['answers'] <= 192 and r['wrong'] == r['unnecessary_switches']+r['missed_changes'],
                    'return accounting')
            if name not in ('learned','frozen'):
                require(r['answers'] == (64 if name.endswith('4') else 192), 'question count')
    for world in semester['arms'].values():
        require(world['lesson_count'] == 384 and [r['lessons'] for r in world['scores']]
                == list(range(0,385,64)), 'semester')
        for r in world['scores']:
            for cue in ('normal','neutral','broken'):
                for mode in ('local','shared'):
                    for g,n in [('known',12),('stable',8),('changed',4),('two_step',12),
                                ('new_topic',4),('new_relation',8)]:
                        require(sum(r[cue][mode][g].values()) == n, 'incomplete semester probe')



def trial(name):
    return import_module('trial_'+name+'11ac')


def archived(folder=None):
    ref = read(ROOT/'lineage11ac.json')
    require([v['trial'] for v in ref] == SEEDS and len({v['parent'] for v in ref}) == 32, 'origins')
    groups = []
    if folder:
        match(ref, read(folder/'lineage.json'))
    for name in TRIALS:
        v = read(ROOT/(name+'11ac.json'))
        match(v['comparisons'], trial(name).contrasts(v['rows']), name)
        if folder:
            match(v, read(folder/(name+'.json')), name)
        groups.append(v['rows'])
    direct = read(ROOT/'routes11ac.json')
    match(direct['comparisons'], routes.totals(direct['rows']), 'routes')
    if folder:
        match(direct, read(folder/'routes.json'))
    for parent, audit, *all_rows in zip(ref, direct['rows'], *groups, strict=True):
        for row in all_rows:
            p = row['proof']
            require(parent['trial'] == row['seed'] and p['parent'] == parent['parent']
                    and p['restart'] and p['withdrawal'] and p['core_checked'] == 1024
                    and p['private_checked'] == 256 and p['core'] == all_rows[0]['proof']['core']
                    and p['private'] == all_rows[0]['proof']['private'], 'protection')
        learning, dream, stop, semester = all_rows
        p = audit['proof']
        require(audit['seed'] == dream['seed'] and p['archive'] == dream['weights']
                and p['proposal'] == digest(dream['proposal']) and p['core'] == dream['proof']['core']
                and p['parent'] == parent['parent'] and p['private'] == dream['proof']['private']
                and p['core_checked'] == 1024 and p['private_checked'] == 256, 'direct audit origin')
        require([v['route']-2 for v in audit['checks']] == dream['proposal']['pair'], 'pair mismatch')
        for v in audit['checks']:
            require(0 <= v['original'] <= 256 and 0 <= v['shared'] <= 256
                    and v['original']-v['lost']+v['gained'] == v['shared']
                    and v['selected'] == any(i == v['route'] for _,i in dream['routes'])
                    and (not v['selected'] or v['reached']), 'direct audit score')
        verify_learning(learning, dream)
        verify_dream(dream)
        verify_controls(stop, semester)


def reproduce(i):
    seed = SEEDS[i]
    with TemporaryDirectory() as name:
        folder = Path(name)
        actual = json.loads(encode(rebuild(seed, folder)))
        match(read(ROOT/'lineage11ac.json')[i], actual, f'origin/{seed}')
        for k in TRIALS:
            row, _ = trial(k).run(seed, folder)
            match(read(ROOT/(k+'11ac.json'))['rows'][i], json.loads(encode(row)), f'{k}/{seed}')
        direct, _ = routes.run(seed, folder)
        match(read(ROOT/'routes11ac.json')['rows'][i], json.loads(encode(direct)), f'routes/{seed}')
    return seed


if __name__ == '__main__':
    if sys.argv[1] == '--shard':
        shard = int(sys.argv[2])
        require(0 <= shard < 4, 'unknown shard')
        archived()
        with ProcessPoolExecutor(4) as pool:
            for seed in pool.map(reproduce, range(shard,len(SEEDS),4)):
                print('PT11AC reproduced', seed, flush=True)
    else:
        archived(Path(sys.argv[1]))
    print('PT11AC matched four trials, direct route audit, growth, language, questions, recovery and protection checks.')
