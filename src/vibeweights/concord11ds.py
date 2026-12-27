"""An opt-in same-incident check for two host-attributed, ordered reports."""
from dataclasses import dataclass
from hashlib import sha256
import json

from .corroborate11dn import Ledger, _name


@dataclass(frozen=True, slots=True)
class PairGate:
    ledger: Ledger
    sources: tuple
    incident: str

    def __post_init__(self):
        _name(self.incident)
        if (type(self.ledger) is not Ledger or type(self.sources) is not tuple
                or len(self.sources) != 2 or self.sources[0] == self.sources[1]
                or any(_name(s) not in self.ledger.origins for s in self.sources)):
            raise ValueError('two distinct known sources required')

    def key(self, texts):
        if (type(texts) is not tuple or len(texts) != 2
                or any(type(t) is not str or not t.strip() for t in texts)
                or texts[0].casefold().split() == texts[1].casefold().split()):
            raise ValueError('expected two separate observations')
        data = (self.ledger.scope, self.incident, self.sources, texts)
        return 'reports.'+sha256(json.dumps(data, separators=(',', ':')).encode()).hexdigest()

    def accepts(self, texts):
        try:
            key = self.key(texts)
        except ValueError:
            return False
        a, b = self.sources
        return (self.ledger.origins[a].isdisjoint(self.ledger.origins[b])
                and self.ledger.latest(a, key) is True and self.ledger.latest(b, key) is True
                and self.ledger.resolve(key) is True)
