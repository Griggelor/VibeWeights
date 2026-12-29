"""PT11FL. Freeze estimates before the next batch; retain FG as journal owner."""
from contextlib import closing
from dataclasses import astuple, dataclass, replace
from fractions import Fraction

from .assess11fa import encode, pin
from .reopen11fg import Reliability, Vault


def _best(model, names):
    # Compare observed accuracy, without a prior. Ties follow declaration order.
    rates = {}
    for name in names:
        counts = dict(model.sources).get(name)
        if counts and sum(counts):
            rates[name] = Fraction(counts[0]+counts[3], sum(counts))
    return max(rates, key=rates.get) if rates else names[0]


@dataclass(frozen=True)
class Panel:
    names: tuple
    overall: str
    recent: str
    policy: Reliability | None

    @classmethod
    def before(cls, completed, names):
        """One sequence of (resolved correctness, accepted votes) per closed batch."""
        if len(names) != 2 or names[0] == names[1]:
            raise ValueError('expected two distinct witnesses')
        rows = [r for batch in completed for r in batch]
        window = [r for batch in completed[-4:] for r in batch]
        best = _best(Reliability.fit(rows), names) if rows else names[0]
        if not window:
            return cls(names, best, names[0], None)
        model = Reliability.fit(window)
        # With FG's add-one smoothing an empty row contributes exactly
        # (1/2)/(1/2). No artificial wins, losses or prior changes.
        empty = tuple((s, (0,0,0,0)) for s in names if s not in dict(model.sources))
        return cls(names, best, _best(model, names), replace(model, sources=model.sources+empty))

    def votes(self, timeline):
        active = {e.source:e.agrees for e in timeline.active()}
        if set(active) != set(self.names):
            raise ValueError('expected complete panel')
        return tuple((s, active[s]) for s in self.names)

    def hold(self, timeline):
        first, _ = self.votes(timeline)
        return self.policy.hold(timeline) if self.policy else not first[1]

    def controls(self, timeline, inquire):
        votes = dict(self.votes(timeline))
        initial = votes[self.names[0]]
        conflict = initial != votes[self.names[1]]
        paid = inquire() if conflict else initial
        if type(paid) is not bool:
            raise ValueError('invalid paid reply')
        return dict(first=initial, overall=votes[self.overall],
                    recent=votes[self.recent], paid=paid), int(conflict)


class RecoverableVault(Vault):
    """Repair a missing FG snapshot from loose bytes without changing the head."""

    def recover(self, raw):
        with closing(self._connect()) as db, db:
            db.execute('BEGIN IMMEDIATE')
            row = db.execute('SELECT rev, tip, policy FROM heads WHERE key=?',
                             (self.key,)).fetchone()
            if not row or row[2] != pin(encode(astuple(self.policy))):
                raise ValueError('unknown closure or policy')
            revision, tip, _ = row
            candidate = self.basis.restore(raw, tip)
            if candidate.revision != revision:
                raise ValueError('different external revision')
            # FG checks existing bytes and refuses symlinks. No overwrites,
            # automatic promotion of orphan children or deletion of history.
            self._write(candidate)
            return self._read(db)
