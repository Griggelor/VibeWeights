"""Price-constrained EO learning with delayed outcome reports and a blind exam."""
import argparse
from collections import Counter, defaultdict
from dataclasses import replace
import json
from pathlib import Path
from statistics import mean, pstdev

if __package__:
    from . import utility11ep as ep
else:
    import utility11ep as ep
from vibeweights.credit11ep import Trial, Review
from vibeweights.demand11eo import Workshop
from vibeweights.experts11el import Council
from vibeweights.traffic11et import Traffic
from vibeweights.value11ev import Offer, Returns, allocate

GROUPS = ('stable','role','both','neutral')
BASIC = ('periods','latest','credit','need','random','silent')
PLANNERS = ('joint','ratio','recent','no_quality','no_channel')
ARMS = PLANNERS + BASIC
MEMORIES = ('decay','window','shared','separate')
CHANNELS = ('left','right')
TEACHERS = ('alpha','beta')
LIMIT = 6
SEEDS = range(120,136)


def initial():
    school = replace(ep.initial().council.school, sources=TEACHERS+('local',))
    return Workshop(Council.from_school(school))


def visits(seed, turn, group, stream):
    rng = ep.source(seed, turn, stream)
    layout = ep.source(seed, 0, 12)
    order = list(ep.WORLDS)
    layout.shuffle(order)
    preferred = {w:layout.randrange(2) for w in order}
    weights = [1]*4 if group == 'neutral' else [10,5,2,1]
    if group == 'both' and turn >= ep.BURN:
        weights.reverse()
    swap = group in ('role','both') and turn >= ep.BURN
    cues = ep.cues(turn)
    for world in rng.choices(order, weights, k=32):
        minority = rng.random() >= (.5 if group == 'neutral' else .8)
        yield world, cues[preferred[world] ^ swap ^ minority]


def index(turn):
    return dict(zip(ep.cues(turn),CHANNELS, strict=True))


def quotes(seed, turn):
    rng = ep.source(seed, turn, 13)
    return {(w,q):(rng.choice(TEACHERS),rng.randint(1,4))
            for w in ep.WORLDS for q in ep.cues(turn)}


def outcome(seed, turn, group, w, cue, teacher):
    # This is the teacher simulator. Called after selection for bought rows only.
    reliable = ep.source(seed, 0, 14).choice(TEACHERS)
    trusted = teacher == reliable
    if turn >= ep.BURN:
        if group == 'swap':
            trusted = not trusted
        elif group in ('recover','collapse'):
            trusted = group == 'recover'
    error = 0 if group == 'neutral' else (1/32 if trusted else 3/8)
    noise = ep.source(seed, turn, 15+2*ep.WORLDS.index(w)+ep.cues(turn).index(cue))
    gold = ep.labels(seed,turn)[w,cue]
    return (ep.TERMS[1-ep.TERMS.index(gold)] if noise.random() < error else gold)


def select(policy, offers, budget, state, traffic, epoch, snapshot, rng):
    if policy not in ARMS + MEMORIES:
        raise ValueError('unknown policy')
    if policy == 'silent':
        return ()
    if policy in PLANNERS + MEMORIES:
        value = state.estimate(traffic.estimate(), quality=policy != 'no_quality',
                               split=policy != 'no_channel',
                               memory=policy if policy in MEMORIES else 'all')
        return allocate(offers, budget, value, snapshot=snapshot, ratio=policy in ('ratio', *MEMORIES))
    # No reviews, requests or teacher answers arrive inside this allocation.
    # Older selectors rank individual affordable questions on the same ledger.
    order = list(offers)
    if policy == 'random':
        rng.shuffle(order)
    else:
        forecast = state.credit.forecast(epoch)
        freq = traffic.estimate()
        def rank(o):
            priority = (forecast(o.need.world)[1] if policy == 'credit' else
                        freq[o.need.world] if policy in ('periods','latest') else 0)
            return -priority, -o.need.count, o.key
        order.sort(key=rank)
    result = []
    for o in order:
        if o.price <= budget:
            result.append(o)
            budget -= o.price
    return tuple(result)


