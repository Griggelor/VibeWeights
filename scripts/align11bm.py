"""Remove a language-specific mean without parallel supervision."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import time

import numpy as np
from dictionary11bm import ROOT, Vocabulary, convert, normalize, restart, score

TEST='dfe91321e319073f1c79155228dc48879792f93d965134e60340f6b3f2caf4df'
LANGUAGES=('de','en','fr','it')


def encode(model,codec,lists,instruction=False):
    if (len(lists)<2 or not all(type(k) is str and len(k)==2 and k.isalpha() for k in lists)
            or not all(type(words) is list and len(set(words))==len(words) and len(words)>1
                       and all(type(w) is str and w.isalpha() and len(w)<=100 for w in words)
                       for words in lists.values())):
        raise ValueError('language word lists')
    prefix='Instruct: Represent the meaning of this noun for cross-lingual translation\nQuery: '
    vocab={}
    for lang in sorted(lists):
        for word in sorted(lists[lang]):
            vocab[lang+word]=word
    keys=sorted(vocab)
    rows=[codec.encode((prefix if instruction else '')+vocab[key]) for key in keys]
    if sum(map(len,rows))>16384:
        raise ValueError('reduce vocabulary size')
    start=time.monotonic()
    hidden=normalize(model.forward(rows,save=())['final'].astype('d'))
    return keys,hidden,dict(tokens=sum(map(len,rows)),words=len(keys),
                            seconds=round(time.monotonic()-start,3))


def adjust(keys,vectors,mode):
    if len(keys)!=len(vectors) or sorted(set(keys))!=keys:
        raise ValueError('row mismatch')
    if mode=='none':
        return vectors.copy()
    if mode not in ('aligned','partial'):
        raise ValueError('mode')
    result=np.empty_like(vectors)
    for lang in sorted(set(k[:2] for k in keys)):
        group=[j for j,k in enumerate(keys) if k.startswith(lang)]
        sample=group[:len(group)//2] if mode=='partial' and lang!='de' else group
        result[group]=normalize(vectors[group]-vectors[sample].mean(axis=0))
    return result


def compare(keys,hidden,items):
    words=[lang+row[lang] for lang in LANGUAGES for row in items]
    n=len(items)
    def report(z):
        pred=score(z[:n],z[n:]).argmax(1)
        good=pred==np.arange(len(pred))%n
        return dict(correct=int(good.sum()),by_language=[int(g.sum()) for g in np.split(good,3)],
                    predictions=pred.tolist())
    result={}
    for mode in ('none','partial','aligned'):
        adjusted=adjust(keys,hidden,mode)
        blob=convert(keys,adjusted)
        direct=dict(zip(keys,adjusted,strict=True))
        packed=Vocabulary(blob)
        teacher=report(np.stack([direct[w] for w in words]))
        child=report(packed.matrix(words))
        isolated=restart(blob,words[:n],words[n:])
        if isolated!=[words[i] for i in child['predictions']]:
            raise AssertionError('restart')
        result[mode]=dict(full=teacher,student=child,bytes=len(blob),restarted=True)
    old=result['none']['student']
    new=result['aligned']['student']
    result['meets']=(new['correct']>=old['correct']+10
                     and all(a>=b-2 for a,b in zip(new['by_language'],old['by_language'],strict=True))
                     and result['partial']['student']['correct']>old['correct']
                     and new['correct']>=.95*result['aligned']['full']['correct'])
    return result


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--teacher',type=Path,required=True)
    parser.add_argument('--acquire',action='store_true')
    parser.add_argument('--lists',type=Path,help='JSON language code to list of unpaired words')
    parser.add_argument('--export',type=Path)
    parser.add_argument('--instruct',action='store_true')
    parser.add_argument('--adjust',choices=('none','aligned','partial'))
    parser.add_argument('--evaluate',type=Path)
    args=parser.parse_args()
    from vibeweights.qwen11az import Qwen,acquire,REV
    from vibeweights.language11az import Tokens
    if args.acquire:
        acquire(args.teacher)
    model=Qwen(args.teacher)
    codec=Tokens(args.teacher/'tokenizer.json')
    if args.lists and args.export and not args.evaluate:
        lists=json.loads(args.lists.read_bytes())
        keys,h,info=encode(model,codec,lists,args.instruct)
        data=convert(keys,adjust(keys,h,args.adjust or 'aligned'))
        with args.export.open('xb') as f:
            f.write(data)
        print(dict(info,bytes=len(data)))
        return
    if args.lists or args.export or not args.evaluate or args.instruct or args.adjust:
        parser.error('specify --evaluate or --lists and --export')
    src=(ROOT/'tests/transfer11bm.json').read_bytes().replace(b'\r\n',b'\n')
    if sha256(src).hexdigest()!=TEST:
        raise ValueError('changed benchmark')
    items=json.loads(src)
    if len(items)!=48:
        raise ValueError('sample size')
    lists={k:sorted(row[k] for row in items) for k in LANGUAGES}
    for path in ('concepts11bm.json','vocabulary11bm.json'):
        earlier=json.loads((ROOT/'tests'/path).read_bytes())
        for lang,values in lists.items():
            if set(w.casefold() for w in values)&{r[lang].casefold() for r in earlier}:
                raise ValueError('reused case')
    out=dict(revision=REV,languages=LANGUAGES,queries=144)
    for name in ('plain','instruct'):
        keys,h,info=encode(model,codec,lists,name=='instruct')
        out[name]=dict(info,**compare(keys,h,items))
        print(name,info,{k:r['student']['correct'] for k,r in out[name].items() if isinstance(r,dict)})
        args.evaluate.write_text(json.dumps(out,indent=1,allow_nan=False)+'\n')


if __name__=='__main__':
    main()
