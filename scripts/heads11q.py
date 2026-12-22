"""Diagnostic continuation of inherited PT11O growing heads on PT11Q tasks.

Each ordered world is one phase, with exactly one update per supplied example.
Only a private copy of the pupil is changed. Labels supervise the two existing
heads; the old method selectors are left untouched. The extra boundary is a
raw input, not a precomputed answer or world identifier.
"""
from copy import deepcopy

from vibeweights.routes11o import neural_inputs


def inputs(pupil, x):
    """Adapt a seven-field PT11Q example to the inherited PT11O representation."""
    source, gate, old, sign, size, boundary, goal = x
    episode = ({'source': source, 'target': old},
               [('source', 'target', gate, sign, size)], goal)
    # neural_inputs computes both peer predictions before either head is trained.
    return [{**features, 'boundary': boundary / 25.0}
            for features in neural_inputs(pupil, episode)]


def _near(pupil, rows):
    joint = 0
    for x, labels in rows:
        features = inputs(pupil, x)
        guess = tuple(int(h.predict(v) >= .5) for h, v in zip(pupil.heads, features, strict=True))
        joint += guess == tuple(labels)
    return {'joint': joint, 'total': len(rows)}


def _retention(pupil, past):
    result = {'combined': [], 'neural': []}
    for text, a, b in past:
        for key, values in zip(result, pupil.forecast(text), strict=True):
            result[key].append(int(tuple(int(p >= .5) for p in values) == (a, b)))
    return result


def _retention_change(before, after):
    result = {}
    if set(before) != set(after):
        raise ValueError('retention keys do not match')
    for key in before:
        a, b = before[key], after[key]
        if len(a) != len(b):
            raise ValueError('retention lengths do not match')
        result[key] = {'before': sum(a), 'after': sum(b), 'total': len(a),
                       'lost': sum(x > y for x, y in zip(a, b)),
                       'gained': sum(x < y for x, y in zip(a, b))}
    return result


def _head_change(before, after):
    """Compare weights already present at the start, preserving version identity."""
    diffs = []
    for old_head, new_head in zip(before['methods'], after['methods'], strict=False):
        diffs.append(abs(new_head['bias'] - old_head['bias']))
        for field in ('weights', 'unit_weights'):
            diffs.extend(abs(new_head[field].get(key, 0.) - value)
                         for key, value in old_head[field].items())
    if len(after['methods']) < len(before['methods']):
        raise ValueError('inherited versions disappeared')
    return {'existing_weights': len(diffs), 'changed_existing_weights': sum(d != 0 for d in diffs),
            'existing_weight_l1_change': sum(diffs),
            'existing_weight_max_change': max(diffs, default=0.),
            'units_before': len(before['units']), 'units_after': len(after['units']),
            'versions_before': len(before['methods']), 'versions_after': len(after['methods']),
            'features_before': len(before['features']), 'features_after': len(after['features']),
            'examples_before': before['examples'], 'examples_after': after['examples']}


def continue_heads(live, past, old, train, near):
    """Train a copied pupil sequentially and return JSON-safe phase diagnostics.

    ``train`` and ``near`` map world names to ordered ``(x, (goal, guard))``
    pairs. No near or old examples are used for updates. ``old`` is the
    per-example result of trial_transfer11o.retention on the original pupil.
    Results are diagnostic, and a masked or displaced route is not implied.
    """
    if list(train) != list(near):
        raise ValueError('train and near worlds must have the same order')
    parent_before = live.save()
    pupil = deepcopy(live.pupil)
    if len(pupil.heads) != 2:
        raise ValueError('expected two inherited heads')
    before_old = _retention(pupil, past)
    if before_old != old:
        raise ValueError('old retention does not match the supplied parent')
    phases = []
    for world, rows in train.items():
        heads_before = [head.state() for head in pupil.heads]
        near_before = _near(pupil, near[world])
        for x, labels in rows:
            features = inputs(pupil, x)
            if len(labels) != 2 or any(y not in (0, 1) for y in labels):
                raise ValueError('expected two binary labels')
            for h, feature, label in zip(pupil.heads, features, labels, strict=True):
                h.learn(feature, label)
        after_old = _retention(pupil, past)
        phases.append({'world': world, 'examples': len(rows),
                       'near_before': near_before, 'near_after': _near(pupil, near[world]),
                       'old': _retention_change(before_old, after_old),
                       'old_vs_initial': _retention_change(old, after_old),
                       'heads': [_head_change(b, h.state()) for b, h in zip(heads_before, pupil.heads, strict=True)]})
        before_old = after_old
    if live.save() != parent_before or _retention(live.pupil, past) != old:
        raise RuntimeError('protected parent changed')
    return {'phases': phases, 'parent_unchanged': True}
