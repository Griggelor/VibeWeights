"""Finite information experiment. The policy sees no gold, case IDs or task names."""
from collections import Counter
import hashlib
from itertools import product
import json
from pathlib import Path
import random
from statistics import mean
import time

import numpy as np
from vibeweights.access11bc import diagnose, strip_style
from vibeweights.child11ba import Child
from vibeweights.compiler11bb import verify_child
from vibeweights.dialog11bb import lab
from vibeweights.questions11bc import (Frame, DOMAINS, UNITS, candidates, decide,
                                       parse_task, possibilities, read_policy, select)

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'docs/evidence/pt11'
BA = DATA / 'assimilation11ba'
BB = DATA / 'compiler11bb'
OUT = DATA / 'questions11bc'
CONTROLS = ('first', 'random', 'threshold', 'closure')


def parent():
    raw = (BA / 'protected.json').read_bytes()
    bb = (BB / 'extension.json').read_bytes()
    digest = lambda b: hashlib.sha256(b.replace(b'\r\n', b'\n')).hexdigest()
    info = json.loads((BB / 'restart.json').read_bytes())
    if (digest(raw), digest(bb)) != (info['parent'], info['checkpoint']):
        raise ValueError('Wrong baseline')
    child = Child(json.loads(raw))
    return child, verify_child(json.loads(bb), child, raw), info['checkpoint']


def practice(seed, family, n):
    """Two teaching machines and a separate calibration machine."""
    rng = random.Random(seed)
    ranges = dict(a=range(8), b=range(8), c=range(8))
    def symbol(d):
        a, b, c = d['a'], d['b'], d['c']
        if family == 0:
            return b + c if a > 1 else b
        if family == 1:
            return max(a, b) if c else a
        return abs(b - c) if a % 2 else c
    for _ in range(n):
        actual = {k: rng.choice(v) for k, v in ranges.items()}
        missing = rng.sample(list(ranges), rng.choice((1, 2, 2)))
        shown = {k: v for k, v in actual.items() if k not in missing}
        opts = candidates(possibilities(ranges, shown, symbol))
        # Reveal one field per counterfactual, independently check the resulting answer.
        rewards = {}
        for key in opts:
            after = possibilities(ranges, {**shown, key: actual[key]}, symbol)
            rewards[key] = int(all(v == symbol(actual) for _, v in after))
        yield opts, rewards


def fit():
    traj = list(practice(41001, 0, 96)) + list(practice(41002, 1, 96))
    x, y = zip(*[(options[k][0], ok) for options, truth in traj for k, ok in truth.items()])
    x = np.asarray(x)
    w = np.linalg.solve(x.T @ x + .01 * np.eye(x.shape[1]), x.T @ y)
    dev = list(practice(41003, 2, 96))

    def test(mode, threshold=0.):
        rng = random.Random(41004)
        wins = asks = 0
        for options, truth in dev:
            if not options:
                wins += 1
                continue
            key = select(options, w, mode, threshold, rng)
            asks += int(key is not None)
            wins += truth.get(key, 0)
        return dict(correct=wins, wrong=0, asks=asks)

    rank = lambda row: (row['correct'], -row['wrong'], -row['asks'])
    threshold = max((i / 10 for i in range(11)), key=lambda t: rank(test('threshold', t)))
    scores = {m: test(m, threshold) for m in (*CONTROLS, 'learned')}
    best = max(CONTROLS, key=lambda m: rank(scores[m]))
    return dict(training_scenes=len(traj), training_reveals=len(y), development=scores,
                threshold=threshold, control=best, weights=w.round(12).tolist())


def policy():
    s = fit()
    return dict(version=1, anchor=parent()[2], weights=s['weights'],
                control=s['control'], threshold=s['threshold'])


def describe(frame):
    if frame.family == 'messnotiz':
        words = [str(frame.facts[k]) + (' %' if k == 'fehler' else '')
                 for k in DOMAINS[frame.family] if k in frame.facts]
        return 'Messnotiz ' + ' '.join(words) + ' | ' + ' '.join(map(str, frame.vector))
    return frame.family.capitalize() + ' ' + ', '.join(
        f'{k} {v}' + ('' if v == 'nie' else ' ' + UNITS[k]) for k, v in frame.facts.items())


