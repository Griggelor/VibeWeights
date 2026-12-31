"""Restart a locally learned FT price. No finished classroom is reopened."""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict, dataclass, replace
from itertools import permutations
import json
import os
import subprocess
import sys
from tempfile import TemporaryDirectory
from threading import Barrier
from pathlib import Path

from vibeweights.recover11ib import Price, arrival, ia
if __package__:
    from . import resume11hw as hw
else:
    import resume11hw as hw

hb, journal, encode, pin, require = hw.hb, hw.journal, hw.encode, hw.pin, hw.require
NORMAL = (0, 1, 2, 3)


@dataclass(frozen=True)
class State:
    main: tuple
    probe: tuple
    left: int = 0
    spare: int = 0
    price: Price = Price()


class Course(hw.Course):
    def __init__(self, index):
        require(type(index) is int and 0 <= index < 20)
        self.index = index
        self.group = 740+index  # HB budget sequence. Source sequence is independent.
        self.roster = tuple((4*(748+index)+i, 46500+24*index+6*i) for i in NORMAL)
        self.head, self.model = hb.lab.gg2(), hb.prior.load()
        self.copies = hb.gg.hosts()
        self.protected = [hb.gg.fz.protected(h) for h in self.copies]

    def contract(self):
        return encode(dict(json.loads(super().contract()), schema='vw-price-1', arm='ia-local',
                           probe=[0, 1], withdrawal=4))

    def teach(self, students, price, opening, probe, order):
        # Arrival affects creation, catalog delivery, purchase and application.
        # The roster alone fixes the precedence of equal bids.
        pending = {}
        for i in arrival(order):
            n, root = self.roster[i]
            room = hb.Room(self.copies, n, price.t, self.head, self.model, root=root)
            pending[i] = room, room.menu(students[i], 'flex', None)[0]
        rates = tuple(pending[i][1].quote for i in NORMAL)
        choice, flex = price.order(rates, opening, probe=probe)
        ledger = hb.gy.Budget(rates, opening, choice)
        updated, receipts = {}, {}
        for i, (room, menu) in pending.items():
            ticket, old = ledger.grants[i], students[i]
            charge, s, views = room.buy(menu, ledger, ticket, old, 'flex')
            _, _, f, result = room.use(views[0])
            updated[i] = replace(s, history=s.history+(f,))
            receipts[i] = dict(seed=room.seed, owner=room.owner, offers=room.offers,
                               slot=ticket.slot, charge=charge, lessons=s.lessons[len(old.lessons):],
                               active=views[0], local=views[2], overlay=s.overlay,
                               seen=f.report.seen, counts=f.report.counts, agrees=f.agrees,
                               actions=result[0], right=result[1])
        left = opening-ledger.close()
        require(left >= 0 and self.protected == [hb.gg.fz.protected(h) for h in self.copies])
        return tuple(updated[i] for i in NORMAL), left, rates, flex, [receipts[i] for i in NORMAL]

    def replay(self, students, price, opening, probe, batch):
        rates = []
        for s, r in zip(students, batch['receipts'], strict=True):
            counts = tuple(sum(w == word for w, _, _ in s.lessons) for word in hb.WORDS)
            state = hb.gs.State(hb.lab.values(self.head, s.lessons), counts,
                                tuple(tuple(a) for a in r['offers']), hb.scenario(s.series, price.t)[1])
            rates.append(hb.prior.rate(r['owner'], hb.hb.shortlist(state, self.model)))
        rates = tuple(rates)
        choice, flex = price.order(rates, opening, probe=probe)
        require(encode(choice) == encode([r['slot'] for r in batch['receipts']]))
        # HW verifies each private outcome and GS settlement. Keep any held unit
        # outside that local settlement and restore it for the second period.
        held = int(choice != flex)
        body = encode(dict(t=price.t, opening=opening-held, left=batch['left']-held,
                           receipts=batch['receipts']))
        updated, rest = super()._restore_period(students, price.t, opening-held, body)
        return updated, rest+held, rates, flex, batch['receipts']

    def step(self, state, *, order=NORMAL, withdraw=False, record=None):
        if type(withdraw) is not bool:
            raise ValueError('invalid withdrawal')
        price = state.price.withdraw() if withdraw else state.price
        t = price.t
        row = dict(t=t, withdraw=withdraw)
        def path(name, students, balance):
            opening = balance if t % 2 else hb.limit(self.group, t)
            f = self.teach if record is None else self.replay
            new, left, rates, flex, receipts = f(students, price, opening, name == 'probe',
                                               order if record is None else record[name])
            row[name] = dict(opening=opening, left=left, flex=flex, receipts=receipts)
            return new, left, rates, tuple(s.history[-1].report for s in new)

        main, left, rates, reports = path('main', state.main, state.left)
        probe, spare, alternate = (), 0, ()
        if t < 2:
            probe, spare, other, alternate = path('probe', state.probe, state.spare)
            require(t == 1 or rates == other)
        opening = row['main']['opening']
        row['prediction'] = (ia.predict(ia.features(rates, opening), price.model)
                             if price.model and not t % 2 else None)
        after = price.observe(rates, opening, reports, alternate)
        row['after'] = asdict(after)
        return State(main, probe if t == 0 else (), left, spare if t == 0 else 0, after), encode(row)

    def restore(self, intro, rows):
        try:
            students, _ = super().restore(intro, ())
            state = State(students, students)
            for body in rows:
                record = json.loads(body)
                state, checked = self.step(state, withdraw=record['withdraw'], record=record)
                require(body == checked)
            return state
        except (KeyError, TypeError, IndexError, AttributeError) as error:
            raise ValueError('malformed FT receipt') from error

    def advance(self, path, t, *, order=NORMAL, withdraw=False, checkpoint=None, entered=None):
        def calculate(intro, rows):
            if entered is not None:
                entered(t)
            state = self.restore(intro, rows)
            updated, body = self.step(state, order=order, withdraw=withdraw)
            checked, same = self.step(state, withdraw=withdraw, record=json.loads(body))
            require(checked == updated and body == same)
            return body
        return journal.advance(path, self.contract(), t, calculate, checkpoint=checkpoint)

    def reference(self):
        students = self.initial()
        state = State(students, students)
        rows = []
        for t in range(6):
            if t == 4:
                fork = state
            state, row = self.step(state)
            rows.append(row)
        return self.intro(students), tuple(rows), state, fork


