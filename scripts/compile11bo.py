"""One remote-free conversion after acquiring the public embedding model."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import numpy as np
from align11bm import encode, ROOT
from compile11bn import graph

TEST='37ec34eeba47f65ca92647919e6503c99b8a88bdd96ff03e6c479e39dfa2170e'
LANGS=('en','fr','it')


def material():
    data=(ROOT/'tests/hidden11bo.json').read_bytes().replace(b'\r\n',b'\n')
    rows=json.loads(data)
    if sha256(data).hexdigest()!=TEST or len(rows)!=100:
        raise ValueError('challenge changed')
    lists={k:sorted(r[k] for r in rows) for k in ('de',*LANGS)}
    lists['en']=sorted(lists['en']+[r['alias'] for r in rows if 'alias' in r])
    for language, words in lists.items():
        seen={w.casefold() for w in words}
        if not all(w.isalpha() for w in words) or len(seen)!=len(words) or len(seen)!=(125 if language=='en' else 100):
            raise ValueError('duplicates')
        for stem in ('concepts11bm','vocabulary11bm','transfer11bm','novel11bm','hidden11bn'):
            earlier=json.loads((ROOT/'tests'/(stem+'.json')).read_bytes())
            prior={r[language].casefold() for r in earlier}
            if language=='en':
                prior.update(r['alias'].casefold() for r in earlier if 'alias' in r)
            if seen & prior:
                raise ValueError('previous words')
    return lists,{n:sorted('de'+r['de'] for r in rows[:n]) for n in (50,75,100)}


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
