"""Offline context tuition. Each stage runs in a separate interpreter."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from random import Random
from statistics import mean, pstdev
from time import perf_counter

from vibeweights.experts11el import Council
from vibeweights.inquiry11ek import Inquiry, priorities
from vibeweights.world11eh import School, tokens

LIMITS = {'bits': 144, 'calls': 12}
BASIC = ('active', 'direct', 'uncertain', 'random', 'initial', 'silent')
FOLLOW = ('confirmed', 'frequent', 'random_word')
TERMS = ('assistant', 'coordinator', 'manager')
CUES = ('bravery', 'calm', 'joy')


def packed(obj):
    return json.dumps(obj, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()


def save(path, obj):
    with path.open('xb') as f:
        f.write(packed(obj)+b'\n')


def public(root):
    pool = json.loads((root/'pool.json').read_bytes())
    return pool['seed'], pool['offers']


def extract(root, front):
    from slim11eg3 import extract as read
    seed, offers = public(root)
    words = tuple(sorted(set().union(*(tokens(t) for t in offers+[s for s, _ in seed]))))
    matrix, trace = read(front, words)
    scores = priorities(seed, words, matrix)
    # Shuffle only unlabeled margins. Keep the seed-derived geometry fixed.
    keys = list(Inquiry(seed, offers).words)
    order = keys.copy()
    Random(11051).shuffle(order)
    shuffled = {w: scores[k] for w, k in zip(keys, order, strict=True)}
    save(root/'hint.json', dict(native={w: scores[w] for w in keys}, shuffled=shuffled,
                                pool=sha256(packed([seed, offers])).hexdigest(), trace=trace))


def teach(seed, offers, reply, policy, budget, start, hints=None):
    rng = Random(start)
    order = list(offers)
    rng.shuffle(order)
    agent = Inquiry(seed, order, confirm=policy in FOLLOW)
    if policy == 'confirmed':
        policy = 'active'
    # Synchronized teacher can reconstruct a unique counter hypothesis from
    # the public seed and paid scene answers. No private model state required.
    known = list(seed)
    sent = received = 0
    before = len(agent.gaps())
    if policy not in ('initial', 'silent'):
        while budget == 'bits' or len(agent.log) < LIMITS['calls']:
            left = LIMITS['bits']-sent-received if budget == 'bits' else None
            q = agent.next_question(policy, remaining=left, rng=rng, hints=hints)
            if q is None:
                break
            if q.kind == 'counter':
                candidates = {y for t, y in known if q.item in tokens(t)}
                if candidates != {q.hypothesis}:
                    raise ArithmeticError('counter proposal needs an explicit label')
            a = reply(q)
            if q.kind == 'scene' and a in agent.initial.labels:
                known.append((q.item, a))
            agent.answer(q, a)
            receipt = agent.log[-1]
            sent += receipt.sent
            received += receipt.received
    if budget == 'bits' and sent+received > LIMITS[budget]:
        raise ArithmeticError('overspent')
    router = agent.router
    school = School('inquiry', router, TERMS, CUES, ('local',))
    for j, world in enumerate(router.labels):
        for i, cue in enumerate(CUES):
            school = school.record('inquiry', world, 'local', cue, 1, TERMS[(i+j) % len(TERMS)])
    council = Council.from_school(school) if policy != 'silent' else Council(school)
    raw = council.pack()
    choices = [(r.question.kind, r.question.item, r.question.hypothesis, r.answer) for r in agent.log]
    audit = dict(calls=len(agent.log), sent=sent, received=received, bits=sent+received,
                 kinds=dict(Counter(r[0] for r in choices)),
                 answers=dict(Counter(str(r[3]) for r in choices)), before=before,
                 remaining=len(agent.gaps()), transcript=sha256(packed(choices)).hexdigest(),
                 model=sha256(raw).hexdigest(), size=len(raw))
    return raw, audit


def train(root, front, donor, follow, *, extra=(), validate=None):
    if front.exists() or (root/'exam.json').exists():
        raise ValueError('remove donor and hold out exam before tuition')
    seed, offers = public(root)
    hints = {}
    if donor:
        raw_hints = (root/'hint.json').read_bytes()
        hints = json.loads(raw_hints)
        if hints.pop('pool') != sha256(packed([seed, offers])).hexdigest():
            raise ValueError('mismatched priority inventory')
    trace = hints.pop('trace', None)
    arms = BASIC + (FOLLOW if follow else ()) + (('native', 'shuffled') if donor else ())
    if extra:
        if (not donor or not follow or not callable(validate) or any(k in arms for k in extra)
                or len(set(extra)) != len(extra) or set(hints) != {'native','shuffled',*extra}):
            raise ValueError('incompatible donor controls')
        # Check the very bytes consumed below before reading teacher answers.
        validate(root, seed, offers, raw_hints)
        arms += extra
    teacher = json.loads((root/'teacher.json').read_bytes())
    def reply(q):
        if q.kind == 'scene':
            return teacher['scenes'][q.item]
        label = teacher['words'][q.item]
        return label == q.hypothesis if q.kind == 'counter' else label
    rows = {}
    for budget in LIMITS:
        rows[budget] = {}
        for arm in arms:
            start_time = perf_counter()
            results = []
            for start in range(16):
                policy = ('confirmed' if follow else 'active') if arm in hints else arm
                raw, audit = teach(seed, offers, reply, policy,
                                   budget, start, hints.get(arm))
                path = root/(audit['model']+'.el')
                if not path.exists():
                    with path.open('xb') as f:
                        f.write(raw)
                if path.read_bytes() != raw:
                    raise ArithmeticError('snapshot mismatch')
                results.append(audit)
            rows[budget][arm] = results
            print('tuition', budget, arm, round(perf_counter()-start_time, 6), flush=True)
    save(root/'receipts.json', dict(rows=rows, donor=trace))


def assessment(c, exam):
    def predict(t):
        result = c.ask('inquiry', t, CUES[0], TERMS[0], TERMS[1])
        return result.expert
    old = [t for t, gold in exam['old'] if predict(t) != gold]
    predictions = []
    outcomes = Counter(right=0, wrong=0, missing=0, false=0, abstained=0)
    by_kind = {}
    for t, gold, kind in exam['reserve']:
        y = predict(t)
        key = ('right' if gold == y else 'wrong' if y else 'missing') if gold else (
            'false' if y else 'abstained')
        predictions.append(y)
        outcomes[key] += 1
        by_kind.setdefault(kind, Counter())[key] += 1
    return dict(outcomes, groups=by_kind, old_missed=len(old), pin=sha256(packed(predictions)).hexdigest(),
                cost=outcomes['missing']+5*outcomes['wrong']+4*outcomes['false'])


def downstream(c, exam, parent):
    """Known EL role meanings, unseen German scene, two new English event directions."""
    from vibeweights.triad11du import parse
    from itertools import permutations
    # Gold follows the original seed order by world, independent of the
    # recipient's router, learned heads or predicted context.
    labels = sorted({label for _, label in exam['old']})
    if len(labels) != 3:
        raise ValueError('expected three seed worlds')
    table = dict(zip(labels, (('assistant', 'coordinator', 'manager'),
                              ('coordinator', 'manager', 'assistant'),
                              ('manager', 'assistant', 'coordinator')), strict=True))
    ledger = Counter(right=0, wrong=0, missing=0, false=0, abstained=0, calls=0)
    for context, world, _ in exam['reserve']:
        for i, cue in enumerate(CUES):
            target = table[world][i] if world else None
            for x, y in permutations(TERMS, 2):
                prefix = f'With Emil as the {x} and Lara as the {y} '
                person = {x: 'Emil', y: 'Lara'}.get(target)
                for reverse, tail in enumerate((f'Omar salutes the {cue}', f'the {cue} comforts Omar')):
                    frame = parse(prefix+tail, ('Emil', 'Lara', 'Omar'))
                    result = c.infer(parent, 'inquiry', context, frame)
                    ledger['calls'] += result.calls
                    gold = ((person, 'comforts', 'Omar') if reverse else ('Omar', 'salutes', person))
                    if person is None:
                        key = 'false' if result.answer else 'abstained'
                    else:
                        key = 'right' if result.answer == gold else 'wrong' if result.answer else 'missing'
                    ledger[key] += 1
    return dict(ledger)


def evaluate(root, front, host=None):
    if front.exists() or any((root/name).exists() for name in ('pool.json','teacher.json','hint.json')):
        raise ValueError('remove teaching inputs and donor before evaluation')
    exam = json.loads((root/'exam.json').read_bytes())
    data = json.loads((root/'receipts.json').read_bytes())
    report = dict(schema='vw-ek-1', published=0, limits=LIMITS, donor=data['donor'],
                  exam=sha256(packed(exam)).hexdigest(), budgets={})
    parent = None
    if host:
        import coverage11ef4 as cover
        parent = cover.ef.recipient(host).model
    for budget, arms in data['rows'].items():
        result = {}
        baseline = None
        for arm in ('initial', *(a for a in arms if a != 'initial')):
            rows = []
            for i, meta in enumerate(arms[arm]):
                pin = meta['model']
                c = Council.unpack((root/(pin+'.el')).read_bytes(), pin)
                score = assessment(c, exam)
                if arm == 'initial' and (score['old_missed'] or score['wrong'] or score['false']):
                    raise ArithmeticError('invalid starting control')
                if i == 0 and parent is not None:
                    score['events'] = downstream(c, exam, parent)
                rows.append(dict(meta, **score))
            if arm == 'initial':
                baseline = rows[0]['right']
            stats = {k: mean(r[k] for r in rows) for k in
                     ('cost', 'right', 'wrong', 'false', 'old_missed', 'calls', 'sent', 'received', 'bits')}
            stats.update(sd=pstdev(r['cost'] for r in rows), low=min(r['cost'] for r in rows),
                         high=max(r['cost'] for r in rows))
            for k in ('bits', 'calls'):
                stats['gain_per_'+k] = (stats['right']-baseline)/stats[k] if stats[k] else None
            result[arm] = dict(stats=stats, runs=rows)
        for arm in ('active', 'confirmed', 'native'):
            if arm not in result:
                continue
            main = result[arm]['stats']
            controls = set(BASIC)-{'active'}
            if arm != 'active' and 'confirmed' in result:
                controls.update(('active', 'frequent', 'random_word'))
            if arm == 'native' and 'confirmed' in result:
                controls.add('confirmed')
            if arm == 'native':
                controls.update(('active', 'shuffled'))
            safe = not (main['wrong'] or main['false'] or main['old_missed'])
            better = all(main['cost'] < result[k]['stats']['cost'] for k in controls)
            result[arm]['passes'] = safe and better
            result[arm]['saves'] = (safe and better and
                main['gain_per_bits'] > result['direct']['stats']['gain_per_bits'])
        report['budgets'][budget] = result
    return report


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('stage', choices=('extract', 'train', 'run', 'replay'))
    p.add_argument('--out', type=Path, required=True)
    p.add_argument('--front', type=Path, required=True)
    p.add_argument('--host', type=Path)
    p.add_argument('--native', action='store_true')
    p.add_argument('--follow', action='store_true')
    args = p.parse_args()
    root = args.out
    if args.stage == 'extract':
        extract(root, args.front)
    elif args.stage == 'train':
        train(root, args.front, args.native, args.follow)
    else:
        report = evaluate(root, args.front, args.host)
        for budget, arms in report['budgets'].items():
            for arm, result in arms.items():
                print('EK', budget, arm, packed(result['stats']).decode(), result.get('passes'))
        if args.stage == 'run':
            save(root/'inquiry.json', report)
        elif (root/'inquiry.json').read_bytes() != packed(report)+b'\n':
            raise ArithmeticError('changed results')
