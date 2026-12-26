"""Compile an unordered vocabulary, then run a separate synthetic enrolment study."""
import argparse
from difflib import SequenceMatcher
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import random
import shutil
import subprocess
import sys
import tempfile
import time
import numpy as np
from vibeweights.dictionary11bm import Vocabulary, Concepts, convert, normalize, score

ROOT=Path(__file__).resolve().parents[1]
CHALLENGE='6c38eba20f21901627a4debf9c0ad2d58c9c15303e234132b1cf70ca611ccb15'


def compile_words(teacher,codec,words):
    # The converter sees no language labels or cross-language ordering.
    words=sorted(set(words))
    if not all(w.isalpha() and len(w)<=100 for w in words):
        raise ValueError('vocabulary')
    tokens=[codec.encode(w) for w in words]
    if sum(map(len,tokens))>16384:
        raise ValueError('reduce vocabulary size for this CPU test')
    x=teacher.forward(tokens,save=())['final']
    return convert(words,x),dict(zip(words,normalize(x.astype('d')),strict=True)),sum(map(len,tokens))


def restart(blob,anchors,queries):
    with tempfile.TemporaryDirectory() as td:
        folder=Path(td)
        shutil.copyfile(ROOT/'src/vibeweights/dictionary11bm.py',folder/'student.py')
        (folder/'vocabulary.vwd').write_bytes(blob)
        # No local package or enrolment history in this interpreter.
        code="""import sys,json
sys.path.insert(0,'.')
from student import Concepts,Vocabulary
a,q=json.load(sys.stdin)
s=Concepts(Vocabulary(open('vocabulary.vwd','rb').read()),a)
print(json.dumps([s.suggest(w).get('candidate') for w in q]))"""
        out=subprocess.run([sys.executable,'-I','-B','-c',code],text=True,
                           input=json.dumps([anchors,queries]),capture_output=True,check=True,
                           cwd=td,timeout=60)
        return json.loads(out.stdout)


