"""Receiver-only filtering of FZ weights. The exam is opened after head-only replay."""
from random import Random
import sys

from vibeweights import filter11ga as ga, partial11fz as transfer
from vibeweights.assess11fa import encode, pin
from vibeweights.meaning11ft import ACTIONS, fit

if __package__:
    from . import partial11fz as fz
else:
    import partial11fz as fz

ft = fz.ft
STARTS = range(13001,13025)
ARMS = ('before','local','table','full','pooled','filtered')
STAGES = ('local','first','second','later')


def lessons(host, roles, seed, stage, world):
    # Disjoint sets of FT objects. Each block has two reports per activity.
    offset = 4*STAGES.index(stage)
    source = ft.bind(host,[seed,stage,world])
    rng = Random(f'fz-paid-{stage}-{seed}')
    draws = Random(f'fz-scene-{stage}-{seed}')
    records = []
    for i in range(8):
        j = i%4
        anchor = ft.ANCHORS[i//4]
        item = ft.TRAIN[offset+j]
        hint = fz.WORDS[j]+' '+fz.TIMES[j//2]
        flip = world=='opposite' or (world=='mixed' and j<2)
        hot = j%2 ^ ((seed//2)%2) ^ flip ^ (draws.randrange(8)==0)
        truth = tuple(draws.randrange(4) != 0 for _ in ACTIONS)
        action = rng.choice(ACTIONS)
        right,_,_,charge = fz.apply_one(source,(anchor,item,hint,hot,truth),roles[anchor],action,False)
        ft.require(charge==2,'missing contact')
        records.append((hint,action,right))
    ft.require(len(records)==8,'lesson count')
    return tuple(records)


def prepare(host, roles, seed, world, donor):
    initial = lessons(host,roles,seed,'local',world)
    prior = fit(initial)[0]
    requested = transfer.request(prior,fz.WORDS,2)
    # This is the only donor read. The later decisions use the two delivered values.
    message = transfer.packet(donor,requested)
    start = transfer.Receiver(transfer.rows(prior),owner=f'ga-{seed}-{world}')
    actual = start.add('A',requested,message,start.approval('A',message))
    delivered = dict(actual.updates[0][1])
    first,second = (lessons(host,roles,seed,s,world) for s in STAGES[1:3])
    local,pairs = fit(initial+first+second)
    table = {w:ACTIONS.index(pairs[tuple(sorted((w,fz.TIMES[j//2])))]) for j,w in enumerate(fz.WORDS)}
    base = transfer.Receiver(transfer.rows(local), owner=start.owner)
    direct,_ = ga.filter_weights(delivered,first,second,pooled=True)
    filtered,scales = ga.filter_weights(delivered,first,second)
    heads = [start.head(),base.head(),encode(['ft-table-1',transfer.rows(table)])]
    for values in (delivered,direct,filtered):
        merged,_ = fz.import_words(base,values,requested,'A')
        heads.append(merged.head())
    more = lessons(host,roles,seed,'later',world)
    new = fit(more)[0]
    updated,_ = fz.import_words(merged,new,tuple(new),'local-2')
    raw = updated.pack()
    after = transfer.Receiver.restore(raw,pin(raw)).remove('A')
    expected = fit(initial+first+second+more)[0]
    ft.require(after.head()==transfer.Receiver(transfer.rows(expected)).head()
               and merged.remove('A').head()==base.head(), 'lost subsequent learning')
    job = ([(h.decode(),pin(h)) for h in heads],
           [fz.TIMES[1-j//2]+' '+w for j,w in enumerate(fz.WORDS)]*4)
    info = [len(message),[[w,delivered[w],direct[w],scales[w],filtered[w]] for w in requested]]
    return job,info


def evaluate(host, roles, seed, world, plans, hints):
    school = ft.bind(host,[seed,'exam',world])
    cases = list(fz.scene(seed,'exam',world))
    ft.require([c[2] for c in cases]==hints,'different test order')
    outputs = []
    for plan in plans:
        results = [fz.apply_one(school,c,roles[c[0]],a,True) for c,a in zip(cases,plan,strict=True)]
        outputs.append(results)
    totals = []
    for i,results in enumerate(outputs):
        right,lost,silent,cost = map(sum,zip(*results,strict=True))
        ft.require(right+lost+silent==80 and cost==32,'unequal costs')
        # The two actions cover disjoint statements; unchanged actions give identical uses.
        changed = [j for j,a in enumerate(plans[i]) if a!=plans[1][j]]
        gained = sum(results[j][0] for j in changed)
        dropped = sum(outputs[1][j][0] for j in changed)
        ft.require(right - gained + dropped == sum(r[0] for r in outputs[1]),'gain mismatch')
        totals.append([right,lost,silent,cost,gained,dropped])
    return totals


def run(starts=STARTS):
    hosts = [ft.restore(ft.snapshot(reverse)) for reverse in (False,True)]
    old = [fz.protected(h) for h in hosts]
    jobs,rows = [],[]
    def roles(seed):
        return dict(zip(ft.ANCHORS,ft.fh.TERMS[::-1] if seed%2 else ft.fh.TERMS))
    for seed in starts:
        host = hosts[seed%2]
        donor,_ = fz.learn(host,roles(seed),seed,'donor')
        for world in fz.WORLDS:
            job,info = prepare(host,roles(seed),seed,world,donor)
            jobs.append(job)
            rows.append([seed,world,*info])
    decisions,digest = fz.restart(jobs)
    isolated,_ = fz.restart([([heads[-1]],hints) for heads,hints in jobs])
    for row,plans,(_,hints),single in zip(rows,decisions,jobs,isolated,strict=True):
        seed,world = row[:2]
        ft.require(single==[plans[-1]],'cross-arm dependency')
        row.append(evaluate(hosts[seed%2],roles(seed),seed,world,plans,hints))
    ft.require(old==[fz.protected(h) for h in hosts],'changed FH answer')
    summary = {}
    for world in fz.WORLDS:
        diffs = {}
        for i,arm in enumerate(ARMS[1:-1],1):
            values = [r[-1][-1][0]-r[-1][i][0] for r in rows if r[1]==world]
            diffs[arm] = [sum(values),sum(v>0 for v in values),sum(v<0 for v in values)]
        summary[world] = dict(diffs=diffs,passed=all(d>0 and w>l for d,w,l in diffs.values()))
    return dict(schema='vw-ga-1',arms=ARMS,fields=['right','lost','silent','contacts','gained','dropped'],
                costs=dict(donor=64,local=48,later=16),replay=digest,rows=rows,summary=summary,
                passed=all(v['passed'] for v in summary.values()))


if __name__=='__main__':
    if sys.argv[1:]:
        raise SystemExit('usage: filter11ga.py')
    print(encode(run()).decode())
