"""Re-evaluate a trusted FA complaint against one current EX contribution.

A joined EQ3 member can have several witnesses. A review may temporarily
withhold its answer. It never rewrites those witnesses or buys a new answer.
"""
from dataclasses import astuple, dataclass, replace

from .assess11fa import Case, Head, encode, pin, plan
from .origins11es import ancestry
from .portfolio11eu import assemble
from .resume11fc import Resume


@dataclass(frozen=True, slots=True)
class Review:
    """The host supplies the original receipt, complaint and calibrated head."""
    raw: bytes
    case: Case
    head: Head
    complainant: str
    inspector: str

    def __post_init__(self):
        if type(self.raw) is not bytes or type(self.case) is not Case or type(self.head) is not Head:
            raise ValueError('invalid review inputs')
        if type(self.complainant) is not str or type(self.inspector) is not str:
            raise ValueError('invalid review inputs')

    @property
    def member(self):
        return pin(self.raw)

    @property
    def action(self):
        return plan(self.head, (self.case,), 0)[0]

    def payload(self, portfolio):
        if self.member not in portfolio.members:
            raise ValueError('missing contribution')
        base = portfolio.branch.base
        separate = assemble(base, (self.raw,), (self.member,)).active.council.school
        joined = portfolio.branch.active.council
        c = self.case
        # The token may occur in multiple worlds. Only this receipt's
        # specialization and its exact active witnesses are admissible.
        extra = set(separate.router.labels) - set(base.council.school.router.labels)

        def witnesses(school):
            return tuple(row for row in school.history if (row[0], row[2]) == c.key)

        rows = witnesses(separate)
        owners = {r[1] for r in rows if r[4] is not None}
        if (extra != {c.world} or c.owner not in owners or c.other in owners
                or c.other not in separate.sources or 'local' in (c.owner, c.other)
                or dict(joined.wiring).get(c.world) != c.world or rows != witnesses(joined.school)):
            raise ValueError('complaint outside contribution')
        return encode(dict(schema='vw-fc-review-1', revision=portfolio.revision,
                           tip=portfolio.tip, council=pin(joined.pack()), member=self.member,
                           case=astuple(c), parties=(self.complainant, self.inspector),
                           head=pin(self.head.pack()), action=self.action))

    def gate(self, registry):
        def verify(portfolio, member, payload):
            # The complainant and inspector need not be either of the
            # original and replacement teachers. Check their actual paths.
            names = tuple(dict.fromkeys((self.complainant, self.inspector)))
            paths = ancestry(registry.parents, names)
            shared = bool(set(paths[self.complainant]).intersection(paths[self.inspector]))
            return (shared == self.case.same_origin and member == self.member
                    and payload == self.payload(portfolio))
        return Resume(registry, verify)

    def bind(self, registry, view):
        return self.gate(registry).bind(view, self.member, self.payload(view.portfolio))

    def observe(self, registry, scope, text, cue):
        # Resolve against a fresh snapshot, never a caller-provided View.
        view = self.gate(registry).read()
        result = view.portfolio.branch.ask(scope, text, cue)
        if (view.status == 'verified' and self.action == 'hold'
                and (result.world, cue) == self.case.key and result.answer is not None):
            result = replace(result, answer=None, reason='review')
        return result, view.status

    def ask(self, registry, scope, text, cue):
        return self.observe(registry, scope, text, cue)[0]
