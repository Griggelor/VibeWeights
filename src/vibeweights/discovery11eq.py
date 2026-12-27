"""One reversible topic proposal from feedback on lexical decisions.

Trusted local simulation. Origins are supplied by the host, never inferred
from utterances. No reference world enters the acquisition interface.
"""
from dataclasses import dataclass, replace
from hashlib import sha256

from .demand11eo import Workshop
from .experts11el import Result
from .world11eh import INQUIRY_HAZARDS, Router, denial, tokens


@dataclass(frozen=True, slots=True)
class Experience:
    text: str
    cue: str
    term: str | None  # None is explicit rejection. Missing feedback has no row.
    origin: str
    focus: str | None = None  # optional word-level question


def _validate(base, scope, rows):
    school = base.council.school
    if type(scope) is not str or scope != school.scope or len(school.terms) != 2:
        raise ValueError('expected matching binary school')
    seen = set()
    for r in rows:
        if (type(r) is not Experience or type(r.origin) is not str
                or r.origin not in school.sources or type(r.cue) is not str
                or r.cue not in school.cues or r.term is not None
                and (type(r.term) is not str or r.term not in school.terms)):
            raise ValueError('invalid feedback')
        bag = tokens(r.text)
        if (bag in seen or bag & INQUIRY_HAZARDS or r.focus is not None
                and (type(r.focus) is not str or r.focus not in bag or r.term is None)):
            raise ValueError('unsafe, repeated or unrelated evidence')
        seen.add(bag)


@dataclass(frozen=True, slots=True)
class Branch:
    base: Workshop
    active: Workshop
    denied: tuple
    status: str

    def _blocked(self, scope, text):
        if type(scope) is not str or scope != self.base.council.school.scope:
            raise ValueError('wrong scope')
        if text is None or type(text) is str and not text:
            return False
        bag = tokens(text)
        return any(pattern <= bag for pattern in self.denied)

    def ask(self, scope, text, cue):
        if self._blocked(scope, text):
            return Result(None, None, None, 'withheld')
        council = self.active.council
        return council.ask(scope, text, cue, *council.school.terms)

    def infer(self, parent, scope, text, frame):
        if self._blocked(scope, text):
            return Result(None, None, None, 'withheld')
        return self.active.council.infer(parent, scope, text, frame)

    def rollback(self):
        return self.base


@dataclass(frozen=True, slots=True)
class Proposal:
    base: Workshop
    training: tuple
    anchors: tuple
    missed: int
    open_count: int
    status: str


def propose(workshop, scope, experiences):
    """One cue and one novel meaning per round. Existing hits are contrasts."""
    if type(workshop) is not Workshop:
        raise ValueError('expected workshop')
    # A bare EQ workshop lacks the enclosing branch's rejection patterns.
    # Reserve the EQ namespace even when its head has since been deactivated.
    if any(label.startswith('eq-') for label in workshop.council.school.router.labels):
        raise ValueError('detached EQ parent cannot preserve rejection patterns')
    rows = tuple(experiences)
    _validate(workshop, scope, rows)
    school = workshop.council.school
    avoid = {w for w, _, _ in school.router.weights}
    evidence, missed, unresolved = [], 0, 0
    for r in rows:
        result = workshop.council.ask(scope, r.text, r.cue, *school.terms)
        bag = tokens(r.text)
        if r.term is None or result.answer == r.term:
            avoid.update(bag)
        elif result.reason in ('unknown', 'alias', 'unresolved', 'absent'):
            evidence.append(r)
            missed += int(result.answer is not None)
            unresolved += int(result.answer is None)
        else:
            avoid.update(bag)
    def report(status, anchors=()):
        return Proposal(workshop, rows, anchors, missed, unresolved, status)
    if len({r.origin for r in evidence}) < 2:
        return report('insufficient')
    if len({(r.cue, r.term) for r in evidence}) != 1:
        return report('disagreement')
    common = set.intersection(*(set(tokens(r.text)) if r.focus is None
                                else {r.focus} for r in evidence)) - avoid
    if not common:
        return report('no_anchor')
    return report('pending', tuple(sorted(common)))


def confirm(proposal, scope, checks):
    """The host supplies a disjoint challenge set. Failure discards all edits."""
    if type(proposal) is not Proposal:
        raise ValueError('expected proposal')
    base, train = proposal.base, proposal.training
    if propose(base, scope, train) != proposal:
        raise ValueError('inconsistent proposal')
    checks = tuple(checks)
    _validate(base, scope, train + checks)
    if ({r.origin for r in train} & {r.origin for r in checks}
            or any(r.focus is not None for r in checks)):
        raise ValueError('dependent or partial check')
    def reject(reason):
        return Branch(base, base, (), reason)
    if proposal.status != 'pending':
        return reject(proposal.status)
    school = base.council.school
    old = school.router
    anchors = set(proposal.anchors)
    denied = tuple(tokens(r.text) for r in train if r.term is None)
    label = 'eq-' + sha256(' '.join(proposal.anchors).encode()).hexdigest()[:20]
    if label in old.labels:
        return reject('duplicate')
    supporting = [r for r in train if anchors <= tokens(r.text)
                  and base.council.ask(scope, r.text, r.cue, *school.terms).reason
                  in ('unknown', 'alias', 'unresolved', 'absent')]
    origins = sorted({r.origin for r in supporting})
    extra = tuple((w, label, len(origins)) for w in anchors)
    withheld = set(old.withheld or ()) | {denial(b) for b in denied}
    router = Router(tuple(sorted((*old.labels, label))),
                    tuple(sorted(old.weights + extra)), tuple(sorted(withheld)))
    candidate = Workshop(replace(base.council, school=replace(school, router=router)))
    cue, term = supporting[0].cue, supporting[0].term
    for origin in origins:
        candidate = candidate.revise(candidate.pin, scope, label, origin, cue, 1, term)
    branch = Branch(base, candidate, denied, 'accepted')
    verified, retained = set(), False
    for r in train + checks:
        before = base.council.ask(scope, r.text, r.cue, *school.terms)
        # A positive witness contradicts this branch's explicit veto even
        # if the original school had no answer. Ordinary conflicts may abstain.
        if r.term is not None and branch._blocked(scope, r.text):
            return reject('contradictory_rejection')
        after = branch.ask(scope, r.text, r.cue)
        if after.answer is not None and after.answer != r.term:
            return reject('false_claim')
        if before.answer == r.term and r.term is not None:
            if after != before:
                return reject('lost_hit')
            if r in checks:
                retained = True
        if r in checks and after.expert == label and after.answer == term:
            support = tokens(r.text) & anchors
            if len(support) == 1:
                verified.update(support)
    if not retained or verified != anchors:
        return reject('unverified')
    return branch
