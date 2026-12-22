"""Additional attribution, not a selection mechanism. Same pairs and budgets as PT11AK."""
import json
import sys
import numpy as np
from vibeweights.course11ak import teach, observe, schedule
from vibeweights.roles11ak import examples, evaluate, RANK, GROUP


def attribution(seed, ly, ty, lesson, test):
    ids, truth, _, _ = examples(seed, 1, ty, True)
    a, b = [test[c][idx].argmax(1) for c, idx in enumerate(ids, 1)]
    both = (a == ty[1][ids[0]]) & (b == ty[2][ids[1]])
    oracle = (RANK[1,a] < RANK[2,b], RANK[1,a] > RANK[2,b], GROUP[1,a] == GROUP[2,b])
    # Keep weights and selection fixed across the two exam inputs.
    observed = evaluate(seed, ly, ty, lesson, [test, [np.eye(6)[y] for y in ty]])
    ideal = evaluate(seed, ly, ty, [np.eye(6)[y] for y in ly], [test])
    result = {}
    for i, name in enumerate(('less', 'greater', 'group')):
        right = oracle[i] == (truth[i] > 0)
        if not right[both].all():
            raise ValueError('teacher drift')
        actual, corrected = observed[name]['warm'][-1]
        result[name] = dict(real=actual, corrected_exam=corrected, corrected_teaching=ideal[name]['warm'][-1][0],
                            oracle=int(right.sum()), both_recognized=int(both.sum()),
                            incidental=int((right & ~both).sum()))
    return result


if __name__ == '__main__':
    from material11ak import material
    train, monitor, lesson, test, _, manifest, _ = material(*sys.argv[1:])
    ly, ty = ([y for _, y in v] for v in (lesson, test))
    for seed in (16521, 16522, 17521, 17522):
        (net, _), _ = teach('gain', seed, train, monitor, schedule(seed, train))
        tasks = attribution(seed, ly, ty, observe(net, lesson), observe(net, test))
        print('PT11AK ORACLE ' + json.dumps(dict(seed=seed, manifest=manifest, tasks=tasks)))
