"""Route a report by separately learned context. Keep lexical revisions scoped."""
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from hashlib import sha256
import json
from pathlib import Path
import re

from .alias11ef import AliasHead, Lexicon
from .corroborate11dn import _name
from .reader11dm import _HAZARDS
from .tensor11cn import parse_json


# Only used by the optional inquiry format. This is a conservative input
# screen for positive fragments, not a general German negation parser.
INQUIRY_HAZARDS = _HAZARDS | frozenset(
    'nicht nie niemals weder ohne kein keine keinen keinem keiner keines unklar vielleicht'.split())


def denial(words):
    return sha256(' '.join(sorted(words)).encode('ascii')).hexdigest()


def tokens(text):
    if (type(text) is not str or len(text) > 2048
            or not re.fullmatch('[a-z]{1,64}( [a-z]{1,64})*', text)):
        raise ValueError('expected a plain lowercase context')
    return frozenset(text.split())


@dataclass(frozen=True, slots=True)
class Router:
    labels: tuple
    weights: tuple
    # None preserves EH semantics and the original wire format. An explicit
    # tuple enables EK, including the legitimate all-evidence-withdrawn state.
    withheld: tuple | None = None

    def __post_init__(self):
        if self.withheld is not None and (type(self.withheld) is not tuple
                or len(self.withheld) > 65536
                or any(type(h) is not str or not re.fullmatch('[a-f0-9]{64}', h)
                       for h in self.withheld)
                or self.withheld != tuple(sorted(set(self.withheld)))):
            raise ValueError('invalid withheld inventory')
        if (type(self.labels) is not tuple or not 2 <= len(self.labels) <= 256
                or not all(_name(w) for w in self.labels)
                or self.labels != tuple(sorted(set(self.labels)))
                or type(self.weights) is not tuple or len(self.weights) > 65536
                or (not self.weights and self.withheld is None)):
            raise ValueError('invalid world router')
        previous = ''
        for row in self.weights:
            if (type(row) is not tuple or len(row) != 3 or type(row[0]) is not str
                    or not re.fullmatch('[a-z]{1,64}', row[0]) or row[0] <= previous
                    or type(row[1]) is not str or row[1] not in self.labels
                    or type(row[2]) is not int or not 1 <= row[2] <= 65536):
                raise ValueError('invalid context weights')
            previous = row[0]

    @classmethod
    def fit(cls, examples):
        groups, seen, counts = set(), set(), defaultdict(Counter)
        for row in examples:
            if type(row) not in (tuple, list) or len(row) != 2:
                raise ValueError('expected labelled context')
            text, world = row
            groups.add(_name(world))
            bag = tokens(text)
            if bag in seen or bag.intersection(_HAZARDS):
                raise ValueError('duplicate or unsafe teaching context')
            seen.add(bag)
            for word in bag:
                counts[word][world] += 1
        # A token present in several worlds is deliberately uninformative.
        rows = tuple((w, *next(iter(c.items()))) for w, c in sorted(counts.items()) if len(c) == 1)
        return cls(tuple(sorted(groups)), rows)

    def route(self, context, minimum=2):
        if type(minimum) is not int or minimum <= 0:
            raise ValueError('invalid support floor')
        if context is None or type(context) is str and not context:
            return None, 'missing'
        words = tokens(context)
        if self.withheld is not None and denial(words) in self.withheld:
            return None, 'withheld'
        if words.intersection(_HAZARDS if self.withheld is None else INQUIRY_HAZARDS):
            return None, 'operator'
        signs = {world: 0 for world in self.labels}
        for word, world, n in self.weights:
            if word in words and n >= minimum:
                signs[world] += n
        evidence = [k for k, v in signs.items() if v]
        if len(evidence) != 1:
            return None, 'conflict' if evidence else 'unknown'
        return evidence[0], 'selected'


