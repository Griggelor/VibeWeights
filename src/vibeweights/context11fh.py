"""Reversible, independently corroborated judgements per EW world."""
from collections import Counter
from dataclasses import astuple
from hashlib import sha256
import json
from random import Random

from .binding11ew import restore as replay
from .contrast11ew2 import Gate, Review, learn
from .inquiry11fb import Reader, propose
from .tensor11cn import parse_json


def independent(origins):
    """Host supplies the complete declared ancestors of beta and delta."""
    if (type(origins) is not tuple or len(origins) != 2 or any(
            type(group) is not tuple or not 1 <= len(group) <= 64
            or any(type(name) is not str or not name.isascii() or not name.isalnum()
                   or len(name) > 64 for name in group)
            or len(group) != len(set(group)) for group in origins)):
        raise ValueError('missing or invalid teacher ancestry')
    return set(origins[0]).isdisjoint(origins[1])


def study(binding, reports, contexts, policy, seed, budget, teacher, origins):
    """Four replies buy two separate decisions. No cross-world inference."""
    distinct = independent(origins)
    if policy not in ('observed', 'mixed', 'free', 'random'):
        raise ValueError('invalid selection')
    pool = list(propose(binding, reports, contexts))
    if type(budget) is not int or budget % 4 or not 0 < budget <= 4 * min(256, len(pool)):
        raise ValueError('invalid budget')
    count = budget // 4
    seen = sum(q.demand > 0 for q in pool)
    if ((policy == 'observed' and seen < count)
            or (policy == 'mixed' and (count % 2 or min(seen, len(pool)-seen) < count//2))):
        raise ValueError('insufficient candidates')
    Random(seed).shuffle(pool)
    successes, attempts = Counter(), Counter()

    def priority(q):
        if policy == 'random':
            return 0
        action = q.target.split()[-1]
        return (q.demand + 1) * (successes[action] + 1) / (attempts[action] + 2)

    asked, records = [], []
    for i in range(count):
        options = pool
        if policy in ('observed', 'mixed'):
            observed = policy == 'observed' or i < count//2
            options = [q for q in pool if bool(q.demand) == observed]
        q = max(options, key=priority)
        pool.remove(q)
        asked.append(q)
        action = q.target.split()[-1]
        for target in (q.target, q.check):
            blocked = target.split()[0] + ' ' + q.blocked.split(' ', 1)[1]
            pair = []
            for name in ('beta', 'delta'):
                value = teacher(blocked, target, name)
                if type(value) is not bool:
                    raise ValueError('non-binary teaching reply')
                pair.append(Review(target, value, name))
            records.extend(pair)
            attempts[action] += 1
            successes[action] += int(distinct and all(r.permit for r in pair))
    return tuple(records), tuple(asked)


def readers(binding, records, origins):
    """Validate both diagonals via EW2, then require within-world agreement.

    The third reader is an explicit unsafe name-only ablation. It is never
    used to select questions or create a credential for the first reader.
    """
    distinct = independent(origins)
    if (type(records) is not tuple or not 0 < len(records) <= 1024 or len(records) % 4
            or any(type(r) is not Review or type(r.text) is not str or
                   r.source != ('beta', 'delta')[i % 2] for i, r in enumerate(records))):
        raise ValueError('expected complete contrasts')
    first, second = records[::2], records[1::2]
    if any(a.text != b.text for a, b in zip(first, second, strict=True)):
        raise ValueError('reviews of different targets')
    if any(a.text.split()[1:] != b.text.split()[1:]
           for a, b in zip(first[::2], first[1::2], strict=True)):
        raise ValueError('unpaired relation')
    legacy = learn(binding, first[::2], second[1::2])
    learn(binding, first[1::2], second[::2])
    guard = learn(binding)
    school = binding.revoke().active.council.school
    anchors = {w for w, _, n in school.router.weights if n >= 2}
    if any(len(r.text.split()) != 3 or r.text.split()[0] not in anchors for r in first):
        raise ValueError('expected canonical questions')
    relations = {}
    for a, b in zip(first, second, strict=True):
        prior = binding.ask(school.scope, a.text, school.cues[0])
        if guard.decide(school.scope, a.text, school.cues[0])[1] != 'deferred':
            raise ValueError('expected an open question')
        if a.permit == b.permit:
            relations[tuple(a.text.split()[1:]), prior.world] = a.permit
    local = Gate(binding, tuple(sorted(relations.items())))
    return Reader(local if distinct else guard), Reader(legacy if distinct else guard), Reader(local)


def encode(ew_pin, records):
    return json.dumps(dict(schema='vw-fh-1', ew=ew_pin, records=list(map(astuple, records))),
                      separators=(',', ':')).encode()


def restore(raw, pin, origins, ew_raw, ew_pin, eq_raw, eq_pin, parent):
    """Host pins EW and this record separately and reasserts current origins."""
    if type(raw) is not bytes or len(raw) > 4 << 20 or sha256(raw).hexdigest() != pin:
        raise ValueError('changed reviews')
    data = parse_json(raw)
    rows = data.get('records')
    if (type(rows) is not list
            or len(rows) > 1024
            or any(type(r) is not list or len(r) != 3 for r in rows)):
        raise ValueError('malformed reviews')
    records = tuple(Review(*r) for r in rows)
    if encode(ew_pin, records) != raw:
        raise ValueError('foreign or noncanonical reviews')
    return readers(replay(ew_raw, ew_pin, eq_raw, eq_pin, parent), records, origins)