def deliveries(index):
    start = 6*(index % 4)
    return list(permutations(NORMAL))[start:start+6]


def worker(index, path, phase):
    course = Course(index)
    stop, orders = 1+index % 4, deliveries(index)

    def interrupt(point):
        if point == phase:
            os._exit(71 if point == 'before' else 72)

    if phase == 'before':
        for t in range(stop):
            course.advance(path, t, order=orders[t])
    if phase in ('before', 'after'):
        course.advance(path, stop, order=orders[stop], checkpoint=interrupt)
        raise ArithmeticError('checkpoint missed')
    require(phase == 'finish')
    entered = []
    try:
        course.advance(path, stop, entered=entered.append)
    except journal.StalePeriod:
        pass
    else:
        raise ArithmeticError('double payment')
    gate = Barrier(2, timeout=10)

    def contender(_):
        gate.wait()
        try:
            course.advance(path, stop+1, order=orders[stop+1], entered=entered.append)
        except journal.StalePeriod:
            return 0
        return 1
    with ThreadPoolExecutor(max_workers=2) as pool:
        outcomes = sorted(pool.map(contender, range(2)))
        require(outcomes == [0, 1] and entered == [stop+1])
    for t in range(stop+2, 6):
        course.advance(path, t, order=orders[t])
    print(encode(dict(entered=entered, winners=outcomes, stale=stop)).decode())


