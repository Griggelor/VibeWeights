"""Learn on one vocabulary. Reuse only nine numbers on a new vocabulary."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

import numpy as np
from align11bm import LANGUAGES, encode
from dictionary11bm import CHALLENGE, ROOT
from vibeweights.dictionary11bm import Vocabulary, convert
from vibeweights.rank11bm import Reader, features, fit, pack, unpack

TEST = 'e8413ff12656ef709c9806f8b00305e6ac88eb307bd3d046c2a694af3bfabda8'


def material(filename, expected):
    src = (ROOT/'tests'/filename).read_bytes().replace(b'\r\n',b'\n')
    rows = json.loads(src)
    if sha256(src).hexdigest()!=expected or len(rows)!=60:
        raise ValueError('list changed')
    if any(len({row[k].casefold() for row in rows})!=60 for k in LANGUAGES):
        raise ValueError('duplicate')
    return rows


def compile_table(model, codec, rows):
    lists = {k:sorted(row[k] for row in rows[:48 if k=='de' else 60]) for k in LANGUAGES}
    keys,hidden,info = encode(model,codec,lists,True)
    blob = convert(keys,hidden)
    return blob,dict(**info,bytes=len(blob),sha256=sha256(blob).hexdigest())


def design(blob,rows):
    # The answer key is used by the evaluator. Neither the order nor the
    # foreign-to-German mapping enters features() or the restart process.
    table = Vocabulary(blob)
    keys,x,y = [],[],[]
    for lang in LANGUAGES[1:]:
        words,names,mat = features(table,lang)
        targets = {lang+r[lang]:('de'+r['de'] if j<48 else None) for j,r in enumerate(rows)}
        x.append(mat)
        keys.extend(words)
        y.extend(names.index(targets[w]) for w in words)
    return np.vstack(x), np.array(y), keys, names


def isolated(blob,rule):
    worker = """
