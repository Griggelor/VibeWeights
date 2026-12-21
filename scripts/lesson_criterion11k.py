"""K6. Distinguish the window used to choose from the time used to learn."""
from math import fsum

from lesson11k import policy, review, predict, propose, batch
from vibeweights.criterion11k import Criterion
from vibeweights.school10 import require, digest

VERSION = "pt11k6-v1"
MODES = ("learned", "raw", "instant", "lag4", "lag8", "scalar")
DELAYS = (1, 4, 8)
FIXED = {"raw": 1, "instant": 1, "lag4": 4, "lag8": 8}


class Evaluator:
    @staticmethod
    def accept(version, mode):
        return version == VERSION and mode in MODES

    def __init__(self, base, mode):
        require(mode in MODES, "bad control")
        self.base, self.mode = base, mode
        self.judge = Criterion()
        self.pending, self.history = [], []

    def duration(self, surprise):
        if self.mode in FIXED:
            return FIXED[self.mode]
        return policy.plan(DELAYS, (0.,), self.history, surprise, price=0.)[0]

    def evaluate(self, losses, latest, surprise, phase, counts, n):
        if self.mode == "raw":
            return {}, losses
        features = {}
        for k, loss in losses.items():
            features[k] = (loss,) if self.mode == "scalar" else (
                loss, latest[k], surprise, float(phase), counts.get(k, 0)/n,
                float(k == "keep"), float(k == "recall"))
        return features, {k: self.judge.predict(v) for k, v in features.items()}

    def observe(self, delay, features, scores, options, surprise, audit, check):
        # Store only frozen candidates and checks that have actually arrived.
        measured, trained = [], 0
        if self.mode != "raw":
            self.pending.append((delay, features, options, surprise, []))
        for duration, vectors, frozen, previous, results in self.pending:
            results.append({} if None in check else {
                k: review.assess(predict(self.base, s[1:], audit), check) for k, s in frozen.items()})
            def average(k, length):
                return fsum(r[k] for r in results[:length])/length
            if len(results) == duration and all(results):
                for k, vector in vectors.items():
                    self.judge.observe(vector, average(k, duration))
                    trained += 1
            if len(results) == max(DELAYS)+1:
                feedback = {}
                if all(results):
                    for d in DELAYS:
                        best = min(frozen, key=lambda k: round(average(k, d), 12))
                        feedback[d, 0.] = results[-1][best]
                        measured.append(results[-1][best])
                self.history.append((previous, feedback))
        self.pending = [item for item in self.pending if len(item[-1]) <= max(DELAYS)]
        return dict(delay=delay, scores=scores, trained=trained, centers=len(self.judge.units),
                    audit=measured)

    def rebuild(self, seed, version, n, o, states, memory, row, event):
        """Rehydrate the scorer and all pending checks from the authenticated prefix."""
        xs, tests, audit, _ = row
        surprise = event["surprise"]
        options = propose(self.base, version, self.mode, seed, n, o, states[n-1][o],
                          batch(xs, event["labels"]))
        if event["source"] is not None:
            options["recall"] = states[event["source"]][o]
        latest = {k: review.assess(predict(self.base, s[1:], tests), event["probe"])
                  for k, s in options.items()}
        # The serialized JSON map is sorted. Restore the original tie/update order.
        losses = {k: event["loss"][k] for k in options}
        vectors, scores = self.evaluate(losses, latest, surprise, event["phase"], memory.counts, n)
        actual = self.observe(self.duration(surprise), vectors, scores, options, surprise,
                              audit, event["check"])
        require(all(actual[k] == event[k] for k in actual), "inconsistent private scorer")

    def snapshot(self):
        return digest([self.judge.units, self.pending,
                       [(x, list(y.items())) for x, y in self.history]])
