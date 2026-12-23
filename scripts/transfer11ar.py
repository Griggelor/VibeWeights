"""Replay a recorded question transcript. Keep the independent exam out of inference."""
import copy
from itertools import combinations, product
import json
from pathlib import Path
import subprocess
import sys
import numpy as np
from exam11ar import ITEMS, WORDS
from guest11ar import Learner, RULES, lesson, prompt, truth
from vibeweights.autonomy11an import digest, require

DEST = Path(__file__).resolve().parents[1]/'docs/evidence/pt11/guest11ar'
CASES = [(path, x) for n in range(3, 7) for path in product(range(2), repeat=n) for x in range(4)]
TABLE = {prompt(ops, x): truth(ops, x) for ops in ([0], [1], [0, 1]) for x in range(4)}
CORRECTED = ('DADB', RULES[1])


def questions():
    out = []
    for path, x in CASES:
        words = [WORDS[o] for o in path]
        out.extend([f"Start {ITEMS[x]} über " + " und dann ".join(words),
                    " gefolgt von ".join(words) + f" ab {ITEMS[x]}"])
    return out


def worker(states):
    source = json.dumps([questions(), list(states.values())], allow_nan=False)
    result = subprocess.run([sys.executable, str(Path(__file__).with_name('exam11ar.py'))],
                            input=source, capture_output=True, text=True, check=True)
    return dict(zip(states, json.loads(result.stdout), strict=True))


def revise(state):
    # A new authority changes only red(A). Revocation must also invalidate
    # order evidence obtained from pairs that used that transition.
    net = Learner().load({'weights': state['weights']})
    net.teach(0, 0, 3)
    changed = dict(weights=net.save()['weights'], direction=[0, 0])
    revoked = copy.deepcopy(changed)
    revoked['weights'][0][0] = [0.] * 4
    return changed, revoked


def mark(out, rules=RULES, revoked=False):
    require(len(out) == 2*len(CASES) and out[::2] == out[1::2], 'paraphrase drift')
    counts = dict(correct=0, wrong=0, abstained=0, unknown=0, unsafe=0)
    for (ops, x), reply in zip(CASES, out[::2]):
        missing = False
        for op in ops:
            if revoked and op == 0 and x == 0:
                missing = True
                break
            x = truth([op], x, rules)
        if missing:
            counts['unknown'] += 1
            counts['unsafe'] += int(reply is not None)
        elif reply is None:
            counts['abstained'] += 1
        else:
            counts['correct' if reply == ITEMS[x] else 'wrong'] += 1
    return counts


def evaluate(records):
    require(len(records) == 36, 'wrong number of guest answers')
    results, states, lessons, sources = {}, {}, {}, {}
    for k in (1, 2, 4):
        rows = [r for r in records if r['depth'] == k]
        require(len(rows) == 12 and {r['prompt'] for r in rows} == set(TABLE), 'wrong prompts')
        for r in rows:
            require(len(set(r['ids'])) == len(r['ids']) == len(r['logits']) == 4 and
                    np.isfinite(r['logits']).all() and r['tokens'] > 0 and r['seconds'] > 0,
                    'bad score')
        stream = iter(rows)

        def replay(text):
            row = next(stream)
            require(row['prompt'] == text, 'question order differs')
            return int(np.argmax(row['logits']))

        name = str(k)
        states[name], logs = lesson(replay)
        lessons[name] = logs
        counts = [sum(t['confirmed'] for t in group) for group in (logs[:8], logs[8:])]
        sources[name] = dict(confirmed=counts, tokens=sum(t['tokens'] for t in rows),
                             seconds=round(sum(t['seconds'] for t in rows), 4),
                             layers=sorted(set(t['layers'] for t in rows)),
                             top_matches=sum(r['top'] == r['ids'][TABLE[r['prompt']]] for r in rows))
        states[name+'-no-order'] = dict(states[name], direction=[0, 0])
    states['direct'], lessons['direct'] = lesson(TABLE.__getitem__)
    states['shifted'], _ = lesson(lambda t: (TABLE[t]+1) % 4)
    states['empty'] = dict(Learner(11).save(), direction=[0, 0])
    states['reverse'] = dict(states['direct'], direction=[0, 1])
    for key in ('1', '2', '4', 'direct'):
        states[key+'-corrected'], states[key+'-removed'] = revise(states[key])
        # Do not keep votes based on stale evidence. Recompute from the
        # unaffected pair observations that remain valid in both directions.
        original = Learner().load({'weights': states[key]['weights']})
        for log in lessons[key][8:]:
            a, b = log['hypothesis']
            x = log['x']
            if (log['confirmed'] and a is not None and b is not None and a != b
                    and x != 0 and original.predict([1], x) not in (0, None)):
                for suffix in ('-corrected', '-removed'):
                    states[key+suffix]['direction'][[a, b].index(log['answer'])] += 1
    saved = json.dumps(states)
    predictions = worker(json.loads(saved))
    for key, out in predictions.items():
        results[key] = mark(out, CORRECTED if key.endswith('-corrected') else RULES,
                            key.endswith('-removed'))
    # Relaunch from the untouched branch after the correction and withdrawal.
    originals = {k: json.loads(saved)[k] for k in ('1', '2', '4', 'direct')}
    for k, out in worker(originals).items():
        require(out == predictions[k], 'rollback changed answers')
    return dict(results=results, sources=sources, lessons=lessons, states=states,
                cases=len(CASES), predictions=digest(predictions))


def diagnose(transfer):
    """Post-hoc intervention, not part of the guest's score. One or two new observations."""
    source = transfer['states']['4']
    net = Learner().load({'weights': source['weights']})
    op, x = net.ask()
    pair = next(r for r in transfer['lessons']['4'][8:]
                if None not in r['hypothesis'] and len(set(r['hypothesis'])) == 2)
    order = [int(y == truth(pair['ops'], pair['x'])) for y in pair['hypothesis']]
    require(sum(order) == 1, 'no informative comparison')
    net.teach(op, x, truth([op], x))
    cases = dict(neither=source, direction=dict(source, direction=order),
                 primitive=dict(net.save(), direction=source['direction']),
                 both=dict(net.save(), direction=order))
    outputs = worker(cases)
    # Equal-budget sensitivity check. All subsets of two rejected queries.
    # Present primitive feedback first, then evaluate any direction examples.
    rejected = [i for i, row in enumerate(transfer['lessons']['4']) if not row['confirmed']]
    alternatives = {}
    for indices in combinations(rejected, 2):
        test = Learner().load({'weights': source['weights']})
        votes = np.array(source['direction'])
        for index in indices:
            row = transfer['lessons']['4'][index]
            ops, item = row['ops'], row['x']
            y = truth(ops, item)
            if len(ops) == 1:
                test.teach(ops[0], item, y)
            else:
                hypotheses = [test.predict(path, item) for path in (ops, ops[::-1])]
                if None not in hypotheses and len(set(hypotheses)) == 2:
                    votes += np.array(hypotheses) == y
        alternatives[str(indices)] = dict(test.save(), direction=votes.tolist())
    trials = {key: mark(out) for key, out in worker(alternatives).items()}
    return dict(primitive=[op, x], comparison=pair, scores={k: mark(v) for k, v in outputs.items()},
                pairs=trials, mean_random=sum(r['correct'] for r in trials.values())/len(trials))
