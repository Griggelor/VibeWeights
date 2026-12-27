"""Measure follow-up questions on empty EL roles using the local EK2 router."""
import argparse
from collections import Counter
from hashlib import sha256
from itertools import permutations
import json
from pathlib import Path
from random import Random
from statistics import mean

from ask11ek import CUES, TERMS, Council, School, packed, save
from vibeweights.demand11eo import Workshop
from vibeweights.triad11du import parse


def meanings(labels, seed):
    # Independent assignments. Knowing one cue does not imply the others.
    rng = Random(5719+seed)
    return {(w, c): rng.choice(TERMS) for w in labels for c in CUES}


def grow(start, tasks, policy, seed, teach):
    branch = start
    rng = Random(415+seed)
    select = {'need': None, 'first': lambda needs: needs[0], 'random': rng.choice,
              'empty': None, 'full': None}[policy]
    limit = {'empty': 0, 'full': len(tasks)}.get(policy, 4)
    path = []
    for _ in range(limit):
        branch, need, _ = branch.lesson('demand', tasks, 'local', 1, teach, select=select)
        if need is None:
            break
        path.append([need.world, need.cue, need.count, len(branch.council.heads)])
    if len(path) != {'empty': 0, 'full': 9}.get(policy, 4):
        raise ArithmeticError('incomplete role acquisition')
    if branch.council.school.router != start.council.school.router:
        raise ArithmeticError('changed context reader')
    return branch, path


def lifecycle(start, tasks, teach):
    a, n, _ = start.lesson('demand', tasks, 'local', 1, teach)
    other = next(t for t in TERMS if t != teach(n.world, n.cue))
    b = a.revise(a.pin, 'demand', n.world, 'review', n.cue, 1, other)
    c = b.revise(b.pin, 'demand', n.world, 'review', n.cue, 2, None)
    if a.council.heads != c.council.heads or a.pin == c.pin:
        raise ArithmeticError('bad recovery')
    try:
        c.revise(a.pin, 'demand', n.world, 'local', n.cue, 2, other)
    except ValueError:
        pass
    else:
        raise ArithmeticError('revived obsolete state')
    return [len(x.council.heads) for x in (start, a, b, c)]


def train(root, pool):
    if (root/'exam.json').exists():
        raise ValueError('hold out exam before tuition')
    info = json.loads((root/'receipts.json').read_bytes())['rows']['bits']['confirmed'][0]
    pin = info['model']
    router = Council.unpack((root/(pin+'.el')).read_bytes(), pin).school.router
    start = Workshop.empty(School('demand', router, TERMS, CUES, ('local', 'review')))
    texts = json.loads(pool.read_bytes())['offers']
    rows = []
    for seed in range(16):
        # Offer each cue in each observed context. Draw no exam examples.
        tasks = [(s, c) for s in texts for c in CUES]
        Random(780+seed).shuffle(tasks)
        table = meanings(router.labels, seed)
        def teach(w, c):
            return table[w, c]
        needs, blocked = start.survey('demand', tasks)
        row = dict(seed=seed, blocked=blocked, lifecycle=lifecycle(start, tasks, teach),
                   pending=sum(n.count for n in needs), arms={})
        for policy in ('need', 'first', 'random', 'empty', 'full'):
            branch, path = grow(start, tasks, policy, seed, teach)
            raw = branch.council.pack()
            dest = root/(branch.pin+'.eo')
            if not dest.exists():
                with dest.open('xb') as f:
                    f.write(raw)
            row['arms'][policy] = dict(pin=branch.pin, path=path, size=len(raw))
        rows.append(row)
    save(root/'growth.json', dict(context=pin, rows=rows))


def cases():
    names = ('Greta', 'Jonah', 'Selma')
    for cue in CUES:
        for x, y in permutations(TERMS, 2):
            prefix = f'With Greta as the {x} and Jonah as the {y} '
            for reverse, tail in enumerate((f'the {cue} salutes Selma', f'Selma comforts the {cue}')):
                frame = parse(prefix+tail, names)
                outcomes = {term: (('Selma', 'comforts', name) if reverse else (name, 'salutes', 'Selma'))
                            for term, name in ((x, 'Greta'), (y, 'Jonah'))}
                yield cue, frame, outcomes


def evaluate(root, host):
    import coverage11ef4 as cover
    model = cover.ef.recipient(host).model
    exam = json.loads((root/'exam.json').read_bytes())['reserve']
    data = json.loads((root/'growth.json').read_bytes())
    probes = tuple(cases())
    scores = {}
    for row in data['rows']:
        for policy, arm in row['arms'].items():
            council = Workshop(Council.unpack((root/(arm['pin']+'.eo')).read_bytes(), arm['pin'])).council
            key = meanings(council.school.router.labels, row['seed'])
            counts = Counter(right=0, wrong=0, missing=0, false=0, abstained=0, calls=0)
            for context, label, _ in exam:
                for cue, frame, outcomes in probes:
                    gold = outcomes.get(key.get((label, cue)))
                    r = council.infer(model, 'demand', context, frame)
                    counts['calls'] += r.calls
                    if gold is None:
                        counts['false' if r.answer else 'abstained'] += 1
                    else:
                        counts['right' if r.answer == gold else 'wrong' if r.answer else 'missing'] += 1
            if (counts['wrong'] or counts['false'] or counts['right']+counts['missing'] != 864
                    or counts['abstained'] != 972):
                raise ArithmeticError('unjustified answer or incomplete panel')
            arm['events'] = counts
            scores.setdefault(policy, []).append(counts['right'])
        if row['lifecycle'] != [0, 1, 0, 1]:
            raise ArithmeticError('missing head change')
    if any(scores['empty']) or min(scores['full']) == 0:
        raise ArithmeticError('missing positive or negative control')
    stats = {k: dict(mean=mean(v), low=min(v), high=max(v)) for k, v in scores.items()}
    return dict(data, schema='vw-eo-1', published=0, stats=stats,
                advantage=all(stats['need']['mean'] > stats[k]['mean'] for k in ('random', 'first')))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('train','run','replay'))
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--host', type=Path)
    parser.add_argument('--pool', type=Path)
    args = parser.parse_args()
    if args.stage == 'train':
        train(args.out, args.pool)
    else:
        result = evaluate(args.out, args.host)
        dest = args.out/'growth-result.json'
        if args.stage == 'run':
            save(dest, result)
        elif dest.read_bytes() != packed(result)+b'\n':
            raise ArithmeticError('replay differs')
        print(result['stats'], result['advantage'], sha256(dest.read_bytes()).hexdigest())
