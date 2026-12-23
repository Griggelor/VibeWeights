"""Post-hoc localization only. Same episodes and timing, no new free choices."""
import sys
import json
import numpy as np
from confirm11ap import (SEEDS,DEST,parent,episodes,senses,indexed,observed,require,
                         replay,Experts,Routes,digest,ridge,emit,counts,answer,query)


def frozen(seed,key,x,q,trained):
    # Compare identical independent readouts, changing only the hidden features.
    before = Experts(seed)
    before._experts[key] = before._new(key,x.shape[1])
    return {name:(net.features(key,x),net.features(key,q))
            for name,net in [('initial',before),('adapted',trained)]}


def isolate(seed):
    pupil,basic,_ = parent(seed)
    proof = next(r for r in json.loads((DEST/'life.json').read_text()) if r['seed']==seed)
    rows = json.loads((DEST/f'events{seed}.json').read_text())
    require(proof['history']==digest(rows),'wrong history')
    raw,log = episodes('explore')
    exam,examlog = episodes('sealed')
    require(digest(log)==proof['manifest'] and all(p in (7,8) for _,p,_ in examlog),'manifest')
    train = senses(pupil.net,raw)
    test = senses(pupil.net,exam)
    full = replay(seed,train,rows)
    late = replay(seed,train,rows[360:])
    random = Routes('private',seed)
    random.arrange(3)
    encoders = {name:(senses(model,raw)[0],senses(model,exam)[0])
                for name,model in [('base',basic),('random',random)]}
    trajectory = {r['key']:r for r in json.loads((DEST/'trajectory.json').read_text())
                  if r['seed']==seed}
    for key in sorted(counts(rows)):
        ids = observed(rows,key)
        x,y = indexed(key,train,ids)
        q,target = indexed(key,test)
        def mse(v):
            return float(np.mean((v-target)**2))
        keep = mse(full.predict(key,q))
        restart = mse(late.predict(key,q))
        require(abs(keep-trajectory[key]['series'][-1])<1e-12,'different training')
        features = frozen(seed,key,x,q,full)
        features.update({k:(query(a[ids],key),query(b,key)) for k,(a,b) in encoders.items()})
        features.update(ao=(x,q),raw=(query(raw[ids,0],key),query(exam[:,0],key)))
        scores = {k:mse(ridge(a,y,b)) for k,(a,b) in features.items()}
        # Linear connection with the identical support and regularization above.
        emit('ISOLATE',seed=seed,key=key,early=sum(j<360 for j in ids),late=sum(j>=360 for j in ids),
             keep=keep,reset=restart,readers=scores,exam=digest(examlog))


if __name__=='__main__':
    isolate(SEEDS[int(sys.argv[1])])
