"""Meter independent decisions for one isolated word unit. Indices are local to the offer."""
from dataclasses import dataclass

from .inquiry11ef3 import Review
from .mutual11ef2 import Links


@dataclass(frozen=True, slots=True)
class Lesson:
    unit: Links
    questions: int
    answer_bits: int
    prompt_bits: int
    accepted: int
    corrected: int
    disputed: int


def teach(plan, teachers, budget, *, mode='binary', limit='bits'):
    """One reconciled answer per query. Count the two teacher votes separately upstream.

    A binary question names both indices. A free reply gives the cue for a
    named term or a reserved value for no match. A rejection may trigger a
    separate free question if the caller enables corrections.
    """
    if (type(plan) is not Review or plan.replies or type(teachers) is not tuple
            or len(teachers) != 2 or not all(callable(t) for t in teachers)
            or teachers[0] is teachers[1] or type(budget) is not int or budget < 0
            or mode not in ('binary', 'correct', 'free') or limit not in ('bits', 'calls')):
        raise ValueError('invalid lesson')
    offers = plan.offers
    terms, cues = offers.terms, offers.cues
    xbits, ybits = (len(terms)-1).bit_length(), (len(cues)-1).bit_length()
    width = len(cues).bit_length()
    remaining = budget
    calls = bits = prompts = accepted = corrected = disputed = 0
    learned = {}

    def ask(term, cue):
        nonlocal calls, bits, prompts, remaining, disputed
        size = width if cue is None else 1
        charge = size if limit == 'bits' else 1
        if remaining < charge:
            raise ValueError('reply exceeds budget')
        remaining -= charge
        calls += 1
        bits += size
        prompts += xbits if cue is None else xbits+ybits
        votes = tuple(t(term, cue) for t in teachers)
        for v in votes:
            if cue is None:
                if v is not None and (type(v) is not str or v not in cues):
                    raise ValueError('unknown teacher proposal')
            elif type(v) is not bool:
                raise ValueError('binary answer required')
        if votes[0] != votes[1]:
            disputed += 1
            return None
        return votes[0]

    for index in plan.order:
        if not remaining:
            break
        i, j = offers.pairs[index]
        term, cue = terms[j], cues[i]
        if mode != 'free':
            if cue in learned:
                continue
            vote = ask(term, cue)
            if vote is True:
                learned[cue] = term
                accepted += 1
            if vote is not False or mode != 'correct':
                continue
        if remaining < (width if limit == 'bits' else 1):
            if mode == 'free':
                break
            continue
        answer = ask(term, None)
        if answer is not None:
            if answer in learned or (mode == 'correct' and answer == cue):
                raise ValueError('incompatible teacher assignments')
            learned[answer] = term
            corrected += 1

    pairs = tuple(sorted((cues.index(c), terms.index(t)) for c, t in learned.items()))
    return Lesson(Links(terms, cues, pairs), calls, bits, prompts, accepted, corrected, disputed)
