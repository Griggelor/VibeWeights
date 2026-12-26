"""Separate post-pilot reader. Score the two fresh sources independently."""
import json
import time
from study11bc import ROOT, OUT, parent
from vibeweights.access11bc import strip_style
from vibeweights.questions11bc import parse_task, decide, read_policy
from vibeweights.reading11bc import prose


def evaluate(file, reader, weights):
    samples = json.loads((ROOT / 'tests' / file).read_bytes())
    if len(samples) != 12 or sum(q['expect'] == 'unknown' for q in samples) != 3:
        raise ValueError('Sample count')
    result = {}
    for procedure in (parse_task, prose):
        trials = []
        for i, sample in enumerate(samples, 1):
            cue, style = strip_style(sample['text'])
            try:
                frame = procedure(cue)
            except ValueError:
                answer = dict(kind='unknown')
            else:
                answer = decide(frame, reader, weights, style)
            want = sample['expect']
            same = want == answer['kind']
            if same and want == 'result':
                same = abs(sample['value'] - answer['value']) <= 1e-8
            trials.append(dict(id=i, expect=want, predicted=answer['kind'], ok=same))
        valid = sum(t['ok'] and t['expect'] != 'unknown' for t in trials)
        wrong = sum(t['predicted'] == 'result' and not t['ok'] for t in trials)
        foreign = sum(t['expect'] == 'unknown' and not t['ok'] for t in trials)
        result[procedure.__name__] = dict(correct=valid, wrong_direct=wrong, foreign=foreign,
                                          passed=valid >= 6 and not wrong and not foreign, trials=trials)
    return result


def run():
    start = time.process_time()
    _, lesson, anchor = parent()
    params = lesson['reader'], read_policy(OUT / 'policy.json', anchor)
    results = {file: evaluate(file, *params)
               for file in ('blind11bc.json', 'speech11bc_b.json', 'speech11bc_c.json')}
    seconds = time.process_time() - start
    if seconds > 10:
        raise RuntimeError('Budget')
    return dict(results=results, cpu_s=round(seconds, 5), adopted=False)


if __name__ == '__main__':
    print(json.dumps(run(), allow_nan=False))
