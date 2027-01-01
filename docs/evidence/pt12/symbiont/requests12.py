"""Ask another round using only question identifiers and remembered confidence."""
import json
from hashlib import sha256
from pathlib import Path
import study
from vibeweights import host_choice12 as control


def priorities():
    truth,probes,prior,extra,_ = study.course()
    def feedback(o):
        if o.key not in probes:
            raise ValueError('exam leak')
        return study.ok(truth,o.key,o.answer)
    a,b = (study.read(h,truth) for h in ('base','instruct'))
    sa,_ = study.learn(a,probes,prior,feedback,'latent')
    sb,_ = study.learn(b,probes,prior+extra,feedback,'latent')
    # Only this index of keys and source scores is retained next to the weights.
    index = {}
    for k in prior+extra:
        old = a[k].answer if k in sa else None
        chosen = control.choose('latent',old,sa.get(k,0),b[k].answer or None,sb[k])
        index[k] = (sa[k] if old==chosen else sb[k]) if chosen else None
    return probes,index


def schedule(probes,index):
    def rank(k):
        return sha256(('/'.join(('PT12F',*k))).encode()).digest()
    fixed = sorted(index,key=rank)[:42]
    active = sorted(index,key=lambda k:(index[k] is not None,index[k] or 0.,rank(k)))[:42]
    return dict(probes=probes,active=active,fixed=fixed)


if __name__=='__main__':
    print(json.dumps(schedule(*priorities()),indent=1))
