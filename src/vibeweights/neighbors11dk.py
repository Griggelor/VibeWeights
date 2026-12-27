"""An optional two-candidate context reader. Names and predicates are masked."""
from collections import Counter
from hashlib import sha256
import json
from math import log
from pathlib import Path
import re
from types import MappingProxyType

from .roles11dg import RoleReader, _sentence
from .tensor11cn import parse_json


def _context(reader, text, names):
    if not isinstance(reader, RoleReader):
        raise ValueError('role reader required')
    parsed = _sentence(text, names)
    if parsed is None:
        return None
    words, positions = parsed
    indices = [i for i, w in enumerate(words) if re.fullmatch('[a-z]{1,64}', w)
               and w[-1] in reader.endings and w not in reader.background]
    if len(indices) != 2 or words[indices[0]] == words[indices[1]]:
        return None
    masked = ['#' if i in positions else '*' if i in indices else v.lower()
              for i, v in enumerate(words)]

    def features(i):
        left = masked[i-1] if i else '^'
        right = masked[i+1] if i+1 < len(masked) else '$'
        return 'L '+left, 'R '+right, 'P '+left+' '+right

    return [(words[i], features(i)) for i in indices]


class Neighbors:
    def __init__(self, counts):
        if (type(counts) is not dict or not counts
                or any(type(k) is not str or not re.fullmatch(
                    r'(?:[LR] [a-z#*^$]+|P [a-z#*^$]+ [a-z#*^$]+)', k)
                    or type(v) not in (tuple, list) or len(v) != 2
                    or any(type(n) is not int or not 0 <= n < 2**32 for n in v)
                    or not sum(v) for k, v in counts.items())):
            raise ValueError('invalid counts')
        self.counts = MappingProxyType({k: tuple(v) for k, v in counts.items()})

    @classmethod
    def fit(cls, reader, lessons):
        yes, no = Counter(), Counter()
        for text, names, verb in lessons:
            pair = _context(reader, text, names)
            if pair is None or verb not in {word for word, _ in pair}:
                raise ValueError('expected one known predicate among two candidates')
            for word, keys in pair:
                (yes if word == verb else no).update(keys)
        return cls({k: (yes[k], no[k]) for k in yes.keys() | no.keys()})

    def discover(self, reader, text, names):
        pair = _context(reader, text, names)
        if pair is None:
            return reader.discover(text, names)

        def score(keys):
            return sum(log((a+1)/(b+1)) for a, b in
                       (self.counts.get(k, (0, 0)) for k in keys))

        (a, ka), (b, kb) = pair
        gap = score(ka)-score(kb)
        if abs(gap) <= 1e-9:
            return None
        return reader.read(text, names, a if gap > 0 else b)

    def pack(self):
        blob = json.dumps(dict(schema='vw-dk-1', counts=dict(self.counts)),
                          sort_keys=True, separators=(',', ':')).encode()
        if len(blob) > 1 << 20:
            raise ValueError('oversized context head')
        return blob

    @classmethod
    def load(cls, path, digest):
        with Path(path).open('rb') as f:
            blob = f.read((1 << 20)+1)
        if len(blob) > 1 << 20 or sha256(blob).hexdigest() != digest:
            raise ValueError('unverified head')
        data = parse_json(blob)
        if type(data) is not dict or data.get('schema') != 'vw-dk-1':
            raise ValueError('unknown schema')
        head = cls(data.get('counts'))
        if head.pack() != blob:
            raise ValueError('noncanonical head')
        return head
