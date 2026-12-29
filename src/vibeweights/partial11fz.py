"""Additive FT transfers. The host pins the current receiver and requested update."""
from dataclasses import dataclass
import json

from .assess11fa import encode, pin
from .meaning11ft import ACTIONS, choose, features


def rows(weights):
    result = tuple(sorted(weights.items()))
    if not result or any(type(w) is not str or not w.isascii() or not w.isalpha()
                         or not w.islower() or type(v) is not int for w,v in result):
        raise ValueError('invalid weights')
    return result


def request(local, words, budget):
    """Use only the receiver's observed evidence. No previews of the donor."""
    if (type(budget) is not int or not 0 < budget <= len(words)
            or len(set(words)) != len(words) or not set(words) <= local.keys()):
        raise ValueError('invalid request')
    rows(local)
    return tuple(sorted(words, key=lambda w: (abs(local[w]), w))[:budget])


def packet(source, words):
    """Wire data consist solely of requested word names and their signed weights."""
    if len(set(words)) != len(words) or not set(words) <= source.keys():
        raise ValueError('invalid selection')
    return encode(['ft-delta-1', rows({w:source[w] for w in words})])


@dataclass(frozen=True, slots=True)
class Receiver:
    local: tuple
    updates: tuple = ()
    retired: tuple = ()
    owner: str = "local"

    def __post_init__(self):
        def valid(entries):
            return (type(entries) is tuple and all(type(pair) is tuple and len(pair)==2
                    and type(pair[0]) is str and type(pair[1]) is int for pair in entries)
                    and rows(dict(entries)) == entries)

        if (type(self.owner) is not str or not self.owner or not valid(self.local) or type(self.updates) is not tuple
                or type(self.retired) is not tuple
                or any(type(entry) is not tuple or len(entry)!=2 for entry in self.updates)):
            raise ValueError('invalid local state')
        ids = self.retired + tuple(key for key,_ in self.updates)
        if len(set(ids)) != len(ids) or any(type(key) is not str or not key for key in ids):
            raise ValueError('reused update')
        for _, changes in self.updates:
            if (not valid(changes) or
                    not dict(changes).keys() <= dict(self.local).keys()):
                raise ValueError('invalid contribution')

    def approval(self, name, raw):
        """The host binds a stable source revision to this exact recipient snapshot."""
        return pin(encode(['ft-approval-1', pin(self.pack()), name, pin(raw)]))

    def add(self, name, words, raw, expected):
        if type(raw) is not bytes or self.approval(name,raw) != expected:
            raise ValueError('unconfirmed packet')
        try:
            values = dict(json.loads(raw)[1])
            if packet(values, words) != raw:
                raise ValueError('different order or content')
        except (IndexError, TypeError, KeyError) as err:
            raise ValueError('invalid packet') from err
        return Receiver(self.local, self.updates+((name, rows(values)),), self.retired, self.owner)

    def remove(self, name):
        if name not in dict(self.updates):
            raise ValueError('inactive contribution')
        return Receiver(self.local, tuple(u for u in self.updates if u[0] != name),
                        self.retired+(name,), self.owner)

    def pack(self):
        return encode(['ft-store-1', self.owner, self.local, self.updates, self.retired])

    @classmethod
    def restore(cls, raw, expected):
        if type(raw) is not bytes or pin(raw) != expected:
            raise ValueError('unconfirmed receiver')
        try:
            _, owner, local, active, retired = json.loads(raw)
            result = cls(rows(dict(local)), tuple((key,rows(dict(v))) for key,v in active),
                         tuple(retired), owner)
        except (TypeError, KeyError) as err:
            raise ValueError('invalid receiver') from err
        if result.pack() != raw:
            raise ValueError('noncanonical receiver')
        return result

    def head(self):
        weights = dict(self.local)
        for _,changes in self.updates:
            for word,value in changes:
                weights[word] += value
        return encode(['ft-head-1', rows(weights)])


def predict(raw, expected, hints):
    """Only materialized parameters are needed at use time."""
    if type(raw) is not bytes or pin(raw) != expected:
        raise ValueError('unconfirmed head')
    try:
        tag, values = json.loads(raw)
        table = dict(values)
    except (TypeError, ValueError) as err:
        raise ValueError('invalid head') from err
    if tag == 'ft-head-1' and Receiver(rows(table)).head() == raw:
        return [choose(table, hint) for hint in hints]
    if tag == 'ft-table-1' and encode([tag,rows(table)]) == raw:
        def lookup(hint):
            word, = set(features(hint)).intersection(table)
            return ACTIONS[table[word]]
        if all(v in (0,1) for v in table.values()):
            return [lookup(hint) for hint in hints]
    raise ValueError('unknown or noncanonical head')
