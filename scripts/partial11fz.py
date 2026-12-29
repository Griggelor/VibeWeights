"""Partial transfer of signed reward weights learned through actual FT trials."""
import json
from pathlib import Path
from random import Random
import subprocess
import sys
from tempfile import TemporaryDirectory

CHILD = __name__ == '__main__' and sys.argv[1:] == ['--apply']
if CHILD:
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))

from vibeweights import partial11fz as fz
from vibeweights.assess11fa import encode, pin
from vibeweights.meaning11ft import ACTIONS, fit

if not CHILD:
    if __package__:
        from . import meaning11ft as ft
    else:
        import meaning11ft as ft

STARTS = range(12001,12017)
WORDS = ('wartung','betrieb','diagnose','einsatz')
TIMES = ('heute','morgen')
WORLDS = ('aligned','mixed','opposite')
ARMS = ('local','table','random','swapped','full','selected')


def scene(seed, stage, world):
    rng = Random(f'fz-scene-{stage}-{seed}')
    items = {'donor':ft.TRAIN, 'peer':ft.TRAIN[4:8],
             'local':ft.TRAIN[:4], 'exam':ft.EXAM}[stage]
    for anchor in ft.ANCHORS:
        for i,item in enumerate(items):
            j = i%4
            time = TIMES[(j//2) ^ (stage=='exam')]
            hint = time+' '+WORDS[j] if stage=='exam' else WORDS[j]+' '+time
            flip = world=='opposite' or (world=='mixed' and j<2)
            hot = j%2 ^ ((seed//2)%2) ^ flip ^ (rng.randrange(8)==0)
            truth = tuple(rng.randrange(4) != 0 for _ in ACTIONS)
            yield anchor,item,hint,hot,truth


def apply_one(host, case, role, action, exam):
    anchor,item,hint,hot,truth = case
    ft.observe(host,hint,anchor,item)
    ticket,cost = ft.purchase(host,anchor,item,action,truth)
    texts,targets = zip(*ft.uses(anchor,item,hot,truth,role,exam))
    stats = ft.score([host.apply(t,ticket) for t in texts], targets)
    ft.require(not stats['wrong'] and cost==2, 'invalid release or price')
    return stats['right'],stats['lost'],stats['silent'],cost


def learn(host, roles, seed, stage, world='aligned'):
    school = ft.bind(host, [seed,stage,world])
    rng = Random(f'fz-paid-{stage}-{seed}')
    data, paid = [], 0
    for case in scene(seed,stage,world):
        action = rng.choice(ACTIONS)
        reward,_,_,charge = apply_one(school,case,roles[case[0]],action,False)
        data.append((case[2],action,reward))
        paid += charge
    ft.require(paid==(64 if stage=='donor' else 16),'incorrect lesson cost')
    weights, pairs = fit(data)
    # One known pair per activity. The FT cell means are exactly the
    # empirical activity means used for backoff to an unseen time.
    table = {w:ACTIONS.index(pairs[tuple(sorted((w,TIMES[j//2])))]) for j,w in enumerate(WORDS)}
    return weights,table


def import_words(receiver, source, requested, name):
    payload = fz.packet(source,requested)
    return receiver.add(name,requested,payload,receiver.approval(name,payload)),len(payload)


def prepare(seed, local, table, donor, peer, world):
    base = fz.Receiver(fz.rows(local), owner=f'fz-{seed}-{world}')
    asked = fz.request(local,WORDS,2)
    random = tuple(Random(f'fz-selection-{seed}').sample(WORDS,2))
    switched = dict(zip(asked,(donor[w] for w in reversed(asked))))
    heads = [base.head(), encode(['ft-table-1',fz.rows(table)])]
    costs = []
    for source,words in ((donor,random),(switched,asked),(donor,WORDS),(donor,asked)):
        merged,n = import_words(base,source,words,'A')
        heads.append(merged.head())
        costs.append(n)
    # A and B have overlapping support. Keep the receiver's later update B.
    later,_ = import_words(merged,peer,WORDS,'B')
    standalone,_ = import_words(base,peer,WORDS,'B')
    packed = later.pack()
    restored = fz.Receiver.restore(packed,pin(packed))
    undone = restored.remove('A')
    ft.require(undone.head()==standalone.head() and undone.updates==standalone.updates
               and undone.local==base.local and undone.retired==('A',)
               and merged.remove('A').head()==base.head(), 'lost independent update')
    return heads, [asked, random, costs, len(merged.pack()), len(heads[-1]),
                   int(merged.head()!=base.head()), int(standalone.head()!=base.head())]


def restart(jobs):
    cmd = [sys.executable,'-I','-B','-W','error',str(Path(__file__).resolve()),'--apply']
    with TemporaryDirectory() as root:
        raw = subprocess.check_output(cmd,cwd=root,input=encode(jobs),timeout=60)
    expected = [[fz.predict(h.encode(),p,inputs) for h,p in heads] for heads,inputs in jobs]
    ft.require(raw==encode(expected),'restart mismatch')
    return json.loads(raw),pin(raw)


def protected(host):
    return [host.reader.decide(host.scope,s,host.cue) for s in (
        'ofen probe verlegt','ton probe verlegt','ofen probe vertagt','ofen kohle','ton verpackt')]


def run(starts=STARTS):
    hosts = [ft.restore(ft.snapshot(reverse)) for reverse in (False,True)]
    old = [protected(h) for h in hosts]
    jobs, reports = [], []
    for seed in starts:
        host = hosts[seed%2]
        roles = dict(zip(ft.ANCHORS,ft.fh.TERMS[::-1] if seed%2 else ft.fh.TERMS))
        donor,_ = learn(host,roles,seed,'donor')
        peer,_ = learn(host,roles,seed,'peer')
        for world in WORLDS:
            local,table = learn(host,roles,seed,'local',world)
            heads,info = prepare(seed,local,table,donor,peer,world)
            hints = [TIMES[1-j//2]+' '+w for j,w in enumerate(WORDS)]*4
            jobs.append(([(h.decode(),pin(h)) for h in heads],hints))
            reports.append(dict(seed=seed,world=world,transfer=info))
    # No seed, hidden outcomes, learning examples, provenance log or donor in this process.
    choices,digest = restart(jobs)
    # Isolate the candidate even from the other comparison heads.
    isolated,_ = restart([([heads[-1]],hints) for heads,hints in jobs])
    ft.require(all(x[0]==y[-1] for x,y in zip(isolated,choices,strict=True)), 'cross-arm dependency')
    for record,actions,(_,hints) in zip(reports,choices,jobs,strict=True):
        seed,world = record['seed'],record['world']
        host = ft.bind(hosts[seed%2],[seed,'exam',world])
        roles = dict(zip(ft.ANCHORS,ft.fh.TERMS[::-1] if seed%2 else ft.fh.TERMS))
        cases = list(scene(seed,'exam',world))
        ft.require([c[2] for c in cases]==hints,'unmatched report')
        values = []
        for plan in actions:
            outcomes = [apply_one(host,c,roles[c[0]],a,True) for c,a in zip(cases,plan,strict=True)]
            totals = list(map(sum,zip(*outcomes,strict=True)))
            ft.require(sum(totals[:3])==80 and totals[3]==32,'incomplete exam')
            values.append(totals)
        record['totals'] = values
        record['changed'] = [sum(a!=b for a,b in zip(plan,actions[0])) for plan in actions]
    ft.require([protected(h) for h in hosts]==old,'changed old FH decision')
    summary = {}
    for world in WORLDS:
        results = [r['totals'] for r in reports if r['world']==world]
        differences = {}
        for i,arm in enumerate(ARMS[:-1]):
            delta = [v[-1][0]-v[i][0] for v in results]
            differences[arm] = [sum(delta),sum(d>0 for d in delta),sum(d<0 for d in delta)]
        summary[world] = dict(diffs=differences,passed=all(d>0 and w>l for arm,(d,w,l)
                              in differences.items() if arm!='full'))
    return dict(schema='vw-fz-1',arms=ARMS,fields=['right','lost','silent','contacts'],
                costs=dict(donor=64,peer=16,local=16),replay=digest,rows=reports,
                summary=summary,passed=all(v['passed'] for v in summary.values()))


if __name__=='__main__':
    if CHILD:
        plans = [[fz.predict(h.encode(),p,inputs) for h,p in heads]
                 for heads,inputs in json.load(sys.stdin)]
        sys.stdout.buffer.write(encode(plans))
    elif not sys.argv[1:]:
        print(encode(run()).decode())
    else:
        raise SystemExit('usage: partial11fz.py')
