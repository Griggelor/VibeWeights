"""One additional round. The updater has no access to the first two captures."""
from hashlib import sha256
import json
from pathlib import Path
import sys

from vibeweights import host_choice12 as control
import requests12
import study


def update(previous,index,asked,offers,audits,method):
    if set(offers)!=set(asked) or any(o.key in index for o in audits):
        raise ValueError('incorrect access')
    scores = control.assess(method,audits,[offers[k] for k in asked])
    answers = dict(previous)
    for k in asked:
        if bool(previous[k])!=(index[k] is not None):
            raise ValueError('inconsistent state')
        answers[k] = control.choose(method,previous[k],index[k] or 0.,
                                    offers[k].answer or None,scores[k])
    return answers


def follow(root,capture="chat"):
    truth,probes,prior,extra,unseen = study.course()
    keys = prior+extra
    original = (root/'base-to-instruct.vw').read_bytes()
    expected = json.loads((study.HERE/'results.json').read_bytes())['runs']['base>instruct']
    if sha256(original).hexdigest()!=expected['growth']['sha256']:
        raise ValueError('wrong initial learner')
    previous = study.cold(original,keys)
    probes2,index = requests12.priorities()
    if probes!=probes2 or set(index)!=set(keys):
        raise ValueError('invalid index')
    plan = requests12.schedule(probes,index)
    if json.loads(json.dumps(plan))!=json.loads((study.HERE/'requests.json').read_bytes()):
        raise ValueError('unexpected question plan')
    active,fixed = plan['active'],plan['fixed']
    pool = set(active+fixed)
    name = {'chat':'instruct','retry-instruct':'instruct','retry-base':'base'}[capture]
    protocol = 'PT12F-chat' if capture=='chat' else 'PT12G-examples'
    raw = (study.HERE/(capture+'.json')).read_bytes()
    if json.loads(raw)['protocol']!=protocol:
        raise ValueError('wrong capture')
    offers = study.read(name,pool.union(probes),capture)
    def feedback(o):
        if o.key not in probes:
            raise ValueError('unauthorized feedback')
        return study.ok(truth,o.key,o.answer)
    audits = control.probe([offers[k] for k in probes],feedback,12)
    filled = [k for k in keys if previous[k]]
    blank = [k for k in keys if not previous[k]]
    result = dict(sha256=sha256(raw).hexdigest(),overlap=len(set(active)&set(fixed)),
                  audits=sum(audits.values()),plans={})
    for name in ('active','fixed'):
        asked = plan[name]
        inputs = {k:offers[k] for k in asked}
        row = dict(gaps=len(set(asked)&set(blank)),methods={},
                   offers=study.evaluate(truth,asked,{k:o.answer for k,o in inputs.items()}))
        for method in ('overwrite','rate','output','latent'):
            answers = update(previous,index,asked,inputs,audits,method)
            if method=='latent':
                state,answers,packet = study.detach(answers,keys+unseen)
                row['weights'] = state
                row['unseen'] = study.evaluate(truth,unseen,answers)
                (root/(capture+'-'+name+'.vw')).write_bytes(packet)
            measured = study.measure(truth,filled,blank,previous,answers)
            measured['changes'] = [dict(key=k,before=previous[k],after=answers[k],
                         correct=study.ok(truth,k,answers[k])) for k in keys if previous[k]!=answers[k]]
            row['methods'][method] = measured
        result['plans'][name] = row
    return result


if __name__=='__main__':
    print(json.dumps(follow(Path(sys.argv[1]),*sys.argv[2:]),indent=1,sort_keys=True,ensure_ascii=True))