def pairs(z,sim,group=8):
    n=len(z)//4
    i,j=np.array(list(combinations(range(n),2))).T
    # Unordered pairs, including non-neighbours as distractors.
    test=np.where(i//group==j//group)[0]
    hits=[]
    for block in np.split(np.arange(n,4*n),3):
        wins=[]
        for start in range(0,len(test),32):
            idx=test[start:start+32]
            if sim is None:
                rows=score(z[i]+z[j],z[block[i[idx]]]+z[block[j[idx]]])
            else:
                x,y=sim[block[i[idx]]-n],sim[block[j[idx]]-n]
                rows=np.maximum(x[:,i]+y[:,j],x[:,j]+y[:,i])
            wins.extend((rows.argmax(1)==idx).tolist())
        hits.append(sum(wins))
    return dict(correct=sum(hits),by_language=hits,tests=3*len(test),choices=len(i))


def evaluate(blob,full,items,unknown,universal):
    model=Vocabulary(blob)
    columns=('de','en','fr','it')
    anchors=[d['de'] for d in items]
    queries=[d[k] for k in columns[1:] for d in items]
    outside=[d[k] for k in columns[1:] for d in unknown]
    n=len(items)
    words=anchors+queries
    child=Concepts(model,anchors)
    match=[w.casefold()==anchors[i%n].casefold() for i,w in enumerate(queries)]
    report={}
    def add(key,mat,similarity=None):
        s=score(mat[:n],mat[n:]) if similarity is None else similarity
        good=s.argmax(1)==np.arange(len(s))%n
        report[key]=dict(correct=int(good.sum()),nonidentical=int(sum(good & ~np.array(match))),
                         by_language=[int(g.sum()) for g in np.split(good,3)],
                         predictions=s.argmax(1).tolist(),
                         pairs=pairs(mat,similarity))
    vectors=model.matrix(words)
    orig=np.stack([full[w] for w in words])
    add('full',orig)
    add('student',vectors)
    rng=np.random.default_rng(970531)
    perm=dict(zip(model.vectors,rng.permutation(np.stack(list(model.vectors.values()))),strict=True))
    add('permuted',np.stack([perm[w] for w in words]))
    add('spelling',orig,np.array([[SequenceMatcher(None,w.casefold(),a.casefold()).ratio()
                                   for a in anchors] for w in queries]))
    add('universal',universal.vectors(words))
    isolated=restart(blob,anchors,queries+outside)
    if isolated[:len(queries)]!=[anchors[i] for i in report['student']['predictions']]:
        raise AssertionError('restart')
    rejected=sum(w is None for w in isolated[len(queries):])
    if rejected!=len(outside) or any(w in model.vectors for w in outside):
        raise AssertionError('novel word')
    english=queries[:n]
    later=queries[n:]
    truth=np.arange(2*n)%n
    before=child.scores(later).argmax(1)==truth
    def teach(ids):
        m=Concepts(model,anchors)
        for i in ids:
            m.teach(english[i],i,m.revision)
        # The evaluator reads weights only. No lesson lookup in subsequent decisions.
        after=score(m.weights,model.matrix(later)).argmax(1)==truth
        return dict(correct=int(after.sum()),fixed=int(sum(after&~before)),lost=int(sum(before&~after)))
    chosen=sorted(range(n),key=lambda i:child.suggest(english[i])['margin'])
    random_scores=[teach(random.Random(8342+i).sample(range(n),12))['correct'] for i in range(32)]
    base=child.weights.copy()
    check=child.scores(later)
    idx=chosen[0]
    child.teach(english[idx],(idx+1)%n,0)
    if np.array_equal(child.weights,base):
        raise AssertionError('no intervention')
    child.teach(english[idx],idx,1)
    if not np.array_equal(child.weights[(idx+1)%n],base[(idx+1)%n]):
        raise AssertionError('incorrect correction')
    child.teach(english[idx],None,2)
    if not np.array_equal(child.weights,base) or not np.array_equal(child.scores(later),check):
        raise AssertionError('failed rollback')
    study=dict(before=int(sum(before)),uncertain=teach(chosen[:12]),confident=teach(chosen[-12:]),
               random=random_scores,random_mean=sum(random_scores)/32,restored=True)
    study['passes']=study['uncertain']['correct']>max(study['before'],study['random_mean'])
    count=lambda k:report[k]['correct']
    return dict(words=len(model.vectors),bytes=len(blob),classes=n,known_queries=3*n,
                nonidentical=match.count(False),outside=len(outside),rejected=rejected,
                bank_weight_bytes=base.nbytes,restarted=True,metrics=report,active=study,
                pass_transfer=rejected==len(outside)==36 and len(blob)<50000 and count('student')>=.95*count('full')
                and count('student')>=10+max(count('spelling'),count('permuted')))


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--teacher',type=Path,required=True)
    p.add_argument('--vocabulary',type=Path,help='one unlabeled word per line')
    p.add_argument('--export',type=Path)
    p.add_argument('--evaluate',type=Path)
    args=p.parse_args()
    from vibeweights.qwen11az import Qwen,REV
    from vibeweights.language11az import Tokens
    from lexical11bm import build
    from vibeweights.lexical11bm import Lexicon
    teacher=Qwen(args.teacher)
    codec=Tokens(args.teacher/'tokenizer.json')
    if args.vocabulary:
        if not args.export or args.evaluate:
            p.error('supply --export only with a custom vocabulary')
        data,_,tokens=compile_words(teacher,codec,args.vocabulary.read_text(encoding='utf-8').splitlines())
        with args.export.open('xb') as f:
            f.write(data)
        print(dict(tokens=tokens,bytes=len(data)))
        return
    if not args.evaluate or args.export:
        p.error('supply --evaluate or --vocabulary and --export')
    src=(ROOT/'tests/vocabulary11bm.json').read_bytes().replace(b'\r\n',b'\n')
    if sha256(src).hexdigest()!=CHALLENGE:
        raise ValueError('vocabulary changed')
    data=json.loads(src)
    start=time.monotonic()
    blob,full,tokens=compile_words(teacher,codec,[w for d in data[:48] for w in d.values()])
    elapsed=round(time.monotonic()-start,3)
    with tempfile.TemporaryDirectory() as td:
        loc=Path(td)/'universal'
        build(teacher,loc)
        result=evaluate(blob,full,data[:48],data[48:],Lexicon(loc))
    result.update(tokens=tokens,teacher_forward_batches=1,revision=REV,seconds=elapsed)
    args.evaluate.write_text(json.dumps(result,allow_nan=False,indent=1)+'\n')
    print({k:v['correct'] for k,v in result['metrics'].items()},result['active'])


if __name__=='__main__':
    main()
