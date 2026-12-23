"""Audit choice from past losses alone. No sensor data or examination required."""
from collections import Counter
import json
import numpy as np
from vibeweights.explore11ap import Explorer, require
from discover11ap import SEEDS, DEST


def concentration(plans):
    asked = [k for a,k in plans if a=='ask']
    c = Counter(asked)
    key,n = c.most_common(1)[0]
    return dict(asks=len(asked),shows=sum(a=='show' for a,k in plans),passes=sum(
        a=='pass' for a,k in plans),dominant=key,n=n,share=n/len(asked),
        last=sum(a=='ask' and k==key for a,k in plans[-120:]))


def reconstruct(seed,rows):
    # Reconstruct the controller with no raw input. Parallel policy never sees
    # rewards, retaining the same proposals and draws from the same seed.
    live,neutral = Explorer(seed,'audit'),Explorer(seed,'audit')
    actual,control = [],[]
    first = {}
    for t,r in enumerate(rows):
        a,k = live.choose(t)
        require((r['t'],r['action'],r['key'])==(t,a,k),'unexplained choice')
        actual.append((a,k))
        if a=='ask':
            n,old,trend = live.policy[k]
            reward = float(np.tanh((r['null']-r['error'])/(.05+r['null'])))
            live.policy[k] = [n+1,.89*old+.11*reward,.85*trend+.15*(reward-old)]
            live.means[k] = True
        b,g = neutral.choose(t)
        control.append((b,g))
        if b=='ask':
            neutral.means[g] = True
        require(set(neutral.policy)==set(live.policy),'different repertoire')
        for goal in live.policy:
            first.setdefault(goal,t)
        require(a!='show' or k in live.means,'untrained demonstration')
    return dict(seed=seed,live=concentration(actual),no_feedback=concentration(control),
                proposed=first)


if __name__=='__main__':
    for s in SEEDS:
        print(json.dumps(reconstruct(s,json.loads((DEST/f'events{s}.json').read_text()))))

