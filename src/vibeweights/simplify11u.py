"""Private selection of a single intervention from paid counterexamples.

The selector never receives world identity, an oracle, or examination data. Its
seven rates are estimated exclusively from confirmed Floor interventions.
"""


def changed(a, b):
    if len(a) != 7 or len(b) != 7:
        raise ValueError('expected seven fields')
    return [i for i in range(7) if a[i] != b[i]]


def isolate(a, b, field):
    if field not in changed(a, b):
        raise ValueError('field must have changed')
    out = list(a)
    out[field] = b[field]
    return tuple(out)


class Selector:
    def __init__(self):
        self.trials = [0] * 7
        self.successes = [0] * 7

    def observe(self, field, original_a, original_b, isolated):
        if not 0 <= field < 7:
            raise ValueError('invalid field')
        # Learn only from original pairs that actually differ in their answer.
        if original_a[0] != original_b[0]:
            self.trials[field] += 1
            self.successes[field] += int(original_a[0] != isolated[0])

    def choose(self, fields):
        if not fields:
            raise ValueError('no eligible intervention')
        return max(fields, key=lambda i: ((self.successes[i] + 1) /
                                          (self.trials[i] + 2), -i))

    def state(self):
        return dict(trials=self.trials[:], successes=self.successes[:])
