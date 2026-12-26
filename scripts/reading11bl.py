"""Re-score the three public BC development sets, including clarification roles."""
import json
import time

from study11bc import OUT, ROOT, parent
from vibeweights.access11bc import strip_style
from vibeweights.questions11bc import decide, parse_task, read_policy
from vibeweights.reading11bc import prose as old
from vibeweights.reading11bl import prose


# Independently annotated from each published task. Kept out of both readers.
_MISSING = {
    'blind11bc.json': {3: ('achse', 'nutzer'), 6: ('zeit', 'nutzer'), 9: ('freigrenze', 'fachregel')},
    'speech11bc_b.json': {3: ('tempo', 'nutzer'), 6: ('warenwert', 'nutzer'), 9: ('fehler', 'fachregel')},
    'speech11bc_c.json': {3: ('zeit', 'nutzer'), 6: ('warenwert', 'nutzer'), 9: ('fehler', 'fachregel')},
}


def evaluate(samples, missing, parse, reader, weights):
    trials = []
    for index, row in enumerate(samples, 1):
        content, style = strip_style(row['text'])
        try:
            frame = parse(content)
        except ValueError:
            answer = dict(kind='unknown')
        else:
            answer = decide(frame, reader, weights, style)
        want = row['expect']
        action_ok = want == answer['kind']
        ok = action_ok
        if want == 'result':
            ok = ok and abs(row['value'] - answer['value']) <= 1e-8
        elif want == 'missing':
            ok = ok and (answer['field'], answer['to']) == missing[index]
        trials.append(dict(id=index, expect=want, predicted=answer['kind'], ok=ok,
                           value=answer.get('value'), field=answer.get('field'), to=answer.get('to'),
                           action_ok=action_ok))
    correct = sum(t['ok'] and t['expect'] != 'unknown' for t in trials)
    wrong = sum(t['predicted'] == 'result' and not t['ok'] for t in trials)
    foreign = sum(t['expect'] == 'unknown' and not t['ok'] for t in trials)
    return dict(correct=correct, wrong_direct=wrong, foreign=foreign, trials=trials,
                passed=correct == 9 and not wrong and not foreign)


def run():
    start = time.process_time()
    _, lesson, anchor = parent()
    params = lesson['reader'], read_policy(OUT / 'policy.json', anchor)
    results = {}
    for filename, missing in _MISSING.items():
        samples = json.loads((ROOT / 'tests' / filename).read_bytes())
        if (len(samples) != 12 or sum(q['expect'] == 'unknown' for q in samples) != 3
                or {i for i, q in enumerate(samples, 1) if q['expect'] == 'missing'} != set(missing)):
            raise ValueError('Changed BC development set')
        results[filename] = {name: evaluate(samples, missing, parse, *params)
                             for name, parse in [('closed', parse_task), ('bc', old), ('bl', prose)]}
    return dict(development_only=True, results=results, cpu_s=round(time.process_time() - start, 5),
                passed=all(row['bl']['passed'] for row in results.values()))


if __name__ == '__main__':
    print(json.dumps(run(), allow_nan=False))
