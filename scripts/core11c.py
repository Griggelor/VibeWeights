"""Matched PT11C switch lessons, bound JSON restarts and causal replay.

The offline host trusts the checkpoint receipt kept separately from its payload.
No exam data or teacher labels are passed to the selector.
"""
from copy import deepcopy
import json
import math

from inquiry11c import MODES, choose
from trial_rates07 import rng, step
from vibeweights.school10 import digest, encode, require

VERSION = "pt11c-v1"
RATES = (1., .1, .01, 0.)
ROUNDS = 24


def pools(seed):
    r = rng(VERSION, "teach", seed)
    for _ in range(ROUNDS):
        yield [tuple(r.uniform(-1, 1) for _ in range(3))+(1.,) for _ in range(32)]


def drift(start, model):
    def core(m):
        return [v for row in m["shared"] for v in row]
    return dict(shared=math.dist(core(start), core(model)),
                switch=math.dist(start["heads"]["switch"], model["heads"]["switch"]))


class _Course:
    def __init__(self, start, seed, rate, mode, inventory):
        require(type(seed) is int and type(rate) in (float, int) and rate in RATES
                and mode in MODES, "invalid course")
        self.start, self.rate, self.mode = start, float(rate), mode
        self.menu = list(pools(seed))
        offered = {x for pool in self.menu for x in pool}
        require(len(self.menu) == ROUNDS and len(offered) == ROUNDS*32 and
                offered.isdisjoint(inventory), "repeated or reserved signal")
        self.origin = digest([VERSION, seed, self.rate, mode, start, self.menu])

    def restore(self, checkpoint, n):
        payload, stamp = checkpoint
        require(stamp == digest([self.origin, n, payload]), "damaged or stale checkpoint")
        model, events = json.loads(payload)
        require(len(events) == n, "wrong checkpoint boundary")
        require(model["heads"].keys() == self.start["heads"].keys() and
                all(head == self.start["heads"][name] for name, head in model["heads"].items()
                    if name != "switch"), "inactive head changed")
        if self.rate == 0:
            require(model["shared"] == self.start["shared"], "frozen core changed")
        return model, events

    def run(self, intervention="clean", resume=None):
        """A single fault or withdrawal concerns the first selection in round nine."""
        require(intervention in ("clean", "flip", "withdraw"), "invalid intervention")
        if resume is None:
            model, events = deepcopy(self.start), []
            checkpoints = {}
        else:
            model, events = self.restore(resume, 8)
            checkpoints = {8:resume}
        for n in range(len(events)+1, ROUNDS+1):
            pool = self.menu[n-1]
            view, candidates = deepcopy(model), pool.copy()
            indices = choose(view, candidates, self.mode)
            require(view == model and candidates == pool, "selector modified inputs")
            require(type(indices) is list and len(indices) == 8 and
                    all(type(i) is int and 0 <= i < 32 for i in indices) and
                    indices == sorted(set(indices)), "invalid selection")
            labels = []
            for i in indices:
                x = pool[i]
                if n == 9 and i == indices[0] and intervention == "withdraw":
                    labels.append(None)
                    continue
                a, b, c, _ = x
                y = int(5*a - 7*b + 3*c > 0)
                if n == 9 and i == indices[0] and intervention == "flip":
                    y = 1-y
                labels.append(y)
                step(model, "switch", (x, y), self.rate, 1.)
            events.append([indices, labels])
            if n in (8, ROUNDS):
                payload = encode([model, events])
                checkpoints[n] = (payload, digest([self.origin, n, payload]))
                # Continue from newly decoded weights, never the pre-save object.
                restored = self.restore(checkpoints[n], n)
                require(restored == (model, events), "restart mismatch")
                model, events = restored
        return checkpoints


def train(start, seed, rate, mode, inventory):
    course = _Course(start, seed, rate, mode, inventory)
    checkpoints = course.run()
    states = {}
    for n in (8, ROUNDS):
        states[n], events = course.restore(checkpoints[n], n)
    updates = sum(y is not None for _, labels in events for y in labels)
    require(updates == 192, "wrong teaching dose")
    log = dict(origin=course.origin, receipt=checkpoints[ROUNDS][1],
               selections=digest([row for row, _ in events]),
               cost=dict(forwards=sum(map(len, course.menu)), updates=updates),
               direction_checks=ROUNDS*84 if mode == "diverse" else 0,
               drift={str(n):drift(start, model) for n, model in states.items()},
               restart_equal=True, inactive_equal=True)
    return states, log


def repair(start, seed, inventory):
    """Fork before contamination. Re-select each later batch from its own model."""
    course = _Course(start, seed, .1, "uncertain", inventory)
    bad = course.run("flip")
    original, old = course.restore(bad[ROUNDS], ROUNDS)
    corrected = course.run("clean", bad[8])
    withdrawn = course.run("withdraw", bad[8])
    require(corrected == course.run() and withdrawn == course.run("withdraw"),
            "replay differs from independent retraining")
    fixed, new = course.restore(corrected[ROUNDS], ROUNDS)
    omitted, removed = course.restore(withdrawn[ROUNDS], ROUNDS)
    require(original != fixed and omitted != fixed and old[8][0] == new[8][0] == removed[8][0]
            and old[8][1][0] == 1-new[8][1][0] and removed[8][1][0] is None,
            "ineffective intervention")
    changed = sum(a[0] != b[0] for a, b in zip(old, new, strict=True))
    return dict(round=9, index=new[8][0][0], replayed=16, saved=8, changed_rounds=changed,
                exact_retrain=True, exact_withdrawal=True, receipt=corrected[ROUNDS][1],
                withdrawn_updates=191, bad_receipt=bad[ROUNDS][1],
                withdrawn_receipt=withdrawn[ROUNDS][1])