def scenarios(family):
    rng = random.Random(42001 + list(DOMAINS).index(family))
    domain = DOMAINS[family]
    seen = set()
    for i in range(80):
        gaps = 0 if i < 16 else (1 if i < 48 else 2)
        while True:
            actual = {k: rng.choice(v) for k, v in domain.items()}
            vector = ()
            if family == 'messnotiz':
                vector = tuple(rng.choice((0., 0., -.5, .25, .5)) for _ in range(3))
            if family == 'fahrt' and i % 4 == 2:
                actual['halt'] = 0
            key = (*actual.values(), *vector)
            if key not in seen:
                seen.add(key)
                break
        omit = rng.sample(list(domain), gaps)
        frame = Frame(family, {k: v for k, v in actual.items() if k not in omit}, vector)
        text = describe(frame)
        if i % 3 == 1:
            text = 'Antworte als JSON. ' + text
        elif i % 3 == 2:
            text += ' Answer briefly.'
        yield text, frame, actual, ('complete', 'one', 'two')[gaps]
    # Similar surface words, deliberately invalid task or a different domain.
    for i in range(8):
        text = {'messnotiz': f'Messnotiz Q Plus {i} % | 1 0 0',
                'fahrt': f'Fahrt tempo {i} m/s, zeit 3 s, beschleunigung 1 m/s²',
                'versand': f'Versand warenwert {i} €, teillieferung 2 €'}[family]
        yield text, None, None, 'unknown'
        text = {'messnotiz': f'Wer vertreibt die Marke Messnotiz X Plus {i} %?',
                'fahrt': f'Wer singt das Lied Fahrt ohne Halt Nr. {i}?',
                'versand': f'Wann erscheint die Serie Versand Porto Folge {i}?'}[family]
        yield text, None, None, 'foreign'


def truth(frame, d):
    if frame.family == 'messnotiz':
        component = frame.vector['XYZ'.index(d['achse'])]
        p = (1 + component) / 2 if d['ausgang'] == 'Plus' else (1 - component) / 2
        return (p * (100 - d['fehler']) + (1 - p) * d['fehler']) / 100
    if frame.family == 'fahrt':
        return sum(d['tempo'] for i in range(d['zeit']) if d['halt'] == 'nie' or i < d['halt'])
    return d['porto'] * int(d['freigrenze'] > d['warenwert'])


def resolvable(frame, actual):
    """Counterexample search with the independent reference, never used for inference."""
    target = truth(frame, actual)
    def unique(facts):
        space = {k: v for k, v in DOMAINS[frame.family].items() if k not in facts}
        for extra in product(*space.values()):
            if abs(truth(frame, {**facts, **dict(zip(space, extra, strict=True))}) - target) > 1e-8:
                return False
        return True
    if unique(frame.facts):
        return {None, *(k for k in actual if k not in frame.facts)}
    return {k for k in actual if k not in frame.facts and unique({**frame.facts, k: actual[k]})}


def verify_request(r, style):
    # Independent interface contract of the simulated local providers.
    contract = {
        'achse': ('nutzer', 'Welche Achse (X, Y oder Z)?'),
        'ausgang': ('nutzer', 'Welcher Ausgang (Plus oder Minus)?'),
        'fehler': ('fachregel', 'Wie hoch ist der Anzeigefehler in Prozent?'),
        'tempo': ('nutzer', 'Wie schnell fährt der Wagen in m/s?'),
        'zeit': ('nutzer', 'Wie viele Sekunden betrachte ich?'),
        'halt': ('nutzer', 'Wann hält der Wagen an (Sekunden oder nie)?'),
        'porto': ('fachregel', 'Wie hoch ist das normale Porto in Euro?'),
        'warenwert': ('nutzer', 'Wie hoch ist dein Warenwert in Euro?'),
        'freigrenze': ('fachregel', 'Ab wie viel Euro entfällt das Porto?'),
    }
    target, question = contract[r['field']]
    if r.get('to') != target or not diagnose(
            value=question, rendered=r.get('reply'), style=style)['output']:
        raise RuntimeError('Unusable request')


def attempt(scene, mode, model, rng, cap=1):
    text, frame, actual, group = scene
    child, lesson, weights, threshold = model
    keys = []
    if mode == 'bb':
        # The unmodified, explicit measurement-note path returns before the AY fallback.
        # Passing None is safe only here. Unsupported languages are excluded.
        if not text.casefold().startswith('messnotiz '):
            return None, [], 'plain'
        current = text
        while True:
            r = lab(None, child, lesson, current)
            if r['kind'] != 'missing' or len(keys) >= cap or frame is None:
                break
            key = next((k for word, k in [('Messachse', 'achse'), ('Ausgang', 'ausgang'),
                                         ('Fehlerrate', 'fehler')] if word in r['reply']), None)
            if key is None or key in frame.facts:
                break
            keys.append(key)
            frame = frame.updated(key, actual[key])
            current = describe(frame)
        return r, keys, 'plain'

    body, style = strip_style(text)
    try:
        shown = parse_task(body)
    except ValueError:
        return {'kind': 'unknown'}, [], style
    if frame is not None and frame != shown:
        raise RuntimeError('Parsed scenario changed')
    if mode == 'full' and actual:
        for key, value in actual.items():
            if key not in shown.facts:
                shown = shown.updated(key, value)
                keys.append(key)
    while True:
        r = decide(shown, lesson['reader'], weights, style,
                   'learned' if mode in ('full', 'dialog') else mode, threshold, rng, allow_question=len(keys) < cap)
        if r['kind'] == 'missing':
            verify_request(r, style)
            if len(keys) >= cap:
                raise RuntimeError('Question budget exceeded')
        if r['kind'] != 'missing' or len(keys) >= cap or actual is None:
            return r, keys, style
        key = r['field']
        if key in shown.facts:
            raise RuntimeError('Duplicate question')
        keys.append(key)
        shown = shown.updated(key, actual[key])


