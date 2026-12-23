"""Exploratory follow-up, same media and four fresh initialisations. No exam-based tuning."""
import json
import numpy as np
from material11al import material
from vibeweights.self11al import Linked, losses, teach, options, interventions, features, learn, choose
from vibeweights.course11ai import require


def rehearsal(net, train, validation, focus, seed):
    copies = interventions(net,train,focus,seed)
    values = [float(losses(branch,validation).mean()) for branch in copies]
    return int(np.argmin(values)), values


def compare(seed, train, monitor, support, test):
    for topology in range(3):
        net = Linked(topology,seed)
        xx, yy = [], []
        for epoch in range(24):
            for c in range(3):
                teach(net, train, c, 5, seed*1000+epoch*3+c)
            focus = epoch%3
            base = losses(net,monitor)
            outcomes = interventions(net,train,focus,seed*1000+600+epoch*2)
            for c,trial in zip(options(focus),outcomes):
                xx.append(features(base, focus, c, net.card()[focus,c]))
                yy.append(float(losses(trial,monitor).mean()-base.mean()))
        early = learn(xx[:24], np.array(yy[:24]))
        late = learn(xx[24:], np.array(yy[24:]))
        freeze = Linked.load(net.save())
        for focus in range(3):
            current = losses(net,monitor)
            true = net.card()[focus]
            false = Linked((topology+1)%3,0).card()[focus]
            hidden = np.full(3,1/3)
            chosen = {stage+'_'+name:choose(model,current,focus,card)[0]
                      for stage,model in [('early',early),('late',late)]
                      for name,card in [('accurate',true), ('wrong',false), ('hidden',hidden)]}
            # Unknown future draws vs planning the exact next two candidate batches.
            action_seed = seed*1000+850+2*focus
            chosen['independent'], other = rehearsal(net, train, support, focus, action_seed+100)
            chosen['planned'], expected = rehearsal(net, train, support, focus, action_seed)
            require(net.equal(freeze), 'trial changed base')
            actual = interventions(net,train,focus,action_seed)
            scores = [float(losses(m,test).mean()) for m in actual]
            yield dict(seed=seed,private=topology,focus=focus,action=chosen,loss=scores,
                       predicted=dict(planned=expected,independent=other))


if __name__ == '__main__':
    train,monitor,support,test,_,manifest = material()
    for seed in range(18521,18525):
        for row in compare(seed,train,monitor,support,test):
            print('PT11AL IMAGINE '+json.dumps(dict(row,manifest=manifest),allow_nan=False),flush=True)
