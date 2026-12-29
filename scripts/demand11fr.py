"""Chronological review with a hidden demand schedule and paid teacher calls."""
from collections import Counter
import json
from random import Random

from vibeweights.assess11fa import PRICE, apply, encode, pin
from vibeweights.demand11fr import Demand, direct, finish, initial
from vibeweights.experts11el import Council
if __package__:
    from . import fit11fr as fit
else:
    import fit11fr as fit

fa, fk = fit.fa, fit.fk
ep = fa.ep
STARTS = range(496,528)
DEADLINE = 11
KINDS = ('stable','abrupt','gradual','temporary')
ARMS = ('adaptive','direct','count','clock','early','split','joint','fk')
EXPANDED = ('learned','immediate','half') + ARMS
FIELDS = ('right','wrong','open','lost','rare_right','rare_wrong','rare_open',
          'paid','missing','own','teach','delayed','changed','before_right','before_wrong')
CHANNEL = {cue:j for t in range(ep.TURNS) for j,cue in enumerate(ep.cues(t))}
TOPICS = tuple((w,j) for w in ep.WORLDS for j in (0,1))


def topic(key):
    return TOPICS.index((key[0],CHANNEL[key[1]]))


def prior(state):
    counts = Counter()
    for kind, rows, *_ in json.loads(state.pack())['events']:
        if kind == 'observe':
            for w, channel, n in rows:
                counts[w,fa.ev.CHANNELS.index(channel)] += n
    return tuple(counts[k] for k in TOPICS)


def stream(seed, index, kind, *, reverse_role=True):
    """Only the simulator sees these draws. Select an old cue independently of its label."""
    rng = Random(f'FR-world-{seed}-{index}')
    onset = rng.randint(4,10)
    duration = rng.randint(3,6)
    layout = ep.source(seed,0,12)
    order = list(ep.WORLDS)
    layout.shuffle(order)
    preferred = {w:layout.randrange(2) for w in order}
    def blocks():
        for t in range(20):
            changed = {'stable':0., 'abrupt':float(t >= onset),
                       'gradual':max(0.,min(1.,(t-onset+1)/duration)),
                       'temporary':float(onset <= t < onset+duration)}[kind]
            events = []
            for _ in range(32):
                flip = rng.random() < changed
                w = rng.choices(order,[1,2,5,10] if flip else [10,5,2,1])[0]
                channel = preferred[w] ^ (flip and reverse_role) ^ (rng.random() >= .8)
                events.append((w, ep.cues(rng.randrange(ep.TURNS))[channel]))
            yield tuple(events)
    return (None if kind=='stable' else onset), blocks()


def answer(model, key):
    w, q = key
    return model.ask(ep.SCOPE,'wiederholung '+ep.ROOTS[w],q,*ep.TERMS).answer


class Branch:
    """Append-only purchases. Rebuild on the original Council from receipts."""
    def __init__(self, parent, pool, limit, contact):
        self.parent, self.base, self.pool = parent, pin(parent.pack()), pool
        self.limit, self.contact = limit, contact
        self.actions = None
        self.model = None
        self.replies = {}
        self.failed = False
        self._confirmed = self._stamp()

    def _stamp(self):
        # The host owns the pin separately from the mutable receipt table.
        return (self.pool, self.base, type(self.limit), self.limit, self.actions, self.model,
                pin(encode(sorted(self.replies.items()))))

    def verify(self):
        if self.failed or self._stamp() != self._confirmed or pin(self.parent.pack()) != self.base:
            raise ValueError('discard interrupted or changed working copy')

    def buy(self, actions):
        self.verify()
        if self.actions is not None and any(old != new and (PRICE[old] or not PRICE[new])
                                            for old,new in zip(self.actions,actions,strict=True)):
            raise ValueError('cannot replace a previous decision')
        if any(c.same_origin and a=='check' for c,a in zip(self.pool,actions,strict=True)):
            raise ValueError('dependent check')
        self.failed = True
        paid = dict(self.replies)
        def ask(c,a):
            if c.key not in paid:
                paid[c.key] = self.contact(c,a)
            return paid[c.key]
        model, receipts = apply(self.parent,self.base,self.pool,actions,self.limit,ask)
        if self._stamp() != self._confirmed or pin(self.parent.pack()) != self.base:
            raise ValueError('changed during purchase')
        if len(paid) != sum(bool(PRICE[a]) for a in actions):
            raise ArithmeticError('different purchases')
        raw = model.pack()
        restored = Council.unpack(raw,pin(raw))
        for i,w in enumerate(ep.WORLDS):
            if answer(restored,(w,'old')) != ep.TERMS[i%2]:
                raise ArithmeticError('old anchor lost')
        for c,a,r in zip(self.pool,actions,receipts,strict=True):
            original = answer(self.parent,c.key)
            intended = original if a=='keep' or a=='check' and r is True else r if a=='teach' else None
            if original is None or answer(restored,c.key) != intended:
                raise ArithmeticError('unpaid change')
        self.replies = paid
        self.model, self.actions, self.failed = restored, actions, False
        self._confirmed = self._stamp()


