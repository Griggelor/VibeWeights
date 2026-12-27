"""Resume a DU lesson plan after correcting one reply in its ordered log."""
from .triad11du import Frame, Head, ORDERS
from .value11ed import ActionSchool


POLICIES = ('fixed', 'random', 'uncertainty', 'expected', 'value')


def _valid(value, bound):
    return type(value) is int and 0 <= value < bound


class Repair:
    """Replay only the affected suffix. The original offer order must be stable.

    The caller supplies the original, trusted query log in insertion order.
    Fixed and seeded random policies are independent of answers, so their
    original order is already the correct plan. Never expose the cache to
    adaptive selectors. A pending question survives pauses and teacher errors.
    """

    def __init__(self, offers, policy, history, index, corrected, *, margin=.25):
        if (policy not in POLICIES or type(history) is not dict
                or not 7 <= len(history) <= len(offers)
                or not _valid(index, len(offers)) or index not in history
                or not _valid(corrected, 6)
                or any(not _valid(i, len(offers)) or not _valid(y, 6)
                       for i, y in history.items())):
            raise ValueError('invalid query log or correction')
        self._offers = tuple(offers)
        self._school = ActionSchool(self._offers, margin)
        self._policy = policy
        self._cache = history.copy()
        self._cache[index] = corrected
        self._anchors = tuple(history)[:6]
        prefix = max(6, list(history).index(index) + 1)
        if policy in ('fixed', 'random') or corrected == history[index]:
            prefix = len(history)
        self._active = dict(list(self._cache.items())[:prefix])
        self._pending = None
        self._used = 0
        self._head = None

    @property
    def pending(self):
        return self._pending

    @property
    def used(self):
        return self._used

    @property
    def path(self):
        return tuple(self._active)

    def advance(self, budget=0, teach=None):
        """Return the completed head, or None at the next uncached question.

        Budget is additional to earlier calls. An attempted query counts even
        if the teacher raises or returns an invalid answer.
        """
        if type(budget) is not int or budget < 0 or (budget and not callable(teach)):
            raise ValueError('expected a nonnegative budget and a teacher if needed')
        while len(self._active) < len(self._cache):
            if self._pending is None:
                if self._policy == 'value':
                    self._pending = self._school.choose(self._active)
                else:
                    self._pending = self._school.ask(self._active, self._anchors,
                                                     lookahead=self._policy == 'expected')
            i = self._pending
            if i in self._cache:
                answer = self._cache[i]
            else:
                if budget == 0:
                    return None
                budget -= 1
                self._used += 1
                answer = teach(i)
                if not _valid(answer, 6):
                    raise ValueError('invalid teacher reply')
            self._active[i] = answer
            self._pending = None
        if self._head is None:
            rows = []
            for i, answer in sorted(self._active.items()):
                f = Frame(('One', 'Two', 'Three'), 'helps', self._offers[i])
                a, b, _ = ORDERS[answer]
                rows.append((f, f.people[a], f.people[b]))
            self._head = Head.fit(rows, margin=self._school.margin)
        return self._head
