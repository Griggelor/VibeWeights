"""Chronological, delayed review experiment with separate blind evaluation."""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path
from random import Random
from statistics import mean, pstdev
from string import ascii_lowercase

from vibeweights.credit11ep import Credit, Mixture, Review, Trial
from vibeweights.demand11eo import Workshop
from vibeweights.experts11el import Council
from vibeweights.triad11du import parse
from vibeweights.world11eh import Router, School


POLICIES = ('credit', 'lifetime', 'need', 'first', 'balanced', 'random', 'unreviewed')
REGIMES = ('stable', 'shift', 'flat')
WORLDS = ('campus', 'kitchen', 'port', 'space')
ROOTS = dict(zip(WORLDS, ('seminar', 'herd', 'anleger', 'orbital'), strict=True))
SCOPE = 'tuition'
TERMS = ('doctor', 'pilot')
TURNS = 20
BURN = 10
SEEDS = 16


def encode(data):
    return json.dumps(data, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()


def pin(data):
    return sha256(data).hexdigest()


def cues(turn):
    return ('nova'+ascii_lowercase[turn]+'a', 'nova'+ascii_lowercase[turn]+'b')


def source(seed, turn, channel):
    # Disjoint streams; changing a test seed must not change any lesson choice.
    return Random(100000*seed+100*turn+channel)


def initial():
    router = Router.fit((ROOTS[w]+' '+x, w) for w in WORLDS for x in ('eins', 'zwei'))
    s = School(SCOPE, router, TERMS,
               tuple(sorted(['old']+[q for t in range(TURNS) for q in cues(t)])), ('local',))
    w = Workshop.empty(s)
    for i, world in enumerate(WORLDS):
        w = w.revise(w.pin, SCOPE, world, 'local', 'old', 1, TERMS[i % 2])
    return w


def queue(seed, turn):
    rng = source(seed, turn, 1)
    rows = []
    for world in WORLDS:
        for cue in cues(turn):
            rows.extend([(ROOTS[world]+' kurs', cue)]*rng.randint(1, 6))
    rng.shuffle(rows)
    return rows


def labels(seed, turn):
    rng = source(seed, turn, 2)
    return {(w, cue): rng.choice(TERMS) for w in WORLDS for cue in cues(turn)}


def stream(seed, turn, regime, channel):
    order = list(WORLDS)
    source(seed, 0, 3).shuffle(order)
    weights = [1, 1, 1, 1] if regime == 'flat' else [10, 5, 2, 1]
    if regime == 'shift' and turn >= BURN:
        weights.reverse()
    if regime == 'rotate':
        offset = turn//5
        weights = weights[offset:]+weights[:offset]
    rng = source(seed, turn, channel)
    return [(w, rng.choice(cues(turn))) for w in rng.choices(order, weights, k=32)]


def teach_epoch(start, book, policy, seed, turn, *, traffic=None):
    tasks, truth = queue(seed, turn), labels(seed, turn)
    branch, issued, tally = start, {}, Counter()
    rng = source(seed, turn, 4)
    for _ in range(3):
        def choose(needs):
            if traffic is not None:
                return traffic.select(branch, SCOPE, turn, needs)
            if policy == 'first':
                return needs[0]
            if policy == 'random':
                return rng.choice(needs)
            if policy == 'balanced':
                return min(needs, key=lambda n: (tally[n.world], -n.count, n.world, n.cue))
            return book.select(needs, turn, snapshot=branch.pin, scope=SCOPE)
        new, need, _ = branch.lesson(SCOPE, tasks, 'local', 1, lambda w, q: truth[w,q],
                                     select=None if policy == 'need' else choose)
        trial = Trial(SCOPE, turn, branch.pin, new.pin, need.world, need.cue)
        if book is not None:
            book.register(trial)
        issued[need.world, need.cue] = trial.key
        tally[need.world] += 1
        branch = new
    return branch, issued


def follow(before, after, issued, seed, turn, regime):
    """Observe real decisions. Credit only changes from previously empty rows."""
    truth = labels(seed, turn)
    scores = {k: Counter() for k in issued}
    for w, q in stream(seed, turn, regime, 5):
        text = 'einsatz '+ROOTS[w]
        if before.council.ask(SCOPE, text, q, *TERMS).answer is not None:
            raise ArithmeticError('training cue reused')
        out = after.council.ask(SCOPE, text, q, *TERMS)
        if (w, q) not in issued:
            if out.answer is not None:
                raise ArithmeticError('unasked lesson activated')
            continue
        if out.expert != w or out.answer is None:
            raise ArithmeticError('lost lesson')
        scores[w,q]['right' if out.answer == truth[w,q] else 'wrong'] += 1
    # Schedules are allocated independently of which arms actually get asked.
    rng = source(seed, turn, 6)
    for w in WORLDS:
        for q in cues(turn):
            draw = rng.random()
            if (w,q) not in issued or draw < .125:
                continue
            key, row = issued[w,q], scores[w,q]
            good, bad = row['right'], row['wrong']
            if draw < .375 and good:
                yield Review(key, 1, turn+1, good-1, bad+1)
                yield Review(key, 2, turn+3, good, bad)
            else:
                yield Review(key, 1, turn+1, good, bad)


def train_one(root, regime, seed, policy):
    branch = initial()
    book = (Mixture(SCOPE) if policy == 'mixture' else
            Credit(SCOPE, half_life=None if policy == 'lifetime' else 3))
    shares = []
    pending = defaultdict(list)
    pins, trace = [], []
    counts = Counter()
    for turn in range(TURNS):
        for review in pending.pop(turn, ()):
            if policy != 'unreviewed':
                book.review(review)
                counts['replacement' if review.revision == 2 else 'observed'] += 1
                counts['reviewed_zero'] += int(review.right == review.wrong == 0)
        if turn == BURN:
            book = type(book).unpack(book.pack(), pin(book.pack()))
            raw = branch.council.pack()
            branch = Workshop(Council.unpack(raw, pin(raw)))
        if policy == 'mixture':
            shares.append(book.shares(turn)[0])
        before = branch
        branch, issued = teach_epoch(branch, book, policy, seed, turn)
        trace.append(sorted(issued))
        due = list(follow(before, branch, issued, seed, turn, regime))
        counts['missing'] += len(issued)-sum(r.revision == 1 for r in due)
        for review in due:
            pending[review.arrived].append(review)
        if turn >= BURN:
            raw = branch.council.pack()
            path = root/pin(raw)
            if not path.exists():
                with path.open('xb') as f:
                    f.write(raw)
            pins.append(pin(raw))
    row = dict(models=pins, choices=pin(encode(trace)), credit=pin(book.pack()),
               reviews=counts, pending=sum(map(len, pending.values())), credit_bytes=len(book.pack()))
    if shares:
        row['short_share'] = shares
    return dict(row, binding=pin(encode([regime, seed, policy, row])))


def design(adaptive, smoke):
    policies = ('mixture','credit','lifetime','need','random') if adaptive else POLICIES
    first = 40 if adaptive else 0
    return REGIMES+(('rotate',) if adaptive else ()), policies, range(first, first+(1 if smoke else SEEDS))


def train(root, adaptive, smoke):
    root.mkdir(exist_ok=False)
    regimes, policies, seeds = design(adaptive, smoke)
    data = {}
    for regime in regimes:
        data[regime] = {}
        for arm in policies:
            data[regime][arm] = [train_one(root, regime, seed, arm) for seed in seeds]
            print('trained', regime, arm, len(seeds), flush=True)
    (root/'trained.json').write_bytes(encode(data))


def validate(row, regime, seed, policy):
    fields = {'models','choices','credit','reviews','pending','credit_bytes','binding'}
    if policy == 'mixture':
        fields.add('short_share')
        if (len(row['short_share']) != TURNS or
                not all(0 <= n <= 1 for n in row['short_share'])):
            raise ValueError('invalid forecasts')
    if set(row) != fields:
        raise ValueError('incomplete training report')
    record = dict(row)
    binding = record.pop('binding')
    if binding != pin(encode([regime, seed, policy, record])):
        raise ValueError('wrong training run')
    for key in [row['credit'], row['choices'], *row['models']]:
        if (type(key) is not str or len(key) != 64
                or any(c not in 'abcdef0123456789' for c in key)):
            raise ValueError('bad digest')
    if (set(row['reviews']) - {'observed','replacement','reviewed_zero','missing'}
            or any(type(x) is not int or not 0 <= x <= 3*TURNS
                   for x in (row['pending'], *row['reviews'].values()))
            or type(row['credit_bytes']) is not int or row['credit_bytes'] <= 0):
        raise ValueError('invalid counters')


def event(reader, c, world, cue, target, i):
    names = ('Irene', 'Mara', 'Victor')
    role = {'doctor': 'Irene', 'pilot': 'Mara'}[target]
    tail, gold = ((f'the {cue} salutes Victor', (role, 'salutes', 'Victor')) if i%2 else
                  (f'Victor comforts the {cue}', ('Victor', 'comforts', role)))
    frame = parse('With Irene as the doctor and Mara as the pilot '+tail, names)
    ans = c.infer(reader, SCOPE, 'neuer fall '+ROOTS[world], frame)
    return 'hit' if ans.answer == gold else 'absent' if ans.answer is None else 'wrong'


def evaluate_one(root, row, regime, seed, reader, policy):
    validate(row, regime, seed, policy)
    prefix = initial().council.school.history
    hits, counts = [], Counter(right=0, wrong=0, old=0, unexpected=0, absent=0)
    events = Counter()
    preserved = {}
    if len(row['models']) != TURNS-BURN:
        raise ArithmeticError('missing snapshots')
    for turn, digest in enumerate(row['models'], BURN):
        c = Workshop(Council.unpack((root/digest).read_bytes(), digest)).council
        if (c.school.history[:len(prefix)] != prefix or
                len(c.school.history) != 4+(turn+1)*3):
            raise ArithmeticError('unequal tuition')
        prefix = c.school.history
        for i, w in enumerate(WORLDS):
            old = c.ask(SCOPE, ROOTS[w]+' vertraut', 'old', *TERMS)
            counts['old'] += int(old.answer == TERMS[i%2])
        for (w, q), y in preserved.items():
            if c.ask(SCOPE, ROOTS[w], q, *TERMS).answer != y:
                raise ArithmeticError('intervening lesson overwritten')
        for w, _, q, _, y in c.school.history:
            preserved[w, q] = y
        truth = labels(seed, turn)
        prior = counts['right']
        for i, (w, q) in enumerate(stream(seed, turn, regime, 77)):
            out = c.ask(SCOPE, 'pruefung '+ROOTS[w], q, *TERMS)
            key = 'right' if out.answer == truth[w,q] else 'absent' if out.answer is None else 'wrong'
            counts[key] += 1
            if seed in (0, 40, 80):
                result = event(reader, c, w, q, truth[w,q], i)
                if result != ('hit' if key == 'right' else key):
                    raise ArithmeticError('event and lexical choice diverge')
                events[result] += 1
        for t in ('kein hinweis', 'unbekannt', 'seminar orbital', 'herd anleger'):
            for q in cues(turn):
                counts['unexpected'] += int(c.ask(SCOPE, t, q, *TERMS).answer is not None)
        hits.append(counts['right']-prior)
    chosen = []
    for t in range(TURNS):
        lesson = prefix[4+3*t:7+3*t]
        target = labels(seed, t)
        if any(source != 'local' or revision != 1 or target.get((w,q)) != y
               for w, source, q, revision, y in lesson):
            raise ArithmeticError('foreign or misplaced lesson')
        chosen.append(sorted((w, q) for w, _, q, _, _ in lesson))
    if pin(encode(chosen)) != row['choices']:
        raise ArithmeticError('lesson history disagrees with choices')
    return dict(counts, trajectory=hits, events=events, **{k:v for k,v in row.items() if k != 'models'},
                snapshots=pin(encode(row['models'])))


def records(root, adaptive, smoke):
    data = json.loads((root/'trained.json').read_bytes())
    regimes, policies, seeds = design(adaptive, smoke)
    if set(data) != set(regimes):
        raise ValueError('incomplete regimes')
    for regime, arms in data.items():
        if set(arms) != set(policies):
            raise ValueError('incomplete arms')
        for arm, rows in arms.items():
            for seed, row in zip(seeds, rows, strict=True):
                validate(row, regime, seed, arm)
    return data, seeds


def evaluate(root, host, adaptive=False, smoke=False):
    import coverage11ef4 as cover
    data, seeds = records(root, adaptive, smoke)
    model = cover.ef.recipient(host).model
    summary = {}
    for regime, arms in data.items():
        stats = {}
        for arm, rows in arms.items():
            runs = [evaluate_one(root, r, regime, i, model, arm)
                    for i, r in zip(seeds, rows, strict=True)]
            values = [r['right'] for r in runs]
            safe = all(not (r['wrong'] or r['unexpected']) and r['old'] == 40 for r in runs)
            stats[arm] = dict(mean=mean(values), sd=pstdev(values), low=min(values),
                              high=max(values), safe=safe, runs=runs)
        a = stats['mixture' if adaptive else 'credit']
        base = ('need', 'random') if adaptive else ('need', 'random', 'first', 'balanced')
        better = a['safe'] and all(a['mean'] > stats[k]['mean'] for k in base)
        if not adaptive and any(x['snapshots'] != y['snapshots'] for x, y in
                zip(stats['need']['runs'], stats['unreviewed']['runs'], strict=True)):
            raise ArithmeticError('unreviewed control differs from demand')
        summary[regime] = dict(arms=stats, beats_simple=better,
                               beats_lifetime=a['mean'] > stats['lifetime']['mean'])
        print(regime, {k:v['mean'] for k,v in stats.items()}, better)
    if adaptive:
        def aggregate(arm):
            return mean(summary[g]['arms'][arm]['mean'] for g in ('stable','shift','rotate'))
        passed = all(g['arms']['mixture']['safe'] for g in summary.values()) and (
            aggregate('mixture') > max(aggregate('credit'), aggregate('lifetime')))
    else:
        passed = all(summary[k]['beats_simple'] for k in ('stable','shift'))
    return dict(schema='vw-ep2-1' if adaptive else 'vw-ep-1', published=0, groups=summary,
                seeds=list(seeds), passed=passed and not smoke)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('stage', choices=('train','run','replay'))
    p.add_argument('--out', required=True, type=Path)
    p.add_argument('--host', type=Path)
    p.add_argument('--smoke', action='store_true')
    p.add_argument('--adaptive', action='store_true')
    args = p.parse_args()
    if args.stage == 'train':
        train(args.out, args.adaptive, args.smoke)
    else:
        raw = encode(evaluate(args.out, args.host, args.adaptive, args.smoke))+b'\n'
        dest = args.out/'utility.json'
        if args.stage == 'run':
            with dest.open('xb') as f:
                f.write(raw)
        elif dest.read_bytes() != raw:
            raise ArithmeticError('changed evaluation')
        print(pin(raw))
