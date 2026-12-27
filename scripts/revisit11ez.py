"""Re-use frozen EV3 purchases, with delayed retractions and a priced second opinion."""
from argparse import ArgumentParser
from collections import Counter
import json
from pathlib import Path
from statistics import mean

if __package__:
    from . import restore11ev2 as bench
else:
    import restore11ev2 as bench
from vibeweights.revisit11ez import choose, reopen, teach

ev = bench.ev
ep = ev.ep
SEEDS, GROUPS, _ = bench.NEW
PRIMARY = ('parent','immediate','mature','random','target')
# Exploratory only. At the end of turn 19 the correction due at the
# beginning of turn 20 has not been consumed, even for age-three lessons.
LATE = ('settled','late_random','late_target')
ARMS = PRIMARY + LATE
LIMIT = 6
PRICE = 2
SOURCE = '26adab645d2cadd814f2c9eb2710b089ef8f75180e223e8e028a3e8db33e76e6'


def reference(path):
    raw = path.read_bytes()
    if ep.pin(raw)!=SOURCE:
        raise ValueError('not the original EV3 report')
    return {g:[{k:r[k] for k in ('model','state','binding','seed')}
               for r in data['shared']['runs']] for g,data in json.loads(raw)['groups'].items()}


def stress(journal, seed):
    state = ev.Returns.unpack(journal,ep.pin(journal))
    rng = ep.source(seed,ep.TURNS,80)
    errors = 0
    for _,_,_,mark in state.lessons():
        if mark and mark.right+mark.wrong and rng.randrange(8)==0:
            state.review(ev.Review(mark.key,mark.revision+1,ep.TURNS,mark.wrong,mark.right))
            errors += 1
    return state.pack(), errors


def second(seed, group, world, cue, teacher):
    turn, i = next((t,i) for t in range(ep.TURNS) for i,q in enumerate(ep.cues(t)) if q==cue)
    if teacher not in ev.TEACHERS or teacher==ev.quotes(seed,turn)[world,cue][0]:
        raise ArithmeticError('same teacher')
    reliable = teacher==ep.source(seed,0,14).choice(ev.TEACHERS)
    current = {'stable':reliable,'swap':not reliable,'recover':True,'collapse':False}[group]
    draw = ep.source(seed,turn,83+2*ep.WORLDS.index(world)+i).random()
    gold = ep.labels(seed,turn)[world,cue]
    return ep.TERMS[1-ep.TERMS.index(gold)] if draw<(1/32 if current else 3/8) else gold


def train_one(ref, group, seed):
    captured = []
    row = ev.play(None,group,'shared',seed,capture=lambda *pair:captured.append(pair))
    (raw, journal), = captured
    parent = ep.pin(raw)
    if (parent,ep.pin(journal),row['binding'],seed)!=(ref['model'],ref['state'],ref['binding'],ref['seed']):
        raise ArithmeticError('different learning history')
    models = {parent:raw}
    result = {}
    for mode in ('regular','stress'):
        evidence, changed = stress(journal,seed) if mode=='stress' else (journal,0)
        views = {delay:reopen(raw,parent,evidence,ep.pin(evidence),delay=delay,price=PRICE)
                 for delay in (1,3,4)}
        arms = {}
        for a in ARMS:
            calls = []
            def answer(w,q,t):
                calls.append((w,q,t))
                return second(seed,group,w,q,t)
            if a=='parent':
                model = raw
                removed = 0
            else:
                view = views[4 if a in LATE else 1 if a=='immediate' else 3]
                removed = len(view.offers)
                rng = ep.source(seed,ep.TURNS,81) if a in ('random','late_random') else None
                plan = (choose(view,evidence,LIMIT,random_order=rng) if a in ('random','target','late_random','late_target')
                        else ())
                model = teach(view,plan,LIMIT,answer).council.pack()
                if len(plan)!=len(calls) or len(calls)*PRICE>LIMIT:
                    raise ArithmeticError('illegal repeat')
            models[ep.pin(model)] = model
            arms[a] = dict(model=ep.pin(model), removed=removed, calls=calls)
        result[mode] = dict(arms=arms,changed=changed,feedback=ep.pin(evidence))
    return dict(seed=seed,group=group,original=parent,conditions=result),models


def train(path,source):
    ref = reference(source)
    path.mkdir(exist_ok=False)
    rows = []
    for group in GROUPS:
        for seed, frozen in zip(SEEDS,ref[group],strict=True):
            row,models = train_one(frozen,group,seed)
            for name,raw in models.items():
                dest = path/name
                if not dest.exists():
                    with dest.open('xb') as f:
                        f.write(raw)
            rows.append(row)
        print('trained',group,flush=True)
    (path/'trained.json').write_bytes(ep.encode(rows))


