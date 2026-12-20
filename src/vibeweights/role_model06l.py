"""A small supervised linear baseline for German lesson roles.

The model retains weights and the learned non-name vocabulary, never examples.
"""
from collections import Counter
from itertools import permutations
import json

from .induction06l import tokens
from .lesson_de import Lesson
from .phrasing06 import name


def _valid_name(word):
    try:
        return name(word)
    except (ValueError, TypeError):
        return None


def _class_features(words, vocab):
    # Unknown words are collapsed so that specific training names cannot be
    # memorised, while the positions of words remain useful to the classifier.
    seq = [w if w in vocab else '*' for w in words]
    result = Counter({'bias': 1})
    for i, word in enumerate(seq):
        if word != '*':
            result['w:' + word] += 1
            result['pos:' + str(i) + ':' + word] += 1
    for a, b in zip(seq, seq[1:]):
        if a != '*' or b != '*':
            result['bi:' + a + ':' + b] += 1
    return result


def _role_features(words, index, vocab):
    result = Counter({'bias': 1, 'position:' + str(index): 1,
                      'from_end:' + str(len(words) - index - 1): 1})
    for offset in (-3, -2, -1, 1, 2, 3):
        pos = index + offset
        word = '^' if pos < 0 else '$' if pos >= len(words) else words[pos]
        if word not in vocab and word not in ('^', '$'):
            word = '*'
        result['context:' + str(offset) + ':' + word] += 1
    return result


def _score(weights, features):
    return sum(weights.get(feature, 0) * count for feature, count in features.items())


def _update(weights, features, amount):
    for feature, count in features.items():
        value = weights.get(feature, 0) + amount * count
        if value:
            weights[feature] = value
        else:
            weights.pop(feature, None)


class RoleModel:
    """Linear multiclass classifier and constrained linear role ranker."""

    def __init__(self, vocab, classes, class_weights, role_weights):
        self.vocab = frozenset(vocab)
        self.classes = tuple(tuple(label) for label in classes)
        self.class_weights = class_weights
        self.role_weights = role_weights

    @classmethod
    def fit(cls, pairs):
        rows = []
        names = set()
        for text, lesson in pairs:
            if not isinstance(lesson, Lesson) or not lesson.action or not lesson.kind:
                raise ValueError('Lesson erwartet')
            words = tokens(text)
            raw_names = (lesson.world, lesson.key) + ((lesson.value,) if lesson.value is not None else ())
            normalized = tuple(name(value).lower() for value in raw_names)
            if len(set(normalized)) != len(normalized):
                raise ValueError('Rollennamen müssen verschieden sein')
            if any(words.count(value) != 1 for value in normalized):
                raise ValueError('Jeder Rollenname muss genau einmal vorkommen')
            positions = tuple(words.index(value) for value in normalized)
            label = (lesson.action, lesson.kind, len(positions))
            rows.append((words, label, positions))
            names.update(normalized)
        if not rows:
            raise ValueError('Trainingsbeispiele fehlen')
        vocab = {word for words, _, _ in rows for word in words} - names
        classes = sorted({label for _, label, _ in rows})
        cw = {label: {} for label in classes}
        rw = {(arity, role): {} for arity in {x[2] for x in classes} for role in range(arity)}
        model = cls(vocab, classes, cw, rw)
        for _ in range(40):
            errors = 0
            for words, label, positions in rows:
                features = _class_features(words, vocab)
                pred = model._classify(features)
                if pred != label:
                    _update(cw[label], features, 1)
                    _update(cw[pred], features, -1)
                    errors += 1
                chosen = model._assign(words, label[2])
                if chosen is None:
                    raise ValueError('Trainingsbeispiel hat ungültige Rollennamen')
                if chosen != positions:
                    for role, (actual, wrong) in enumerate(zip(positions, chosen)):
                        if actual != wrong:
                            _update(rw[(label[2], role)], _role_features(words, actual, vocab), 1)
                            _update(rw[(label[2], role)], _role_features(words, wrong, vocab), -1)
                    errors += 1
            if not errors:
                break
        return model

    def _classify(self, features):
        return max(self.classes, key=lambda label: _score(self.class_weights[label], features))

    def _assign(self, words, arity):
        candidates = [i for i, word in enumerate(words)
                      if word not in self.vocab and _valid_name(word)]
        if len(candidates) < arity:
            return None
        features = {i: _role_features(words, i, self.vocab) for i in candidates}
        scores = {(role, i): _score(self.role_weights[(arity, role)], features[i])
                  for role in range(arity) for i in candidates}
        return max(permutations(candidates, arity),
                   key=lambda positions: sum(scores[(r, i)] for r, i in enumerate(positions)))

    def predict(self, text):
        try:
            words = tokens(text)
        except (ValueError, TypeError):
            return None
        label = self._classify(_class_features(words, self.vocab))
        positions = self._assign(words, label[2])
        if positions is None:
            return None
        values = [name(words[i]) for i in positions]
        if len(set(values)) != len(values):
            return None
        return Lesson(label[0], values[0], label[1], values[1],
                      values[2] if len(values) == 3 else None)

    def dumps(self):
        data = {'version': 1, 'vocab': sorted(self.vocab),
                'classes': [[list(label), self.class_weights[label]] for label in self.classes],
                'roles': [[list(key), self.role_weights[key]] for key in sorted(self.role_weights)]}
        return json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode('utf-8')

    @classmethod
    def loads(cls, raw):
        try:
            data = json.loads(raw.decode('utf-8'))
            if data['version'] != 1:
                raise ValueError('Unbekannte Modellversion')
            cw = {tuple(label): weights for label, weights in data['classes']}
            rw = {tuple(key): weights for key, weights in data['roles']}
            if not cw or any(len(label) != 3 or label[2] not in (2, 3) for label in cw):
                raise ValueError('Ungültige Klassen')
            if any((label[2], role) not in rw for label in cw for role in range(label[2])):
                raise ValueError('Fehlende Rollengewichte')
            return cls(data['vocab'], sorted(cw), cw, rw)
        except (KeyError, TypeError, UnicodeError, json.JSONDecodeError) as exc:
            raise ValueError('Ungültiges Modell') from exc
