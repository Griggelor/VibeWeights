"""Post-plan sensitivity check. Same questions, count positive/negative errors separately."""
import json
import numpy as np
from material11al import material
from vibeweights.bridges11al import examples, values, acquire, TASKS, SOURCE
from vibeweights.roles11ak import fit, predict
from vibeweights.course11ak import observe, schedule, withdraw
from vibeweights.course11al import teach


def confusion(truth, predicted):
    yes = truth > 0
    return [int(np.count_nonzero(yes & predicted)), int(np.count_nonzero(~yes & ~predicted))]


def diagnostics(seed, ly, ty, lesson, exams):
    source, target, exam = examples(seed,0,ly,False), examples(seed,1,ly,False), examples(seed,1,ty,True)
    sx, sy = values(lesson,source[0],0)
    x,y = values(lesson,target[0],1)
    results = {}
    for k,name in enumerate(TASKS):
        method = 'factor' if name == 'opposite' else 'ordered'
        prior = fit(method,sx[:SOURCE],sy[:SOURCE],source[1][k,:SOURCE])[1]
        scores = {}
        for arm in ('bridge','random','uncertain','transfer'):
            models, _ = acquire(x,y,target[1][k].__getitem__,method,
                                'bridge' if arm=='transfer' else arm,[seed,k,921],
                                prior if arm=='transfer' else None)
            scores[arm] = [[confusion(exam[1][k],predict(method,m,*values(e,exam[0],1)) >= 0)
                            for e in exams] for m in models]
        results[name] = scores
    return results


if __name__ == '__main__':
    train, monitor, lesson, test, sources, manifest = material()
    ly,ty = ([y for _,y in v] for v in (lesson,test))
    for seed in (16521,16522,17521,17522):
        plan = schedule(seed,train)
        _, filtered, reduced, _ = withdraw(plan,train,sources)
        saved = {}
        for phase, data, batches in [('main',train,plan), ('clean',reduced,filtered)]:
            nets, _ = teach('error',seed,data,monitor,batches)
            saved[phase] = diagnostics(seed,ly,ty,observe(nets[0],lesson),
                                       [observe(net,test) for net in (nets if phase=='main' else nets[-1:])])
        for name, arms in saved['main'].items():
            for kind, curves in arms.items():
                for v, extra in zip(curves,saved['clean'][name][kind],strict=True):
                    v.extend(extra)
        print('PT11AL BALANCE '+json.dumps(dict(seed=seed,manifest=manifest,tasks=saved['main']),
                                             separators=(',',':')),flush=True)
