"""Paired decisions and one-step-ahead forecasts under unannounced rewiring."""
import json
import sys
import numpy as np
from material11am import material
from vibeweights.lesson11am import SEEDS,rehearse
from vibeweights.self11am import (Routes,Ledger,ACTIONS,CARDS,view,losses,outcome,regress,
                                  context,features,forecast,choose,options,episode,require)


def experiment(seed,train,monitor,reserve,exam):
    pupil = Routes('private',seed+60000)
    pupil.arrange(0)
    rng = np.random.default_rng(seed)
    rehearse(pupil,train,[0,1,2]*16,rng)
    indices = [rng.permutation(len(y)) for x,y in reserve]
    validation = [(x[i[80:]],y[i[80:]]) for i,(x,y) in zip(indices,reserve)]
    inputs,effects,states,rewards,rows = [],[],[],[],[]
    for t in range(60):
        stage,c = t//12,t%3
        pupil.arrange(stage)
        truth = pupil.overlap()
        if t==24:
            stale = truth.copy()
            book = Ledger(stale)
        loss = losses(pupil,monitor)
        links = truth[c] if t<24 else book.estimate(c)
        state = context(loss,c,links)
        key = seed*100+t
        tasks = options(pupil,train,monitor,c,rng)
        # Each subject occurs twice per triple. Labels remain behind this callback.
        def query(j):
            offset = 4*(t//3)+2*int(c==max(j,(j-1)%3))
            ix = indices[j][offset:offset+2]
            x,y = reserve[j]
            return x[ix],y[ix]

        if t>=36:
            estimates = state @ policy
            action = choose(estimates)
            selected,paid = episode(pupil,train,monitor,query,tasks,c,key,action)
            predictions = {k:forecast(model,loss,c,v).tolist() for k,v in zip(
                CARDS,(truth[c],stale[c],np.ones(3)*(1/3),links))}
            record = dict(t=t,c=c,conflicts_before=book.conflicts(c),truth=truth[c].tolist(),links=links.tolist(),
                          predictions=predictions,choice=action,values=estimates.tolist(),cost=paid)
        # Counterfactuals can train the policy only before the switch.
        costs = []
        for arm in ACTIONS:
            copy,bill = episode(pupil,train,monitor,query,tasks,c,key,arm)
            if t>=36 and arm==action:
                require(copy.equal(selected) and bill==paid,'decision replay diverged')
            costs.append(float(losses(copy,validation if t<36 else exam).mean()))
        if t<36:
            states.append(state)
            rewards.append(costs[-1]-np.array(costs))
        else:
            record['delayed'] = costs
            start = view(pupil,exam),losses(pupil,exam)
        # All choices are evaluated on copies. A common trajectory generates new experience.
        before,old = view(pupil,monitor),loss
        rehearse(pupil,train,[c]*2,rng)
        measured = outcome(before,view(pupil,monitor),old,losses(pupil,monitor))
        if t<36:
            for j in range(3):
                if c!=j:
                    inputs.append(features(loss,c,j,truth[c,j]))
                    effects.append(measured[j])
        else:
            record['actual'] = outcome(start[0],view(pupil,exam),start[1],losses(pupil,exam)).tolist()
            rows.append(record)
        if t>=24:
            old_book = book.save()
            book.observe(t,c,measured[:,0])
            if t>=36:
                record['conflicts_after'] = book.conflicts(c)
            restored = Ledger.load(book.save())
            require(restored.save()==book.save(),'lost provenance')
            restored.undo()
            require(restored.save()==old_book,'lost predecessor')
            book = Ledger.load(book.save())
        if t==35:
            model,policy = regress(inputs,effects),regress(states,rewards)
    return dict(seed=seed,ledger=book.entries,rounds=rows,policy=policy.tolist(),
                model=model.tolist(),training_choices=len(states),background_steps=168)


if __name__ == '__main__':
    seed = SEEDS[int(sys.argv[1])]
    train,monitor,reserve,exam,_,manifest = material()
    result = experiment(seed,train,monitor,reserve,exam)
    for row in result.pop('rounds'):
        print('PT11AM STEP',json.dumps(dict(seed=seed,**row),allow_nan=False))
    print('PT11AM SELF',json.dumps(dict(manifest=manifest,**result),allow_nan=False))