import sys, json
from pathlib import Path
sys.path.insert(0,'.')
from dictionary11bm import Vocabulary
from rank11bm import Reader
reader = Reader(Vocabulary(Path('vocab').read_bytes()),Path('rule').read_bytes())
print(json.dumps({k:reader.read(k)['candidate'] for k in reader.rows}))
"""
    with tempfile.TemporaryDirectory() as td:
        folder = Path(td)
        for name in ('dictionary11bm.py','rank11bm.py'):
            shutil.copyfile(ROOT/'src/vibeweights'/name,folder/name)
        (folder/'vocab').write_bytes(blob)
        (folder/'rule').write_bytes(rule)
        result = subprocess.run([sys.executable,'-IB','-c',worker],cwd=td,check=True,
                                capture_output=True,text=True,timeout=30)
        return json.loads(result.stdout)


def study(blob_a,rows_a,blob_b,rows_b):
    train,answers,_,_ = design(blob_a,rows_a)
    rule = pack(fit(train,answers))
    ait = train[:,:-1,0]
    best = ait.max(axis=1)
    def threshold_value(value):
        return int(np.sum(np.where(best<value,ait.shape[1],ait.argmax(1))==answers))
    threshold = max(np.r_[-2.,np.unique(best),2.],key=threshold_value)
    restarted = isolated(blob_b,rule)
    x,y,keys,names = design(blob_b,rows_b)
    null = len(names)-1
    s = x[:,:null,0]
    raw = s.argmax(axis=1)
    opposite = np.concatenate([g.argmax(axis=0)[g.argmax(axis=1)]==np.arange(len(g))
                               for g in np.split(s,3)])
    learned = (x@unpack(rule)).argmax(1)
    if restarted!={k:names[j] for k,j in zip(keys,learned,strict=True)}:
        raise AssertionError('restart drift')
    known = y!=null
    report = {}
    def add(key,pred):
        right = pred==y
        report[key]=dict(correct=int(right.sum()),assigned=int((right&known).sum()),
                         gaps=int((right&~known).sum()),missed=int((known&(pred==null)).sum()),
                         incorrect=int(((pred!=null)&~right).sum()),
                         by_language=[int(g.sum()) for g in np.split(right,3)],
                         gained=int((right&(raw!=y)&known).sum()),lost=int((~right&(raw==y)).sum()),
                         predictions=pred.tolist())
    add('raw',raw)
    add('mutual',np.where(opposite,raw,null))
    add('threshold',np.where(s.max(1)<threshold,null,raw))
    add('inherited',learned)
    rng = np.random.default_rng(5013)
    add('scrambled',(x@fit(train,rng.permutation(answers))).argmax(1))
    for mode,omit in [('semantic',slice(6,8)),('spelling',slice(0,6))]:
        a,b = train.copy(),x.copy()
        a[:,:,omit] = 0
        b[:,:,omit] = 0
        add(mode,(b@fit(a,answers)).argmax(1))
    reader = Reader(Vocabulary(blob_b),rule)
    en = [i for i,k in enumerate(keys) if k.startswith('en')]
    chosen = sorted(en,key=lambda i:reader.read(keys[i])['margin'])[:12]
    i = chosen[0]
    reader.revise({keys[i]:names[(y[i]+1)%len(names)]},0)
    if np.array_equal(reader.prior,reader.weights):
        raise AssertionError('lesson ignored')
    reader.revise({keys[i]:names[y[i]]},1)
    if not np.allclose(reader.weights,fit(x[[i]],y[[i]],unpack(rule))):
        raise AssertionError('correction drift')
    reader.revise({},2,forget=[keys[i]])
    if pack(reader.weights)!=rule or any(reader.read(k)['candidate']!=restarted[k] for k in keys):
        raise AssertionError('revoke drift')
    later = np.array([not k.startswith('en') for k in keys])
    before = (learned==y)&later
    def teach(ids):
        reader.revise({keys[h]:names[y[h]] for h in ids},reader.revision)
        after = ((x@reader.weights).argmax(1)==y)&later
        reader.revise({},reader.revision,forget=[keys[h] for h in ids])
        return dict(correct=int(after.sum()),fixed=int((~before&after).sum()),
                    lost=int((before&~after).sum()))
    active = teach(chosen)
    controls = [teach(rng.choice(en,12,replace=False))['correct'] for _ in range(32)]
    m = report['inherited']
    ok = (m['correct']>=5+max(report[k]['correct'] for k in ('raw','mutual','threshold'))
          and m['gaps']>=18 and m['lost']<=5)
    return dict(passed=ok,report=report,threshold=float(threshold),weights=unpack(rule).tolist(),
                rule_bytes=len(rule),restarted=True,revoked=True,active=active,
                before=int(before.sum()),random=controls,random_mean=float(np.mean(controls)))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--teacher',type=Path,required=True)
    parser.add_argument('--acquire',action='store_true')
    parser.add_argument('--evaluate',type=Path,required=True)
    args = parser.parse_args()
    first = material('vocabulary11bm.json',CHALLENGE)
    second = material('novel11bm.json',TEST)
    for earlier in ('concepts11bm.json','transfer11bm.json','vocabulary11bm.json'):
        previous = json.loads((ROOT/'tests'/earlier).read_bytes())
        for lang in LANGUAGES:
            if {r[lang].casefold() for r in second}&{r[lang].casefold() for r in previous}:
                raise ValueError('word reuse')
    from vibeweights.qwen11az import Qwen,REV,acquire
    from vibeweights.language11az import Tokens
    if args.acquire:
        acquire(args.teacher)
    model = Qwen(args.teacher)
    codec = Tokens(args.teacher/'tokenizer.json')
    a,old = compile_table(model,codec,first)
    b,new = compile_table(model,codec,second)
    del model,codec
    result = study(a,first,b,second)
    print('Old',old,'new',new)
    print('Transfer',result['passed'],{k:r['correct'] for k,r in result['report'].items()})
    with args.evaluate.open('x') as out:
        json.dump(dict(revision=REV,old=old,new=new,**result),out,allow_nan=False,indent=1)
        out.write('\n')


if __name__=='__main__':
    main()
