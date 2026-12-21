"""Small single-writer school host. Only trusted, offline adapters run here.

The teacher supplies immutable batches, never exam cases. Model copies are
disposable. A sealed proposal targets one revision of one journal. Receipts
detect errors and stale state, not malicious writers with access to the DB.
"""
from contextlib import contextmanager
from copy import deepcopy
from dataclasses import asdict, dataclass
from hashlib import sha256
import json
import math
from random import Random
import sqlite3


def encode(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def digest(value):
    return sha256(encode(value).encode()).hexdigest()


def require(ok, message):
    if not ok:
        raise ValueError(message)


@dataclass(frozen=True)
class Lesson:
    subject: str
    split: str
    source: str
    rows: tuple  # immutable tuples of (numeric features, binary outcome)

    def verify(self, check, split):
        require(self.split == split and self.source and self.subject, "wrong partition")
        require(type(self.rows) is tuple and len(self.rows) == 8, "eight observations required")
        require(all(type(row) is tuple and len(row) == 2 for row in self.rows),
                "immutable pairs required")
        for features, outcome in self.rows:
            require(type(features) is tuple and features and
                    all(type(x) in (float, int) and math.isfinite(x) for x in features)
                    and type(outcome) is int and outcome in (0, 1)
                    and check(self.subject, features) == outcome, "unsupported label")


@dataclass(frozen=True)
class Proposal:
    parent: str
    source: str
    round: int
    menu: tuple
    probes: tuple

    def validate(self, subjects, verify):
        require(type(self.round) is int and self.round >= 0 and
                type(self.source) is str and self.source, "invalid proposal")
        for split, blocks in (("teach", self.menu), ("probe", self.probes)):
            require(type(blocks) is tuple and tuple(b.subject for b in blocks) == subjects,
                    "invalid subject inventory")
            for block in blocks:
                block.verify(verify, split)
        all_blocks = self.menu + self.probes
        require(len(set(b.source for b in all_blocks)) == len(all_blocks), "repeated source")
        train = {x for b in self.menu for x, _ in b.rows}
        require(not any(x in train for b in self.probes for x, _ in b.rows), "probe contamination")


def _loss(p, y):
    require(math.isfinite(p) and 0 <= p <= 1, "invalid probability")
    return -math.log(max(1.e-15, p if y else 1.-p))


def choose(model, batch, strategy, step, probability, seed, *, diagnosis=None):
    """No final scoring function or evaluation split is visible during choice."""
    menu, n = batch.menu, batch.round
    cost = {"updates": 0, "forwards": 0, "copies": 0, "kept_updates": 0}
    utilities = []
    def fit(rows):
        candidate = deepcopy(model)
        cost["copies"] += 1
        for subject, sample in rows:
            step(candidate, subject, sample)
            cost["updates"] += 1
        return candidate

    def train(block):
        return fit((block.subject, row) for row in block.rows)

    if strategy == "progress":
        copies = [train(b) for b in menu]
        for copy in copies:
            losses = [_loss(probability(copy, b.subject, x), y)
                      for b in batch.probes for x, y in b.rows]
            cost["forwards"] += len(losses)
            utilities.append(-math.fsum(losses) / len(losses))
        # The before-loss is common to all candidates and cancels in ranking.
        index = max(range(len(menu)), key=utilities.__getitem__)
        chosen = copies[index]
    elif strategy == "direct11":
        # Rotate the first subject so that the 4/4/3 imbalance cancels
        # exactly every three rounds. Only eleven distinct examples are fit.
        rows = [(menu[(n+i) % 3].subject, menu[(n+i) % 3].rows[i//3])
                for i in range(11)]
        chosen = fit(rows)
        cost["kept_updates"] = 11
        return chosen, "all", utilities, cost
    elif strategy == "direct":
        # Equal weighted model work. Interleave all subjects, reuse examples
        # only within this round, with the same 24 candidate examples.
        rows = [(b.subject, b.rows[i]) for i in range(8) for b in menu]
        chosen = fit(rows[i % len(rows)] for i in range(60))
        cost["kept_updates"] = 60
        return chosen, "all", utilities, cost
    else:
        if strategy == "remedy":
            if n % 4 == 0:
                for block in batch.probes:
                    losses = [_loss(probability(model, block.subject, x), y) for x,y in block.rows]
                    utilities.append(math.fsum(losses) / len(losses))
                    cost["forwards"] += len(losses)
            else:
                require(isinstance(diagnosis, list) and len(diagnosis) == len(menu) and
                        all(math.isfinite(d) for d in diagnosis), "missing diagnosis")
                utilities = list(diagnosis)
            order = sorted(range(len(menu)), key=utilities.__getitem__, reverse=True)
            index = order[1 if n % 4 == 2 else 0]
        elif strategy in ("old_only", "spaced"):
            # Offset the alternating old sequence by the number of reviews.
            if strategy == "old_only":
                index = n % 2
            else:
                index = 2 if n % 4 == 3 else (n - n//4) % 2
        elif strategy == "cycle":
            index = n % len(menu)
        elif strategy in ("repeat", "new"):
            index = len(menu)-1
        elif strategy == "random":
            index = Random(f"{seed}-{n}").randrange(len(menu))
        elif strategy in ("sparse_margin", "sparse_error"):
            for block in menu:
                probes = []
                for x, y in block.rows[:2]:
                    p = probability(model, block.subject, x)
                    require(math.isfinite(p) and 0 <= p <= 1, "invalid probability")
                    probes.append(abs(p-y) if strategy == "sparse_error" else -abs(p-.5))
                utilities.append(math.fsum(probes) / 2)
                cost["forwards"] += 2
            index = max(range(len(menu)), key=utilities.__getitem__)
        elif strategy == "uncertain":
            for b in menu:
                margins = [abs(probability(model, b.subject, x)-.5) for x, _ in b.rows]
                cost["forwards"] += len(margins)
                utilities.append(-math.fsum(margins) / len(margins))
            index = max(range(len(menu)), key=utilities.__getitem__)
        else:
            raise ValueError("unknown strategy")
        chosen = train(menu[index])
    cost["kept_updates"] = 8
    return chosen, menu[index].subject, utilities, cost


class School:
    """A session has a fixed course, model origin, strategy and cost ceiling."""

    def __init__(self, path, *, course, subjects, initial, strategy, seed, budget, limit):
        require(type(subjects) is tuple and len(set(subjects)) == len(subjects) == 3,
                "three distinct active subjects required")
        require(type(budget) is int and budget > 0 and type(limit) is int and limit > 0,
                "positive budgets required")
        self.subjects, self.strategy, self.seed = subjects, strategy, seed
        self.limit, self.budget = limit, budget
        self.origin = digest([course, subjects, initial, strategy, seed, budget, limit])
        self.db = sqlite3.connect(path)
        try:
            self.db.execute("""CREATE TABLE IF NOT EXISTS lessons10(
                n INTEGER PRIMARY KEY, parent TEXT NOT NULL, payload TEXT NOT NULL,
                model TEXT NOT NULL, stamp TEXT NOT NULL)""")
            self.db.execute("""CREATE TABLE IF NOT EXISTS head10(
                singleton INTEGER PRIMARY KEY CHECK(singleton=1), stamp TEXT NOT NULL)""")
            with self._transaction():
                if not self.db.execute("SELECT 1 FROM lessons10").fetchone():
                    require(not self.db.execute("SELECT 1 FROM head10").fetchone(), "missing journal")
                    self._append(0, self.origin, dict(spent=0), initial)
                self.history()
        except BaseException:
            self.db.close()
            raise

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.db.close()

    @contextmanager
    def _transaction(self):
        require(not self.db.in_transaction, "another transaction active")
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            yield

    def _append(self, n, parent, event, model):
        payload, state = encode(event), encode(model)
        stamp = digest([n, parent, payload, state])
        self.db.execute("INSERT INTO lessons10 VALUES(?,?,?,?,?)", (n, parent, payload, state, stamp))
        self.db.execute("INSERT OR REPLACE INTO head10 VALUES(1,?)", (stamp,))
        return stamp

    def history(self):
        previous, spent, events = self.origin, 0, []
        for i, (n, parent, payload, state, stamp) in enumerate(
                self.db.execute("SELECT * FROM lessons10 ORDER BY n")):
            require(i == n and parent == previous and stamp == digest([n, parent, payload, state]),
                    "invalid school history or changed course")
            row = json.loads(payload)
            if n:
                spent += 2*row["cost"]["updates"] + row["cost"]["forwards"]
                events.append(row)
            require(row["spent"] == spent <= self.budget and n <= self.limit, "invalid expenditure")
            previous = stamp
        require(previous != self.origin, "missing origin")
        require(self.db.execute("SELECT stamp FROM head10").fetchone() == (previous,),
                "missing journal tail")
        return events

    def snapshot(self):
        record = self.db.execute(
            "SELECT * FROM lessons10 ORDER BY n DESC LIMIT 1").fetchone()
        require(record is not None, "missing journal")
        n, parent, payload, state, stamp = record
        require(self.db.execute("SELECT stamp FROM head10").fetchone() == (stamp,),
                "missing journal tail")
        require(stamp == digest([n, parent, payload, state]), "damaged checkpoint")
        return n, stamp, json.loads(state), json.loads(payload)["spent"]

    def confirm(self, proposal, *, current_source, authorized, verify, step, probability):
        with self._transaction():
            n, parent, model, spent = self.snapshot()
            require(proposal.parent == parent and proposal.round == n and n < self.limit,
                    "stale proposal or finished course")
            require(proposal.source == current_source(), "stale evidence")
            require(digest(asdict(proposal)) == authorized, "unauthorized material")
            proposal.validate(self.subjects, verify)
            units = {"progress": 120, "direct": 120, "uncertain": 40,
                     "sparse_margin": 22, "sparse_error": 22, "direct11": 22}.get(self.strategy, 16)
            diagnosis = None
            if self.strategy == "remedy":
                if n % 4 == 0:
                    units += 24
                else:
                    # SQLite rows are one-based after the initial state.
                    # Read only this quartet's original diagnostic receipt.
                    anchor = n - n % 4 + 1
                    records = self.db.execute(
                        "SELECT n,parent,payload,model,stamp FROM lessons10 WHERE n BETWEEN ? AND ? ORDER BY n DESC",
                        (anchor,n)).fetchall()
                    require(len(records) == n-anchor+1, "missing diagnostic records")
                    latest = parent
                    for i, link, payload, state, stamp in records:
                        require(latest == stamp == digest([i, link, payload, state]), "damaged diagnosis")
                        latest = link
                    diagnosis = json.loads(records[-1][2])["utility"]
            require(spent + units <= self.budget, "budget exceeded")
            before = digest(model)
            chosen, subject, values, cost = choose(model, proposal, self.strategy, step,
                                                  probability, self.seed, diagnosis=diagnosis)
            require(units == 2*cost["updates"] + cost["forwards"], "cost mismatch")
            require(before == digest(model) and proposal.source == current_source(),
                    "input changed during evaluation")
            require(digest(asdict(proposal)) == authorized, "changed material")
            receipt = dict(source=proposal.source, proposal=authorized,
                           blocks=[b.source for b in proposal.menu+proposal.probes],
                           selected=subject, utility=values, cost=cost, spent=spent+units)
            return self._append(n+1, parent, receipt, chosen)
