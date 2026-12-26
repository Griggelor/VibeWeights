"""Family-specific revocation for the opt-in PT11BM question selector."""
from copy import copy, deepcopy

from .access11bc import strip_style
from .adaptive11bm import Adaptive, RATES
from .durable11bm import Durable
from .questions11bc import DOMAINS


class Scoped(Durable):
    """Reuse the original profile format and transactional revision check."""

    def execute(self, text):
        content, _ = strip_style(text)
        parts = content.casefold().split(maxsplit=1)
        if parts[0] != 'widerruf' or len(parts) == 1:
            return super().execute(text)
        family = parts[1]
        if (family not in DOMAINS or not text.strip().isascii()
                or text.strip().lower() != 'widerruf ' + family):
            raise ValueError('Widerruf einzeln oder mit Fahrt, Versand oder Messnotiz eingeben.')

        candidate = deepcopy(self)
        fields = DOMAINS[family]
        banks = candidate.policy.banks
        # The BM schema keys a bank by the fields still missing in a task.
        # Fail closed if a future domain makes ownership ambiguous.
        for group in list(banks):
            owners = [name for name, domain in DOMAINS.items() if all(k in domain for k in group)]
            if len(owners) != 1:
                raise ValueError('Fragegruppe nicht eindeutig zugeordnet.')
            if owners[0] == family:
                del banks[group]
        if candidate.frame and candidate.frame.family == family:
            candidate.clear()
            candidate.pending_group = ()
            candidate.route = None
        elif any(k in fields for k in candidate.pending_group):
            # A completed or unrecognized task can leave a dormant group.
            candidate.pending_group = ()
        candidate.updates = sum(bank.n for bank in banks.values())
        regions = sum(len(bank.experts)//len(RATES)-1 for bank in banks.values())

        # An unanswered question may have advanced the live RNG. Preserve both
        # streams separately. Loading through a copy keeps the original CAS
        # receipt intact even if another profile replaced this one.
        saved = copy(candidate)
        _, _, rng = copy(self.profile).load()
        if rng is not None:
            saved.rng = rng
        empty = not banks and candidate.policy.prior == Adaptive().prior
        # Advance even an empty profile to invalidate stale unanswered questions.
        candidate.revision = candidate.profile.check(self.revision, saved, delete=empty)
        self.__dict__.update(candidate.__dict__)
        return dict(kind='info', reply=f'Lernwerte für {family.capitalize()} gelöscht.',
                    cleared_scope=family, cleared=False, selection=None,
                    updates=self.updates, regions=regions)
