"""Closed-grammar, supervised readiness diagnostic; no external model is used."""
from dataclasses import dataclass
from itertools import permutations
import json
import re

TOKENS = ('daxelt', 'mippt', 'wuselt')
ROLES = ('plus', 'minus', 'transfer')
HYPOTHESES = tuple(dict(zip(TOKENS, p)) for p in permutations(ROLES))
NAME = r'[A-Z][a-z]+'
EVENT = re.compile(rf'({NAME}) (daxelt|mippt|wuselt) ({NAME})')
COUNTS = re.compile(rf'({NAME}) (0|[1-9][0-9]*)')

class Invalid(ValueError):
    """Malformed, inconsistent, or unusable evidence or story."""

def parse_counts(text):
    entries = text.split(', ')
    matches = [COUNTS.fullmatch(x) for x in entries]
    if len(entries) != 3 or any(m is None for m in matches):
        raise Invalid('malformed counts')
    result = {m.group(1): int(m.group(2)) for m in matches}
    if len(result) != 3:
        raise Invalid('duplicate name')
    return result

def parse_event(text, names):
    m = EVENT.fullmatch(text)
    if not m or m[1] not in names or m[3] not in names or m[1] == m[3]:
        raise Invalid('malformed event')
    return m.groups()

def apply(counts, event, mapping):
    a, token, b = event
    out = counts.copy()
    role = mapping[token]
    if role == 'plus':
        out[a] += 1
    elif role == 'minus':
        out[a] -= 1
    elif role == 'transfer':
        out[a] -= 1
        out[b] += 1
    else:
        raise Invalid('invalid role')
    if out[a] < 0:
        raise Invalid('insufficient quantity')
    return out

def parse_demo(text):
    m = re.fullmatch(r'Vorher: (.+)\. Ereignis: (.+)\. Nachher: (.+)\.', text)
    if not m:
        raise Invalid('malformed demonstration')
    before, after = parse_counts(m[1]), parse_counts(m[3])
    if before.keys() != after.keys():
        raise Invalid('identity mismatch')
    return before, parse_event(m[2], before), after

def matching(demos):
    result = []
    for mapping in HYPOTHESES:
        try:
            if all(apply(before, event, mapping) == after for before, event, after in demos):
                result.append(mapping)
        except Invalid:
            pass
    return result

@dataclass(frozen=True)
class Evidence:
    world: str
    records: tuple = ()

    def __post_init__(self):
        if not isinstance(self.world, str) or not re.fullmatch(r'[a-z0-9_-]+', self.world):
            raise Invalid('invalid world')

    def teach(self, world, demo_id, text):
        if world != self.world:
            raise Invalid('mixed worlds')
        if not isinstance(demo_id, str) or not re.fullmatch(r'[a-z0-9_-]+', demo_id):
            raise Invalid('invalid id')
        if not isinstance(text, str):
            raise Invalid('invalid demonstration')
        if any(i == demo_id for i, _ in self.records):
            raise Invalid('duplicate id')
        records = self.records + ((demo_id, text),)
        if not matching([parse_demo(t) for _, t in records]):
            raise Invalid('inconsistent evidence')
        return Evidence(self.world, records)

    def withdraw(self, demo_id):
        if demo_id not in dict(self.records):
            raise Invalid('unknown evidence')
        return Evidence(self.world, tuple(r for r in self.records if r[0] != demo_id))

    def dumps(self):
        return json.dumps({'version': 1, 'world': self.world, 'records': self.records}, sort_keys=True, separators=(',', ':'))

    @classmethod
    def loads(cls, text, expected_world, expected_records=None):
        def unique_object(pairs):
            result = {}
            for key, value in pairs:
                if key in result:
                    raise Invalid('duplicate JSON key')
                result[key] = value
            return result

        try:
            data = json.loads(text, object_pairs_hook=unique_object)
            if (not isinstance(data, dict)
                    or set(data) != {'version', 'world', 'records'}
                    or type(data['version']) is not int or data['version'] != 1
                    or data['world'] != expected_world
                    or not isinstance(data['records'], list)):
                raise Invalid('wrong evidence context or format')
            e = cls(expected_world)
            for record in data['records']:
                if (not isinstance(record, list) or len(record) != 2
                        or not all(isinstance(item, str) for item in record)):
                    raise Invalid('malformed record')
                e = e.teach(expected_world, record[0], record[1])
            if expected_records is not None and e.records != expected_records:
                raise Invalid('stale evidence')
            return e
        except (ValueError, TypeError, KeyError) as exc:
            raise Invalid('invalid or stale evidence') from exc

def parse_story(text):
    m = re.fullmatch(r'Am Anfang: ([^.]+)\. (.+)\. Wie viele Kugeln hat (' + NAME + r')\? Hat (' + NAME + r') mehr Kugeln als (' + NAME + r')\?', text)
    if not m:
        raise Invalid('malformed story')
    counts = parse_counts(m[1])
    events = [parse_event(s, counts) for s in m[2].split('. ')]
    if not events or any(n not in counts for n in m.groups()[2:]):
        raise Invalid('unknown name')
    return counts, events, m[3], m[4], m[5]

def answer(evidence, world, story):
    if world != evidence.world:
        raise Invalid('mixed worlds')
    counts, events, q, a, b = parse_story(story)
    answers = []
    for mapping in matching([parse_demo(t) for _, t in evidence.records]):
        state = counts
        for event in events:
            state = apply(state, event, mapping)
        answers.append((state[q], state[a] > state[b]))
    if not answers:
        raise Invalid('inconsistent evidence')
    return tuple(values[0] if all(v == values[0] for v in values) else None for values in zip(*answers))

