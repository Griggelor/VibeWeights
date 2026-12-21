"""Estimate local effects from comparisons. Transfer through a supplied event interface."""
from itertools import product
from operator import ge, gt, le, lt
import re

from .alignment11n import Binding
from .curriculum11n import words
from .school10 import require

TESTS = (ge, gt, le, lt)


def event(text, meanings):
    verbs = words(text)
    if not verbs or not text.startswith("Ein Sensor meldet") or any(w not in meanings for w in verbs):
        return None
    numbers = list(map(int, re.findall(r"\d+", text)))
    levels = [(numbers[1+2*i], meanings[w], numbers[2+2*i], None)
              for i, w in enumerate(verbs)]
    levels[-1] = (*levels[-1][:3], numbers[-2])
    return numbers[0], levels, numbers[-1]


def transition(params, old, size, sign):
    a, b, c, d, e = params
    return a*old + b*size + c*sign + d*size*sign + e


class Dynamics:
    """Keep all consistent effects, separately for both values of the observed reason.

    The same final comparison must be plausible under both conditions. No oracle
    provides the numerical state. Unidentified effects may only speak by agreement.
    """

    def __init__(self):
        self.guards = list(range(len(TESTS)))
        self.options = [[list(product((-1, 0, 1), repeat=5)) for _ in range(2)] for _ in TESTS]
        self.checks = self.seen = self.gain = self.trials = 0

    def state(self):
        return vars(self)

    def predict(self, episode, *, carry=True):
        if episode is None or not self.guards:
            return None
        signal, steps, goal = episode
        require(steps, "missing event")
        result = set()
        for guard in self.guards:
            first = int(TESTS[guard](signal, steps[0][0]))
            for test, cells in enumerate(self.options):
                if not all(cells):
                    continue
                value = signal
                for threshold, sign, size, start in steps:
                    reason = int(TESTS[guard](value, threshold))
                    old = value if start is None else start
                    outcomes = {transition(p, old, size, sign) for p in cells[reason]}
                    if len(outcomes) != 1:
                        return None
                    value = outcomes.pop() if carry or start is not None else old
                result.add((int(TESTS[test](value, goal)), first))
        return result.pop() if len(result) == 1 else None

    @property
    def enabled(self):
        return self.checks >= 16 and self.gain > 0

    def observe(self, episode, labels, baseline):
        signal, steps, target = episode
        require(len(steps) == 1, "transfer example cannot teach")
        boundary, sign, amount, old = steps[0]
        require(old is not None and sign in (-1, 1), "invalid observation")
        answer, reason = labels
        # Compare on a new case before touching the candidate sets.
        guess = self.predict(episode)
        if guess is not None:
            self.checks += 1
            self.gain += int(guess == labels) - int(baseline == labels)
        self.seen += 1
        self.guards = [i for i in self.guards if TESTS[i](signal, boundary) == reason]
        for test, cells in enumerate(self.options):
            if all(cells):
                self.trials += len(cells[reason])
                cells[reason] = [p for p in cells[reason]
                                 if TESTS[test](transition(p, old, amount, sign), target) == answer]


class Sequence(Binding):
    def __init__(self, *args):
        super().__init__(*args)
        self.dynamics = Dynamics()

    def state(self):
        return dict(super().state(), dynamics=self.dynamics.state())

    def restore_extra(self, state):
        for key in vars(self.dynamics):
            setattr(self.dynamics, key, state["dynamics"][key])

    def teach(self, row):
        text, a, b = row
        episode = event(text, self.meanings)
        if episode is not None:
            baseline = tuple(int(p >= .5) for p in self.forecast(text)[0])
            self.dynamics.observe(episode, (a, b), baseline)
        super().teach(row)

    def alternatives(self, text):
        output = self.forecast(text)
        if output is None:
            return None
        base = tuple(int(p >= .5) for p in output[0])
        episode = event(text, self.meanings)
        results = {"binding": base}
        for name, carry in (("carry", True), ("cut", False)):
            guess = self.dynamics.predict(episode, carry=carry) if self.dynamics.enabled else None
            results[name] = guess if guess is not None else base
        return results
