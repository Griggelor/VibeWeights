"""Learn subject position in single-event English observations, without templates."""
from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path
import re

from .tensor11cn import parse_json


_LIMIT = 1 << 20


def _word(value):
    return isinstance(value, str) and re.fullmatch("[a-z]+", value) is not None


def _sentence(text, names):
    if (not isinstance(text, str) or not re.fullmatch("[A-Za-z]+( [A-Za-z]+)*", text)
            or not isinstance(names, tuple) or len(names) != 2 or names[0] == names[1]
            or not all(isinstance(n, str) and re.fullmatch("[A-Z][a-z]*", n) for n in names)):
        return None
    words = text.split()
    if any(words.count(name) != 1 for name in names):
        return None
    return words, sorted(words.index(name) for name in names)


def _position(sentence, verb):
    if sentence is None or not _word(verb):
        return None
    words, positions = sentence
    if words.count(verb) != 1:
        return None
    index = words.index(verb)
    return sum(i < index for i in positions)


@dataclass(frozen=True)
class RoleReader:
    # Each bit represents a witnessed subject position in mention order.
    masks: tuple
    endings: frozenset
    background: frozenset

    @classmethod
    def fit(cls, examples):
        masks = [0, 0, 0]
        verbs, other = set(), set()
        for text, subject, verb, obj in examples:
            sentence = _sentence(text, (subject, obj))
            key = _position(sentence, verb)
            if key is None:
                raise ValueError("invalid annotated observation")
            words, positions = sentence
            masks[key] |= 1 << positions.index(words.index(subject))
            verbs.add(verb)
            other.update(w for w in words if _word(w))
        if not verbs:
            raise ValueError("missing observations")
        return cls(tuple(masks), frozenset(v[-1] for v in verbs), frozenset(other - verbs))

    def read(self, text, names, verb):
        sentence = _sentence(text, names)
        key = _position(sentence, verb)
        if key is None or self.masks[key] not in (1, 2):
            return None
        words, positions = sentence
        subject = self.masks[key] - 1
        return words[positions[subject]], verb, words[positions[1-subject]]

    def discover(self, text, names):
        """Conservative suffix heuristic. Even a second plausible verb vetoes a reading."""
        sentence = _sentence(text, names)
        if sentence is None:
            return None
        candidates = [w for w in sentence[0] if _word(w) and w[-1] in self.endings
                      and w not in self.background]
        return self.read(text, names, candidates[0]) if len(candidates) == 1 else None

    def pack(self):
        blob = json.dumps(dict(schema="11dg-1", masks=self.masks, endings=sorted(self.endings),
                               background=sorted(self.background)), separators=(",", ":")).encode()
        if len(blob) > _LIMIT:
            raise ValueError("role package exceeds budget")
        return blob

    @classmethod
    def load(cls, path, digest):
        with Path(path).open("rb") as f:
            blob = f.read(_LIMIT + 1)
        if len(blob) > _LIMIT or sha256(blob).hexdigest() != digest:
            raise ValueError("invalid role package")
        data = parse_json(blob)
        masks = data.pop("masks", None)
        endings = data.pop("endings", None)
        background = data.pop("background", None)
        if (data != {"schema": "11dg-1"} or type(masks) is not list or len(masks) != 3
                or any(type(v) is not int or not 0 <= v <= 3 for v in masks) or not any(masks)
                or type(endings) is not list or not endings
                or any(not _word(v) or len(v) != 1 for v in endings)
                or type(background) is not list or not all(map(_word, background))
                or len(set(endings)) != len(endings) or len(set(background)) != len(background)):
            raise ValueError("invalid role parameters")
        return cls(tuple(masks), frozenset(endings), frozenset(background))