def read_block(iterator,end):
    block = next(iterator,end)
    if (type(block) not in (tuple,list) or len(block) != 32 or
            any(type(k) is not tuple or len(k) != 2 or k[0] not in ep.WORLDS
                or type(k[1]) is not str or k[1] not in CHANNEL for k in block)):
        raise ValueError('incomplete or invalid period')
    return block


def episode(models, seed, group, profile, parent, state, blocks, *, trace=None, forecast=None, reservations=None):
    """Consume one block before the next arrives. No access to its future size or kind."""
    old, extra, head, factors = models
    cases, options = fk.inputs(seed,profile,parent,state)
    split, capped = fk.offers(old,extra,cases,options)
    joint = fk.equal_spend(split,capped)
    budget = sum(map(PRICE.get,split))
    chosen = head.choose(cases,options,split,joint)
    pool = cases+tuple(o.case for o in options)
    topics = tuple(topic(c.key) for c in pool)
    monitor = Demand(prior(state))
    scores = factors.offers(cases,options)
    estimates = dict(adaptive=scores, direct=direct(old,extra,cases,options), count=scores, clock=scores)
    # This map belongs to the evaluator only. No vote or label is passed to the planner.
    seen, branches, pending, changes = {}, {}, {}, {}
    def contact(c,a):
        r = fa.request(seed,group,profile,parent,c,a)
        if seen.setdefault((c.key,a),r) != r:
            raise ArithmeticError('unequal teacher')
        return r
    def open_branch(name, actions):
        branches[name] = Branch(parent,pool,budget,contact)
        branches[name].buy(actions)
        if trace is not None:
            trace.append((0,name,actions))
    for name,actions in [('split',split),('joint',joint),('fk',split if chosen=='split' else joint)]:
        open_branch(name,actions)
    for name in (*estimates,'early'):
        offers = estimates.get(name,scores)
        actions,left = initial(offers,topics,monitor.estimate(),budget,reserve=name!='early')
        open_branch(name,actions)
        if left:
            pending[name] = left
        changes[name] = (left,0)
    future = {}
    if forecast is not None:
        projection = forecast.bind(prior(state))
        future = projection.plans(estimates['direct'],topics,budget)
        for name,(actions,left) in future.items():
            open_branch(name,actions)
            estimates[name] = estimates['direct']
            if left:
                pending[name] = left
            changes[name] = (left,0)
        if reservations is not None:
            reservations.append([budget,future['learned'][1],future['half'][1]])
    alarm, release = None, None
    original, truth, totals, outputs = {}, {}, Counter(), {name:Counter() for name in branches}
    iterator, end = iter(blocks), object()
    for t in range(20):
        if pending and (alarm is not None or t >= DEADLINE):
            for name,left in tuple(pending.items()):
                if name == "clock" and t < DEADLINE:
                    continue
                if name == "adaptive":
                    release = t
                branch = branches[name]
                offers = estimates[name]
                shares = monitor.estimate(count=name in ('count','clock'))
                reference = Demand(prior(state)).estimate()
                if name in future:
                    shares = projection.later(shares)
                    reference = tuple(n/sum(projection.total) for n in projection.total)
                actions = finish(offers,topics,shares,branch.actions,left)
                static = finish(offers,topics,reference,branch.actions,left)
                changes[name] = (left,int(static != actions))
                branch.buy(actions)
                if trace is not None:
                    trace.append((t,name,actions))
                del pending[name]
        block = read_block(iterator,end)
        counts = Counter(block)
        totals.update(counts)
        traffic = [0]*len(TOPICS)
        for k,n in counts.items():
            traffic[topic(k)] += n
            if k not in original:
                original[k] = answer(parent,k)
                truth[k] = fa.current(seed,profile,fa.turn_of(k[1]),k)
            for name,branch in branches.items():
                out = answer(branch.model,k)
                slot = 2 if out is None else int(out != truth[k])
                outputs[name][k,slot] += n
        if monitor.observe(t,tuple(traffic)) and alarm is None:
            alarm = t+1
    if next(iterator,end) is not end:
        raise ValueError("unexpected extra period")
    if pending or pin(parent.pack()) != branches['fk'].base:
        raise ArithmeticError('incomplete or changed original')
    return summarize(branches,outputs,totals,truth,original,cases,budget,changes), alarm, release, int(joint != capped)