def correction(course, path, intro, recorded, fork):
    # Branch from the four *confirmed* periods. Copy only their bytes, never
    # the future decisions. The original course and its payments stay intact.
    branch = path.with_suffix('.withdraw.db')
    contract = course.contract()
    journal.create(branch, contract, intro)
    for t, body in enumerate(recorded[:4]):
        journal.advance(branch, contract, t, lambda initial, past: body)
    students = fork.main
    left = hb.limit(course.group, 4)
    for t in (4, 5):
        result = json.loads(course.advance(branch, t, withdraw=t == 4, order=NORMAL[::-1]))
        students, left, expected = hw.Course.teach(course, students, t, left)
        main = dict(result['main'], t=t)
        require(main.pop('flex') == [r['slot'] for r in main['receipts']] and encode(main) == expected)
    initial, rows, tip = journal.read(branch, contract)
    final = course.restore(initial, rows)
    require(initial == intro and rows[:4] == recorded[:4] and final.main == students
            and final.price.retired and not final.price.model and final.left == left)
    return dict(rows=[json.loads(r) for r in rows[4:]], tip=tip)


def experiment(path, index):
    course = Course(index)
    contract = course.contract()
    intro, rows, expected, fork = course.reference()
    journal.create(path, contract, course.intro(course.initial()))
    stop = 1+index % 4
    exits = []
    for phase, code, length in [('before', 71, stop), ('after', 72, stop+1), ('finish', 0, 6)]:
        cmd = [sys.executable, '-B', '-W', 'error']
        if sys.flags.optimize:
            cmd.append('-O')
        cmd.extend([str(Path(__file__).resolve()), '--worker', str(index), str(path), phase])
        child = subprocess.run(cmd, timeout=60, stdout=subprocess.PIPE)
        exits.append(child.returncode)
        require(child.returncode == code)
        initial, recorded, tip = journal.read(path, contract)
        require((initial, recorded) == (intro, rows[:length]))
    race = json.loads(child.stdout)
    require(course.restore(initial, recorded) == expected)
    withdrawn = correction(course, path, initial, recorded, fork)
    return dict(index=index, stop=stop, exits=exits, race=race, arrivals=deliveries(index),
                contract=json.loads(contract), intro=json.loads(initial), tip=tip,
                rows=[json.loads(r) for r in recorded], withdrawn=withdrawn,
                reference=pin(encode([json.loads(intro), [json.loads(row) for row in rows]])))


def summarize(groups):
    rows = [r for g in groups for r in g['rows']]
    def account(batches):
        purchases = [r for b in batches for r in b['receipts']]
        return dict(decisions=len(purchases), paid=sum(r['charge'][2] for r in purchases),
                    lessons=sum(len(r['lessons']) for r in purchases),
                    imports=sum(r['charge'][3] >= 0 for r in purchases),
                    visible=sum(sum(r['counts']) for r in purchases),
                    right=sum(r['right'] for r in purchases))
    predicted = [r for r in rows if r['prediction'] is not None]
    return dict(main=account(r['main'] for r in rows), probe=account(r['probe'] for r in rows if 'probe' in r),
                withdrawn=account(r['main'] for g in groups for r in g['withdrawn']['rows']),
                predicted=len(predicted), positive=sum(r['prediction'] > 0 for r in predicted),
                changed=sum(r['main']['flex'] != [a['slot'] for a in r['main']['receipts']] for r in predicted))


def run():
    with TemporaryDirectory() as d:
        groups = [experiment(Path(d)/f'{i}.db', i) for i in range(4)]
    return dict(schema='vw-price-1', published=0, groups=groups, summary=summarize(groups))


if __name__ == '__main__':
    if len(sys.argv) == 5 and sys.argv[1] == '--worker':
        worker(int(sys.argv[2]), Path(sys.argv[3]), sys.argv[4])
    elif len(sys.argv) == 1:
        print(encode(run()).decode())
    else:
        raise SystemExit('unexpected arguments')
