"""Offline lexical routing over attached descriptions. No answer lookup."""
from collections import Counter
import math
import re
from vibeweights import explore12 as e


def terms(text):
    if type(text) is not str:
        raise ValueError('bad instruction')
    words = re.findall('[a-z0-9]+',text.lower())
    return Counter([w for w in words]+['#'+w[j:j+3] for w in words for j in range(len(w)-2)])


def build(bank,examples):
    cells = {e.digest(cell):cell for cell in bank}
    if set(cells)!=set(examples):
        raise ValueError('not all descriptions bound')
    rows = []
    counts = Counter()
    for ident in sorted(cells):
        for text in examples[ident]:
            features = terms(text)
            if not features:
                raise ValueError('empty example')
            counts.update(features.keys())
            rows.append([ident,features])
    # Store only unigram and trigram counts, not pairs or teacher outputs.
    return dict(cells=cells,counts=counts,rows=rows)


def choose(state,request,x,*,guard=True):
    tag = e.kind(x)
    query = terms(request)
    def vector(items):
        return {k:v*(1+math.log((1+len(state['rows']))/(1+state['counts'].get(k,0))))*
                (0.45 if k.startswith('#') else 1.) for k,v in sorted(items.items())}
    def norm(row):
        return math.sqrt(sum(w*w for w in row.values())) or 1
    q = vector(query)
    scores = {}
    for ident,counts in state['rows']:
        if state['cells'][ident][0]!=tag:
            continue
        d = vector(counts)
        sim = sum(v*q.get(k,0.) for k,v in d.items())/(norm(q)*norm(d))
        scores[ident] = max(scores.get(ident,0),round(sim,8))
    ranked = sorted(scores,key=lambda key:-scores[key])
    if not ranked:
        return None
    best = scores[ranked[0]]
    second = scores[ranked[1]] if len(ranked)>1 else 0
    if best==second or guard and (best<.18 or best-second<.08):
        return None
    return state['cells'][ranked[0]]