def summarize(branches,outputs,totals,truth,original,cases,budget,changes):
    rows = {}
    for name,b in branches.items():
        b.verify()
        stats = Counter()
        for (k,slot),n in outputs[name].items():
            stats[FIELDS[slot]] += n
            if totals[k] <= 2:
                stats[FIELDS[4+slot]] += n
            if original[k] == truth[k]:
                stats['before_right'] += n
                stats['lost'] += n*int(slot != 0)
            elif original[k] is not None:
                stats['before_wrong'] += n
        stats['paid'] = sum(map(PRICE.get,b.actions))
        if stats['paid'] != budget:
            raise ArithmeticError('price difference')
        stats['missing'] = sum(v is None for v in b.replies.values())
        stats['own'] = b.actions[len(cases):].count('check')
        stats['teach'] = b.actions.count('teach')
        stats['delayed'],stats['changed'] = changes.get(name,(0,0))
        rows[name] = [stats[k] for k in FIELDS]
    return rows


def net(row, price=4):
    return row[0]-price*row[1]


def comparisons(starts,names=ARMS):
    out = {}
    for name in names[1:]:
        diff = [net(s['arms'][names[0]])-net(s['arms'][name]) for s in starts]
        out[name] = [sum(diff),sum(sorted(diff)[:-2]),sum(d>0 for d in diff),sum(d<0 for d in diff)]
    return out


def run(seeds=STARTS,*,forecast=None):
    names = ARMS if forecast is None else EXPANDED
    reservations = []
    models = fit.load()
    starts = []
    profiles = {kind:{a:[0]*len(FIELDS) for a in names} for kind in KINDS}
    for seed in seeds:
        order = list(KINDS)*4
        Random('FR-order-'+str(seed)).shuffle(order)
        arms = {a:[0]*len(FIELDS) for a in names}
        events = []
        for g in fa.TEACHING:
            parent,state,_ = fa.history(g,seed)
            for p in fa.PROFILES:
                j = len(events)
                kind = order[j]
                onset,blocks = stream(seed,j,kind)
                rows,alarm,release,fallback = episode(models,seed,g,p,parent,state,blocks,
                                                      forecast=forecast,reservations=reservations)
                events.append([kind,onset,alarm,release,fallback])
                for a,row in rows.items():
                    for target in (profiles[kind][a],arms[a]):
                        for i,n in enumerate(row):
                            target[i] += n
        starts.append(dict(seed=seed,arms=arms,events=events))
    diffs = comparisons(starts,names)
    report = dict(schema='vw-fr-1',published=0,model=fit.DIGEST,fields=FIELDS,starts=starts,
                profiles=profiles,comparisons=diffs,passed=all(d>0 and trim>0 and wins>losses
                for d,trim,wins,losses in diffs.values()))
    if forecast is not None:
        varied = len({row[1] for row in reservations})>1
        changed = sum(row['arms']['learned'][FIELDS.index('changed')] for row in starts)
        report.update(schema='vw-fx-1',forecast=pin(forecast.pack()),reserve=reservations,
                      passed=bool(report['passed'] and varied and changed))
    return report


if __name__ == '__main__':
    print(encode(run()).decode())