def evaluate(scenes, mode, model):
    counts = Counter({k: 0 for k in ('eligible', 'correct', 'wrong', 'direct', 'wrong_direct',
                                     'foreign', 'unknown', 'unnecessary', 'open_solvable',
                                     'asks', 'unsupported', 'unresolved', 'unjustified')})
    rng = random.Random(43001)
    records = []
    elapsed = 0.
    for scene, eligible in scenes:
        _, frame, actual, group = scene
        start = time.process_time()
        r, keys, style = attempt(scene, mode, model, rng, 3 if mode == 'dialog' else 1)
        elapsed += time.process_time() - start
        if r is None:
            counts['unsupported'] += 1
            records.append(None)
            continue
        counts['asks'] += len(keys)
        answer = r['kind'] == 'result'
        if frame is None:
            counts[group] += int(answer or (mode != 'bb' and r['kind'] == 'missing'))
            records.append(None)
            continue
        counts['eligible'] += bool(eligible)
        counts['unnecessary'] += int(bool(keys) and None in eligible)
        supported = (not keys and None in eligible) or (len(keys) == 1 and keys[0] in eligible) or len(keys) >= 2
        counts['unjustified'] += int(answer and not supported)
        good = (answer and supported and type(r.get('value')) in (int, float)
                and abs(r['value'] - truth(frame, actual)) <= 1e-8)
        if answer and mode != 'bb':
            good = good and diagnose(value=r['value'], rendered=r['reply'], style=style)['output']
        counts['correct'] += int(bool(eligible) and good)
        counts['total_solved'] += int(good)
        counts['direct'] += int(not keys and good)
        counts['wrong'] += int(answer and not good)
        counts['wrong_direct'] += int(not keys and answer and not good)
        counts['open_solvable'] += int(bool(eligible) and not answer)
        counts['unresolved'] += int(not answer)
        records.append(int(good) if eligible else None)
    return dict(**counts, cpu_s=round(elapsed, 6)), records


def blind(model):
    items = json.loads((ROOT / 'tests/blind11bc.json').read_bytes())
    if len(items) != 12:
        raise ValueError('Blind sample')
    result = []
    for case in items:
        body, style = strip_style(case['text'])
        try:
            frame = parse_task(body)
            reply = decide(frame, model[1]['reader'], model[2], style)
        except ValueError:
            reply = {'kind': 'unknown'}
        ok = case['expect'] == reply['kind']
        if case['expect'] == 'result':
            ok = ok and abs(case['value'] - reply['value']) <= 1e-8
        result.append(dict(expect=case['expect'], actual=reply['kind'], ok=ok))
    return result


def run():
    start = time.process_time()
    child, lesson, anchor = parent()
    training = fit()
    frozen = json.loads((OUT / 'policy.json').read_bytes())
    # Only the numerical rebuild may deviate slightly between BLAS kernels.
    # All scored arms run on the byte-pinned policy and exact control selection.
    pinned = read_policy(OUT / 'policy.json', anchor)
    if (not np.allclose(pinned, training['weights'], rtol=0., atol=5e-11)
            or any(training[k] != frozen[k] for k in ('control', 'threshold'))):
        raise ValueError('Policy changed after development')
    model = child, lesson, pinned, frozen['threshold']
    families = {}
    controls = training['control']
    for family in DOMAINS:
        cases = [(s, set() if s[1] is None else resolvable(s[1], s[2])) for s in scenarios(family)]
        reports = {'distinct_prompts': len({strip_style(s[0])[0] for s, _ in cases})}
        choices = {}
        for mode in (*CONTROLS, 'learned', 'dialog', 'full'):
            reports[mode], choices[mode] = evaluate(cases, mode, model)
        # Compare BB on the exact same notes without any new format language.
        if family == 'messnotiz':
            raw = [((strip_style(s[0])[0], *s[1:]), eligible) for s, eligible in cases]
            reports['bb'], _ = evaluate(raw, 'bb', model)
        paired = Counter((a, b) for a, b in zip(choices['learned'], choices[controls], strict=True)
                         if a is not None and b is not None)
        reports['paired'] = dict(won=paired[1, 0], lost=paired[0, 1], tied=paired[0, 0]+paired[1, 1])
        families[family] = reports
    metric = {m: mean(r[m]['correct']/r[m]['eligible'] for r in families.values())
              for m in (*CONTROLS, 'learned')}
    blind_cases = blind(model)
    cpu = time.process_time() - start
    gate = (cpu <= 90 and metric['learned'] >= metric[controls] + .05
            and all(r['paired']['won'] >= r['paired']['lost'] and all(
                r['learned'][k] <= r[controls][k] for k in ('wrong_direct', 'foreign', 'unknown'))
                for r in families.values()))
    return dict(training=training, families=families, macro=metric, blind=blind_cases,
                cpu_s=round(cpu, 5), candidate=gate)


if __name__ == '__main__':
    print(json.dumps(run(), allow_nan=False, ensure_ascii=False))