def play(root, group, policy, seed, *, capture=None):
    branch = initial()
    traffic = Traffic(branch, 'latest' if policy in ('recent','latest') else 'periods')
    state = Returns(ep.SCOPE, CHANNELS)
    pending = defaultdict(list)
    counters = Counter(first=0, corrected=0, skipped=0, unused=0)
    turns = []
    for turn in range(ep.TURNS):
        if turn == ep.BURN:
            raw = state.pack()
            state = Returns.unpack(raw, ep.pin(raw))
            raw = branch.council.pack()
            branch = Workshop(Council.unpack(raw,ep.pin(raw)))
            raw = traffic.pack()
            traffic = Traffic.unpack(raw, ep.pin(raw), branch)
        for review in pending.pop(turn,()):
            state.review(review)
            counters['first' if review.revision == 1 else 'corrected'] += 1
        needs, blocked = branch.survey(ep.SCOPE, ep.queue(seed,turn))
        if blocked or len(needs) != 8:
            raise ArithmeticError('not eight open offers')
        catalog, channels = quotes(seed,turn), index(turn)
        offers = tuple(Offer(n, catalog[n.world,n.cue][0], channels[n.cue],
                             catalog[n.world,n.cue][1]) for n in needs)
        plan = select(policy, offers, LIMIT, state, traffic, turn, branch.pin,
                      ep.source(seed,turn,24))
        if (len({x.key for x in plan}) != len(plan) or any(x not in offers for x in plan)
                or sum(x.price for x in plan)>LIMIT):
            raise ArithmeticError('illegal selection')
        issued = {}
        for o in plan:
            w, q = o.key
            before = branch.pin
            answer = outcome(seed,turn,group,w,q,o.source)
            branch = branch.revise(before, ep.SCOPE, w, o.source, q, 1, answer)
            trial = Trial(ep.SCOPE, turn, before, branch.pin, w, q)
            state.register(trial,o.source,o.channel)
            issued[w,q] = trial.key

        usage = list(visits(seed,turn,group,5))
        texts = ['einsatz '+ep.ROOTS[w] for w,_ in usage]
        if traffic.observe(branch,ep.SCOPE,turn,texts):
            raise ArithmeticError('unresolved usage')
        routed = [(branch.council.school.router.route(text)[0],channels[q])
                  for text,(_,q) in zip(texts,usage,strict=True)]
        state.observe(turn,routed)
        targets = ep.labels(seed,turn)
        for (w,q), count in Counter(usage).items():
            decision = branch.council.ask(ep.SCOPE,'einsatz '+ep.ROOTS[w],q,*ep.TERMS)
            if (decision.answer is not None) != ((w,q) in issued):
                raise ArithmeticError('inconsistent use')
        draws = ep.source(seed,turn,25)
        used = Counter(usage)
        for w,q in sorted(catalog):
            draw = draws.random()
            if (w,q) not in issued:
                continue
            if draw < .25:
                counters['skipped'] += 1
                continue
            actual = branch.council.ask(ep.SCOPE, 'einsatz '+ep.ROOTS[w], q,*ep.TERMS).answer
            n = used[w,q]
            counters['unused'] += int(not n)
            good, bad = (n,0) if actual == targets[w,q] else (0,n)
            key = issued[w,q]
            if n and draw < .375:
                pending[turn+1].append(Review(key,1,turn+1,bad,good))
                pending[turn+3].append(Review(key,2,turn+3,good,bad))
            else:
                pending[turn+1].append(Review(key,1,turn+1,good,bad))
        turns.append([branch.pin, [o.key for o in plan]])
    raw = branch.council.pack()
    if capture is not None:
        capture(raw, state.pack())
    if root is not None:
        dest = root/ep.pin(raw)
        if not dest.exists():
            with dest.open('xb') as f:
                f.write(raw)
    run = dict(seed=seed, policy=policy, group=group, turns=turns, state=ep.pin(state.pack()),
               journal=len(state.pack()), traffic=len(traffic.pack()), reviews=counters,
               pending=sum(map(len,pending.values())))
    return dict(run, binding=ep.pin(ep.encode(run)))


def train(root,seeds,groups_to_run=GROUPS,policies=ARMS):
    root.mkdir(exist_ok=False)
    groups = {}
    for g in groups_to_run:
        groups[g] = {}
        for arm in policies:
            groups[g][arm] = [play(root,g,arm,seed) for seed in seeds]
            print('trained',g,arm,len(seeds),flush=True)
    (root/'trained.json').write_bytes(ep.encode(groups))


