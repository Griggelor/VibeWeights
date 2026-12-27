"""Combine independent EQ3 receipts. No donor, teacher or live publication."""
from dataclasses import replace
from hashlib import sha256

from .demand11eo import Workshop
from .discovery11eq import Branch
from .experts11el import Council
from .retention11eq3 import restore
from .tensor11cn import parse_json
from .world11eh import Router


def assemble(base, receipts, expected):
    """Build from the authorized set, including when removing a member.

    The host supplies the original parent and current, trusted membership.
    Never accept a detached head as a substitute for its evidence. Sorting
    by content gives one history per set, irrespective of arrival order.
    """
    if (type(base) is not Workshop or type(receipts) is not tuple
            or type(expected) is not tuple or len(receipts) != len(expected)
            or any(type(raw) is not bytes for raw in receipts)
            or any(type(key) is not str for key in expected)):
        raise ValueError('invalid membership')
    old = base.council.school
    if any(w.startswith('eq-') for w in old.router.labels):
        raise ValueError('require the original parent')
    table = {sha256(raw).hexdigest(): raw for raw in receipts}
    if len(table) != len(receipts) or set(expected) != table.keys():
        raise ValueError('unapproved, missing or duplicate member')
    if not table:
        return Branch(base, base, (), 'empty')
    worlds = set(old.router.labels)
    weights = {row[0]:row for row in old.router.weights}
    denials, blocked = set(), set(old.router.withheld or ())
    history = list(old.history)
    wiring = list(base.council.wiring)
    witnesses = []
    for key in sorted(table):
        raw = table[key]
        branch = restore(raw, key, base.pin)
        member = branch.active.council.school
        extra = set(member.router.labels)-set(old.router.labels)
        if len(extra) != 1 or worlds & extra:
            raise ValueError('duplicate specialization')
        worlds.update(extra)
        wiring.extend((w, w) for w in extra)
        for word, world, n in member.router.weights:
            if world in extra:
                if word in weights:
                    raise ValueError('overlapping anchor')
                weights[word] = word, world, n
        denials.update(branch.denied)
        blocked.update(member.router.withheld)
        history.extend(member.history[len(old.history):])
        data = parse_json(raw)
        for text, cue, term, _, _ in data['training']+data['checks']:
            witnesses.append((text, cue, term, branch.ask(old.scope, text, cue)))

    router = Router(tuple(sorted(worlds)), tuple(sorted(weights.values())), tuple(sorted(blocked)))
    school = replace(old, router=router, history=tuple(history))
    active = Workshop(Council(school, tuple(sorted(wiring))))
    patterns = tuple(sorted(denials, key=lambda words: sorted(words)))
    joined = Branch(base, active, patterns, 'accepted')
    # Preserve prior successes including who answered. Some positive training
    # scenes already had competing anchors and could not be answered in EQ.
    for text, cue, term, before in witnesses:
        result = joined.ask(old.scope, text, cue)
        if (before.answer is not None and before != result
                or term is None and result != before
                or term is not None and result.reason == 'withheld'
                or result.answer is not None and result.answer != term):
            raise ValueError('cross-member regression')
    return joined