def score(c, original, seed, group, reader, arm):
    anchor = 0
    for i,w in enumerate(ep.WORLDS):
        anchor += c.ask(ep.SCOPE,'spaeter '+ep.ROOTS[w],'old',*ep.TERMS).answer==ep.TERMS[i%2]
    if anchor!=4:
        raise ArithmeticError('changed old answer')
    metrics = Counter(right=0,wrong=0,open=0,lost=0,repaired=0,new_wrong=0,
                      stopped=0,events=0,old=anchor)
    calls = {(w,q):s for w,q,s in arm['calls']}
    changes = 0
    for turn in range(ep.TURNS):
        labels = ep.labels(seed,turn)
        counts = Counter(ev.visits(seed,turn,group,82))
        for (w,q), truth in labels.items():
            text = 'wiederholung '+ep.ROOTS[w]
            before = original.ask(ep.SCOPE,text,q,*ep.TERMS).answer
            after = c.ask(ep.SCOPE,text,q,*ep.TERMS).answer
            status = 'open' if after is None else 'right' if after==truth else 'wrong'
            metrics[status] += counts[w,q]
            if (w,q) in calls:
                if before is None or after!=second(seed,group,w,q,calls[w,q]):
                    raise ArithmeticError('unpaid change')
            elif after!=before and after is not None:
                raise ArithmeticError('unsupported activation')
            if before!=after:
                changes += int(after is None)
                if before==truth:
                    metrics['lost' if after is None else 'new_wrong'] += 1
                else:
                    metrics['stopped' if after is None else 'repaired'] += 1
            if seed==SEEDS.start:
                for i in (0,1):
                    event = ep.event(reader,c,w,q,truth,i)
                    if event!={'right':'hit','open':'absent','wrong':'wrong'}[status]:
                        raise ArithmeticError('event disagrees')
                    metrics['events'] += 1
    if changes+len(calls)!=arm['removed'] or sum(metrics[k] for k in ('right','wrong','open'))!=640:
        raise ArithmeticError('incorrect masking')
    return dict(metrics,net=metrics['right']-4*metrics['wrong'],seed=seed,
                spent=len(calls)*PRICE,removed=arm['removed'],model=arm['model'])


def evaluate(path,host,source):
    import coverage11ef4 as cover
    reader = cover.ef.recipient(host).model
    ref = reference(source)
    rows = json.loads((path/'trained.json').read_bytes())
    if len(rows)!=len(GROUPS)*len(SEEDS):
        raise ValueError('incomplete cases')
    data = {}
    for j,g in enumerate(GROUPS):
        groups = {m:{a:[] for a in ARMS} for m in ('regular','stress')}
        for index,seed in enumerate(SEEDS):
            r = rows[j*len(SEEDS)+index]
            replay, models = train_one(ref[g][index],g,seed)
            if ep.encode(r)!=ep.encode(replay):
                raise ValueError('different purchases or intervention')
            councils = {pin:ev.Council.unpack((path/pin).read_bytes(),pin) for pin in models}
            for m,condition in r['conditions'].items():
                for a,info in condition['arms'].items():
                    result = score(councils[info['model']],councils[r['original']],seed,g,reader,info)
                    groups[m][a].append(dict(result,changed=condition['changed'],feedback=condition['feedback']))
        data[g] = groups
        print(g, {m:[mean(r['net'] for r in v[a]) for a in ARMS] for m,v in groups.items()},flush=True)
    averages = {m:{a:mean(r['net'] for g in GROUPS for r in data[g][m][a]) for a in ARMS}
                for m in ('regular','stress')}
    regular = averages['regular']
    return dict(schema='vw-ez-1',source=SOURCE,groups=data,mean=averages,published=0,
                hold=regular['mature']>regular['parent'],
                repeat=regular['target']>max(regular['mature'],regular['random']))


if __name__=='__main__':
    p = ArgumentParser(description=__doc__)
    p.add_argument('stage', choices=('train','run','replay'))
    p.add_argument('--out',required=True,type=Path)
    p.add_argument('--host',type=Path)
    p.add_argument('--source',required=True,type=Path)
    args = p.parse_args()
    if args.stage=='train':
        train(args.out,args.source)
    else:
        raw = ep.encode(evaluate(args.out,args.host,args.source))+b'\n'
        path = args.out/'revisit.json'
        if args.stage=='run':
            with path.open('xb') as f:
                f.write(raw)
        elif path.read_bytes()!=raw:
            raise ArithmeticError('changed evaluation')
        print(ep.pin(raw))