def evaluate_one(root, group, arm, seed, row, reader, *, event_seed=SEEDS.start):
    payload = dict(row)
    binding = payload.pop('binding')
    if (binding != ep.pin(ep.encode(payload)) or
            (row['seed'],row['policy'],row['group']) != (seed,arm,group)
            or len(row['turns']) != ep.TURNS):
        raise ValueError('mismatched assignment')
    # A self-declared hash would also bind a relabelled control or invented
    # counters. Reconstruct the training decisions before using any exam data.
    if ep.encode(play(None, group, arm, seed)) != ep.encode(row):
        raise ValueError('assignment differs from training replay')
    last = row['turns'][-1][0]
    if len(last)!=64 or any(c not in 'abcdef0123456789' for c in last):
        raise ValueError('invalid model')
    final = Workshop(Council.unpack((root/last).read_bytes(),last)).council
    history = final.school.history
    start = initial()
    if history[:4] != start.council.school.history:
        raise ValueError('changed original')
    n = 4
    metrics = Counter(right=0,wrong=0,open=0,old=0,spent=0,bought=0,errors=0,
                      early_spend=0,early_bought=0,early_errors=0,events=0)
    choices, trajectory = [], []
    for turn,(stamp,keys) in enumerate(row['turns']):
        keys = [tuple(k) for k in keys]
        choices.append(keys)
        catalog = quotes(seed,turn)
        if len(set(keys)) != len(keys) or not set(keys)<=catalog.keys():
            raise ValueError('invalid selection')
        cost = sum(catalog[k][1] for k in keys)
        if cost>LIMIT:
            raise ValueError('excessive cost')
        truth = ep.labels(seed,turn)
        errors = 0
        for key in keys:
            w, q = key
            teacher = catalog[key][0]
            given = outcome(seed,turn,group,w,q,teacher)
            if history[n] != (w, teacher, q, 1, given):
                raise ValueError('mismatched charge')
            errors += int(given != truth[key])
            n += 1
        c = Council.from_school(replace(start.council.school,history=history[:n]))
        if ep.pin(c.pack()) != stamp:
            raise ValueError('snapshot and lesson history diverge')
        if turn < ep.BURN:
            metrics.update(early_spend=cost,early_bought=len(keys),early_errors=errors)
            continue
        metrics.update(spent=cost,bought=len(keys),errors=errors)
        for w,q in catalog:
            out = c.ask(ep.SCOPE,ep.ROOTS[w],q,*ep.TERMS)
            if (out.answer is not None) != ((w,q) in keys):
                raise ValueError('unpaid or missing role')
        for j,w in enumerate(ep.WORLDS):
            old = c.ask(ep.SCOPE,ep.ROOTS[w]+' vertraut','old',*ep.TERMS)
            metrics['old'] += int(old.answer == ep.TERMS[j%2])
        for q in ep.cues(turn):
            for text in ('unbekannt','seminar orbital','herd anleger'):
                if c.ask(ep.SCOPE,text,q,*ep.TERMS).answer is not None:
                    raise ValueError('unsupported activation')
        net = 0
        for i,(w,q) in enumerate(visits(seed,turn,group,77)):
            out = c.ask(ep.SCOPE,'pruefung '+ep.ROOTS[w],q,*ep.TERMS)
            k = 'right' if out.answer == truth[w,q] else 'open' if out.answer is None else 'wrong'
            metrics[k] += 1
            net += {'right':1,'open':0,'wrong':-4}[k]
            if seed == event_seed:
                obs = ep.event(reader,c,w,q,truth[w,q],i)
                if obs != {'right':'hit','open':'absent','wrong':'wrong'}[k]:
                    raise ArithmeticError('event and lexical outcome differ')
                metrics['events'] += 1
        trajectory.append(net)
    if n != len(history) or metrics['old'] != 40:
        raise ValueError('unaccounted lessons or lost control')
    return dict(metrics, seed=seed, trajectory=trajectory, net=sum(trajectory), model=last,
                choices=ep.pin(ep.encode(choices)), **{k:row[k] for k in
                ('journal','traffic','state','reviews','pending','binding')})


def evaluate(root,host,seeds):
    import coverage11ef4 as cover
    model = cover.ef.recipient(host).model
    data = json.loads((root/'trained.json').read_bytes())
    if set(data)!=set(GROUPS) or any(set(g)!=set(ARMS) for g in data.values()):
        raise ValueError('incomplete controls')
    groups = {}
    for g in GROUPS:
        arms = {}
        for arm in ARMS:
            rows = [evaluate_one(root,g,arm,i,r,model)
                    for i,r in zip(seeds,data[g][arm],strict=True)]
            values = [r['net'] for r in rows]
            stats = {k:mean(r[k] for r in rows) for k in
                     ('net','right','wrong','open','spent','bought','errors')}
            arms[arm] = dict(stats, sd=pstdev(values),low=min(values),high=max(values),runs=rows)
        groups[g] = arms
        print(g, {a:v['net'] for a,v in arms.items()})
    aggregate = {a:mean(groups[g][a]['net'] for g in GROUPS if g!='neutral') for a in ARMS}
    return dict(schema='vw-ev-1',published=0,budget=LIMIT,seeds=list(seeds),groups=groups,
                mean=aggregate, passed=seeds==SEEDS and aggregate['joint']>max(aggregate[a] for a in BASIC),
                beats_ratio=seeds==SEEDS and aggregate['joint']>aggregate['ratio'])


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('stage', choices=('train','run','replay'))
    p.add_argument('--out', required=True,type=Path)
    p.add_argument('--host',type=Path)
    p.add_argument('--smoke',action='store_true')
    args=p.parse_args()
    seeds = SEEDS[:1] if args.smoke else SEEDS
    if args.stage=='train':
        train(args.out,seeds)
    else:
        raw = ep.encode(evaluate(args.out,args.host,seeds))+b'\n'
        path = args.out/'value.json'
        if args.stage == 'run':
            with path.open('xb') as f:
                f.write(raw)
        elif path.read_bytes()!=raw:
            raise ArithmeticError('changed evaluation')
        print(ep.pin(raw))
