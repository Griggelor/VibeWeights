"""One remote-free conversion after acquiring the public embedding model."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import numpy as np
from align11bm import encode, ROOT
from vibeweights.dictionary11bm import Vocabulary, convert, normalize
from vibeweights.rank11bm import features, probabilities

TEST='4b27d8c366545f7ccdddf10ed6286e24fddf6f3de718a7361fefa8a75e0b1d50'
LANGS=('en','fr','it')


def material():
    data=(ROOT/'tests/hidden11bn.json').read_bytes().replace(b'\r\n',b'\n')
    rows=json.loads(data)
    if sha256(data).hexdigest()!=TEST or len(rows)!=80:
        raise ValueError('challenge changed')
    lists={k:sorted(r[k] for r in rows) for k in ('de',*LANGS)}
    lists['en']=sorted(lists['en']+[r['alias'] for r in rows if 'alias' in r])
    for language, words in lists.items():
        seen={w.casefold() for w in words}
        if len(seen)!=(100 if language=='en' else 80):
            raise ValueError('duplicates')
        for stem in ('concepts','vocabulary','transfer','novel'):
            earlier=json.loads((ROOT/'tests'/(stem+'11bm.json')).read_bytes())
            if seen & {r[language].casefold() for r in earlier}:
                raise ValueError('previous words')
    return lists,{n:sorted('de'+r['de'] for r in rows[:n]) for n in (40,60,80)}


def graph(keys, hidden, anchors, weights):
    # No class labels. Build a separate compressed basis for each anchor set.
    mask=[i for i,k in enumerate(keys) if not k.startswith('de') or k in anchors]
    keep=[keys[i] for i in mask]
    blob=convert(keep,hidden[mask])
    table=Vocabulary(blob)
    nodes={}
    bank={}
    for lang in LANGS:
        words,names,x=features(table,lang)
        if names!=anchors+[None]:
            raise ValueError('anchor mismatch')
        s=x[:,:-1,0]
        best=s.argmax(1)
        mutual=s.argmax(0)[best]==np.arange(len(best))
        p=probabilities(x,weights)
        lang_vectors=table.matrix(words)
        bank[lang]=(words,normalize(lang_vectors-lang_vectors.mean(0)))
        for i,k in enumerate(words):
            winner=np.argsort(p[i])[-1]
            margin=float(np.diff(np.sort(p[i])[-2:])[0])
            nodes[k]=dict(raw=names[best[i]],mutual=bool(mutual[i]),
                          learned=names[winner],margin=round(margin,5),peers={})
    for src,(words,z) in bank.items():
        for dst,(other,w) in bank.items():
            if src==dst:
                continue
            sims=z@w.T
            for key,line in zip(words,sims,strict=True):
                first,second=np.argsort(-line)[:2]
                nodes[key]['peers'][dst]=[other[first],round(float(line[first]-line[second]),5)]
    return dict(bytes=len(blob),anchors=anchors,nodes=nodes)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--teacher',type=Path,required=True)
    parser.add_argument('--out',type=Path,required=True)
    parser.add_argument('--acquire',action='store_true')
    args=parser.parse_args()
    words,groups=material()
    from vibeweights.qwen11az import Qwen,REV,acquire
    from vibeweights.language11az import Tokens
    if args.acquire:
        acquire(args.teacher)
    keys,hidden,usage=encode(Qwen(args.teacher),Tokens(args.teacher/'tokenizer.json'),words,True)
    prior=json.loads((ROOT/'docs/evidence/pt11/learning11bm/ranking.json').read_bytes())
    reports={n:graph(keys,hidden,anchors,np.array(prior['weights'])) for n,anchors in groups.items()}
    with args.out.open('x') as out:
        json.dump(dict(source=REV,test=TEST,usage=usage,graphs=reports),out,
                  sort_keys=True,allow_nan=False,separators=(',',':'))
        out.write('\n')
    print(usage,{n:row['bytes'] for n,row in reports.items()})


if __name__=='__main__':
    main()
