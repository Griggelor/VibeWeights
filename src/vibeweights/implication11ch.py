"""Laboratory implication head. Observation support is distinct from an UNKNOWN vote."""
from collections import defaultdict, deque
from dataclasses import dataclass
from hashlib import sha256
import re


@dataclass(frozen=True)
class Head:
    """One-hot linear readout. Each row is a vote for NO, UNKNOWN or YES, or absent."""
    weights: bytes

    def __post_init__(self):
        if (type(self.weights) is not bytes or len(self.weights) != 12 or
                any(sum(self.weights[i:i+3]) > 1 for i in range(0, 12, 3))):
            raise ValueError('bad weights')

    @classmethod
    def from_votes(cls, votes):
        if len(votes) != 4 or any(v is not None and (type(v) is not int or abs(v) > 1)
                                  for v in votes):
            raise ValueError('invalid observations')
        return cls(bytes(v == k for v in votes for k in (-1, 0, 1)))

    def step(self, reverse, matches):
        if type(reverse) is not bool or type(matches) is not bool:
            raise ValueError('boolean direction and match required')
        start = 6 * reverse + 3 * matches
        row = self.weights[start:start+3]
        return row[2] - row[0] if any(row) else None

    def seal(self):
        data = b'CH01' + self.weights
        return data + sha256(data).digest()

    @classmethod
    def load(cls, data):
        if (len(data) != 48 or data[:4] != b'CH01' or
                sha256(data[:16]).digest() != data[16:]):
            raise ValueError('bad implication packet')
        return cls(data[4:16])


def from_sensor(sentence):
    """Manual schema binding of the *first* archived subtask. No fallback or second vote."""
    match = re.fullmatch(r'The fan is off, so the sensor (did not overheats|overheated)\.', sentence)
    if not match:
        raise ValueError('unrecognized sensor conclusion')
    polarity = -1 if match[1].startswith('did not') else 1
    return Head.from_votes([None, None, polarity, None])


@dataclass(frozen=True)
class Verdict:
    # None means that propagation found no proof. It is not a proof of independence.
    value: int | None
    conflict: bool
    missing: tuple
    deductions: tuple


def infer(head, edges, facts, query):
    """Signed integer literals. All arguments describe one immutable, consistent scope.

    This is local propagation, not a satisfiability solver. Only reached conflicts
    are detectable. Recompute from the current input after an edit or withdrawal.
    """
    def literal(x):
        if type(x) is not int or x == 0:
            raise ValueError('expected nonzero integer literal')
        return x

    literal(query)
    neighbors = defaultdict(list)
    for left, right in edges:
        neighbors[abs(literal(left))].append((False, left, literal(right)))
        neighbors[abs(right)].append((True, right, left))
    queue = deque(literal(x) for x in facts)
    seen, missing, steps = set(), set(), []
    while queue:
        fact = queue.popleft()
        if -fact in seen:
            return Verdict(None, True, tuple(sorted(missing)), tuple(steps))
        if fact in seen:
            continue
        seen.add(fact)
        for reverse, src, dest in neighbors[abs(fact)]:
            vote = head.step(reverse, fact == src)
            if vote is None:
                missing.add((reverse, fact == src))
            elif vote:
                conclusion = vote * dest
                if conclusion not in seen:
                    steps.append((fact, src, dest, conclusion))
                    queue.append(conclusion)
    result = 1 if query in seen else -1 if -query in seen else None
    return Verdict(result, False, tuple(sorted(missing)), tuple(steps))