@dataclass(frozen=True, slots=True)
class School:
    scope: str
    router: Router
    terms: tuple
    cues: tuple
    sources: tuple
    history: tuple = ()

    def __post_init__(self):
        _name(self.scope)
        if (type(self.router) is not Router or type(self.sources) is not tuple or not 1 <= len(self.sources) <= 4096
                or not all(_name(s) for s in self.sources)
                or self.sources != tuple(sorted(set(self.sources)))
                or type(self.terms) is not tuple or type(self.cues) is not tuple
                or max(len(self.terms), len(self.cues)) > 256
                or type(self.history) is not tuple or len(self.history) > 65536):
            raise ValueError('invalid school')
        Lexicon(self.terms, self.cues, bytes(len(self.terms)*len(self.cues)))
        last = {}
        for row in self.history:
            if type(row) is not tuple or len(row) != 5:
                raise ValueError('invalid lesson')
            world, source, cue, revision, term = row
            key = world, source, cue
            if (not all(type(t) is str for t in key) or world not in self.router.labels
                    or source not in self.sources or cue not in self.cues
                    or type(revision) is not int or not last.get(key, 0) < revision < 2**64
                    or term is not None and (type(term) is not str or term not in self.terms)):
                raise ValueError('unknown, stale or invalid lesson')
            last[key] = revision

    def record(self, scope, world, source, cue, revision, term):
        if _name(scope) != self.scope:
            raise ValueError('wrong scope')
        return replace(self, history=self.history+((world, source, cue, revision, term),))

    def matrix(self, world):
        if world is not None and (type(world) is not str or world not in self.router.labels):
            raise ValueError('unknown world')
        active = {}
        for label, source, cue, _, term in self.history:
            if label == world:
                active[source, cue] = term
        votes = defaultdict(set)
        for (_, cue), term in active.items():
            if term is not None:
                votes[cue].add(term)
        # Multiple cues may point to a single term. Disagreement blanks one row.
        data = bytes(127 if votes[cue] == {term} else 0
                     for cue in self.cues for term in self.terms)
        return Lexicon(self.terms, self.cues, data)

    def bind(self, parent, scope, context, minimum=2):
        if _name(scope) != self.scope:
            raise ValueError('wrong school')
        world, _ = self.router.route(context, minimum)
        return AliasHead(parent, self.matrix(world))

    def pack(self):
        extra = {} if self.router.withheld is None else dict(withheld=self.router.withheld)
        return json.dumps(dict(schema='vw-eh-1' if not extra else 'vw-ek-1',
                               scope=self.scope, labels=self.router.labels, **extra,
                               weights=self.router.weights, terms=self.terms, cues=self.cues,
                               sources=self.sources, history=self.history),
                          separators=(',', ':'), sort_keys=True).encode()

    @classmethod
    def load(cls, path, digest):
        path = Path(path)
        if path.is_symlink() or not path.is_file():
            raise ValueError('expected regular file')
        with path.open('rb') as f:
            raw = f.read((40 << 20)+1)
        return cls.unpack(raw, digest)

    @classmethod
    def unpack(cls, raw, digest):
        if (type(raw) is not bytes or len(raw) > (40 << 20) or type(digest) is not str
                or sha256(raw).hexdigest() != digest):
            raise ValueError('unverified school')
        data = parse_json(raw)
        if type(data) is not dict:
            raise ValueError('invalid school')
        def array(key, nested=False):
            rows = data.get(key)
            if type(rows) is not list or nested and not all(type(r) is list for r in rows):
                raise ValueError('invalid school array')
            return tuple(map(tuple, rows)) if nested else tuple(rows)
        router = Router(array('labels'), array('weights', True),
                        array('withheld') if data.get('schema') == 'vw-ek-1' else None)
        result = cls(data.get('scope'), router, array('terms'), array('cues'),
                     array('sources'), array('history', True))
        if result.pack() != raw:
            raise ValueError('noncanonical school')
        return result
