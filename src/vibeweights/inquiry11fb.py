"""Form minimal contrasts from deferred EW2 decisions on a local copy."""
from collections import Counter
from dataclasses import dataclass
from random import Random

from .binding11ew import REPORT_OPERATORS
from .contrast11ew2 import Gate, Review, learn
from .world11eh import tokens


@dataclass(frozen=True, slots=True)
class Question:
    blocked: str
    target: str
    check: str
    demand: int


def propose(binding, reports, contexts):
    """No teaching or exam labels. Recombine subjects and observed actions."""
    guard = learn(binding)
    school = binding.revoke().active.council.school
    anchors = {w: world for w, world, n in school.router.weights if n >= 2}
    if (type(contexts) is not tuple or len(contexts) != 2
            or any(type(c) is not str or c not in anchors for c in contexts)
            or anchors[contexts[0]] == anchors[contexts[1]]):
        raise ValueError('expected two distinct teaching contexts')
    first, second = contexts
    denied = sorted((s, a) for s, a, _, _ in binding._rules)
    subjects = {s for s, _ in denied}

    def deferred(text):
        return guard.decide(school.scope, text, school.cues[0])[1] == 'deferred'

    demand = Counter()
    for text in reports:
        bag = tokens(text)
        parts = text.split()
        if len(parts) != 3 or len(bag) != 3 or bag & REPORT_OPERATORS:
            continue
        anchor, subject, action = parts
        if (anchor in contexts and subject in subjects and action not in subjects
                and action not in anchors and deferred(text)):
            demand[subject, action] += 1
    questions = []
    for subject in sorted({s for s, _ in demand}):
        veto = next(a for s, a in denied if s == subject)
        for action in sorted({a for _, a in demand}):
            target = f'{first} {subject} {action}'
            check = f'{second} {subject} {action}'
            if deferred(target) and deferred(check):
                questions.append(Question(f'{first} {subject} {veto}', target, check,
                                          demand[subject, action]))
    return tuple(questions)


def study(binding, reports, contexts, policy, seed, budget, teacher):
    """Ask the same binary question in two worlds. Count both replies."""
    if policy not in ('adaptive', 'frequency', 'random'):
        raise ValueError('unknown policy')
    pool = list(propose(binding, reports, contexts))
    if type(budget) is not int or budget % 2 or not 0 < budget <= 2 * min(256, len(pool)):
        raise ValueError('unfillable review budget')
    Random(seed).shuffle(pool)  # paired tie order, independent of teacher
    lessons, checks, asked = [], [], []
    permits, trials = Counter(), Counter()

    def priority(question):
        if policy == 'random':
            return 0
        if policy == 'frequency':
            return question.demand
        action = question.target.split()[-1]
        return (1 + question.demand) * (1 + permits[action]) / (2 + trials[action])

    for _ in range(budget // 2):
        question = max(pool, key=priority)
        pool.remove(question)
        asked.append(question)
        left = teacher(question.blocked, question.target, 'beta')
        other = contexts[1] + ' ' + question.blocked.split(' ', 1)[1]
        right = teacher(other, question.check, 'delta')
        if type(left) is not bool or type(right) is not bool:
            raise ValueError('expected binary reviews')
        lessons.append(Review(question.target, left, 'beta'))
        checks.append(Review(question.check, right, 'delta'))
        action = question.target.split()[-1]
        trials[action] += 1
        permits[action] += int(left and right)
    return tuple(lessons), tuple(checks), tuple(asked)


@dataclass(frozen=True, slots=True)
class Reader:
    gate: Gate

    def revoke(self):
        return learn(self.gate.revoke())

    def decide(self, scope, text, cue):
        """Recognize action-subject-anchor only after two scoped reviews."""
        result, path = self.gate.decide(scope, text, cue)
        if path != 'deferred' or len(text.split()) != 3 or tokens(text) & REPORT_OPERATORS:
            return result, path
        action, subject, anchor = text.split()
        binding = self.gate.revoke()
        subjects = {s for s, _, _, _ in binding._rules}
        if action in subjects or subject not in subjects:
            return result, path
        original = binding.ask(scope, text, cue)
        verdict = dict(self.gate.relations).get(((subject, action), original.world))
        if verdict is not True:
            return result, path
        canonical, route = self.gate.decide(scope, f'{anchor} {subject} {action}', cue)
        if route == 'confirmed' and canonical == original:
            return original, 'reordered'
        return result, path
