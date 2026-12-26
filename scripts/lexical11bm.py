"""Direct conversion of Qwen's token table. No teacher inference during conversion."""
import argparse
from difflib import SequenceMatcher
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time
import numpy as np

from vibeweights.language11az import Tokens, unit
from vibeweights.lexical11bm import Lexicon, REV, compress, decompress, embed, rank, forms

ROOT = Path(__file__).resolve().parents[1]
AZ = 'dc3c8efd7fd720fc15c6056dbfe3f8ae4933613869070d5f611e60ba1a4067d0'
EVAL = 'ea5c8815d399b636738f89c834040a1690e67bc1c213335a1d4ee5357990dfd9'


def build(teacher, folder, sample=16384, width=256):
    start = time.monotonic()
    size,dim = teacher.map['embed_tokens.weight'][2]
    selected = np.random.default_rng(600371).choice(size,sample,replace=False)
    subset = teacher.get('embed_tokens',np.sort(selected))
    center = subset.mean(axis=0)
    x = unit(subset-center)
    _,basis = np.linalg.eigh((x.T@x).astype('d'))
    basis = np.ascontiguousarray(basis[:,-width:].astype('f'))
    folder.mkdir(parents=True,exist_ok=False)
    shutil.copyfile(teacher.root/'tokenizer.json',folder/'tokenizer.json')
    packed = np.empty((size,width//2),dtype='u1')
    for start_id in range(0,size,2048):
        ids = np.arange(start_id,min(size,start_id+2048))
        packed[ids] = compress((teacher.get('embed_tokens',ids)-center)@basis)
    np.save(folder/'student.npy',packed,allow_pickle=False)
    return center, dict(revision=REV,sample=sample,embedding_bytes=size*dim*2,
                        tokenizer_bytes=(folder/'tokenizer.json').stat().st_size,
                        student_bytes=(folder/'student.npy').stat().st_size,
                        total_bytes=sum(p.stat().st_size for p in folder.iterdir()),
                        seconds=round(time.monotonic()-start,3),teacher_forward_calls=0,
                        training_tokens=0,token_rows=size,dimensions=width)


def restart(folder,anchors,queries):
    # Copy only the tokenizer, packed matrix and standalone runtime.
    with tempfile.TemporaryDirectory() as td:
        base=Path(td)
        for file in ('student.npy','tokenizer.json'):
            shutil.copyfile(folder/file,base/file)
        pkg=base/'vibeweights'
        pkg.mkdir()
        (pkg/'__init__.py').touch()
        for file in ('language11az.py','lexical11bm.py'):
            shutil.copyfile(ROOT/'src/vibeweights'/file,pkg/file)
        program = """import sys,json
sys.path.insert(0,'.')
from vibeweights.lexical11bm import Lexicon
x=Lexicon('.')
a,q=json.load(sys.stdin)
print(json.dumps(x.match(x.enroll(a),q).argmax(1).tolist()))"""
        proc=subprocess.run([sys.executable,'-I','-B','-c',program],cwd=td,check=True,
                            text=True,capture_output=True,timeout=60,input=json.dumps([anchors,queries]))
        return json.loads(proc.stdout)


def evaluate(teacher,folder,center,az=None):
    raw=(ROOT/'tests/concepts11bm.json').read_bytes().replace(b'\r\n',b'\n')
    if hashlib.sha256(raw).hexdigest()!=EVAL:
        raise ValueError('concept labels changed')
    items=json.loads(raw)
    n=len(items)
    words=lambda k:[i[k] for i in items]
    anchors=words('de')
    languages=['en','fr','it']
    queries=sum((words(k) for k in languages),[])
    matches=[w.casefold()==anchors[i%n].casefold() for i,w in enumerate(queries)]
    model=Lexicon(folder)
    codec=model.codec
    predictions={}
    def add(name,z):
        predictions[name]=rank(z[:n],z[n:]).argmax(1).tolist()
    texts=anchors+queries
    predictions['spelling']=[max(range(n),key=lambda j:SequenceMatcher(
        None,w.casefold(),anchors[j].casefold()).ratio()) for w in queries]
    add('raw',embed(codec,lambda ix:teacher.get('embed_tokens',ix)-center,texts))
    add('student',model.vectors(texts))
    permutation=np.random.default_rng(16352).permutation(len(model.packed))
    add('permuted',embed(codec,lambda ix:decompress(model.packed[permutation[ix]]),texts))
    if restart(folder,anchors,queries)!=predictions['student']:
        raise AssertionError('restart')
    if az is not None:
        if hashlib.sha256(az.read_bytes()).hexdigest()!=AZ:
            raise ValueError('AZ projection')
        with np.load(az,allow_pickle=False) as data:
            codes=data['codes']
            add('az',embed(codec,lambda ix:codes[ix].astype('f'),texts))
    rows=[codec.encode(t) for t in texts]
    signals=teacher.forward(rows,save=(),trace=False)['final']
    add('full',unit(signals))
    metrics={}
    for k,out in predictions.items():
        good=[v==i%n for i,v in enumerate(out)]
        metrics[k]=dict(correct=sum(good),nonidentical=sum(b and not m for b,m in zip(good,matches,strict=True)),
                        by_language={l:sum(good[i*n:i*n+n]) for i,l in enumerate(languages)},
                        predictions=out)
    cc=lambda name:metrics[name]['correct']
    tokens=lambda ts:sum(len(ids) for t in ts for ids in forms(codec,t))
    return dict(anchors=n,queries=len(queries),nonidentical=matches.count(False),restarted=True,
                anchor_tokens=tokens(anchors),query_tokens=tokens(queries),
                full_tokens=sum(map(len,rows)),full_forward_batches=1,metrics=metrics,
                counts_pass=cc('student')>=cc('spelling')+10 and
                metrics['student']['nonidentical']>metrics['spelling']['nonidentical'] and
                cc('student')>=.8*cc('raw'),preserves_full_count=cc('student')>=.95*cc('full'))


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--teacher',type=Path)
    p.add_argument('--acquire',action='store_true')
    p.add_argument('--student',type=Path,required=True)
    p.add_argument('--evaluate',type=Path)
    p.add_argument('--az',type=Path)
    p.add_argument('--anchors',nargs='+')
    p.add_argument('--words',nargs='+')
    args=p.parse_args()
    if args.teacher is None:
        if not (args.anchors and args.words) or args.acquire or args.evaluate:
            p.error('supply --teacher to build or --anchors and --words to run')
        model=Lexicon(args.student)
        sim=model.match(model.enroll(args.anchors),args.words)
        print(json.dumps([dict(word=t,candidate=args.anchors[int(r.argmax())],score=float(r.max()))
                          for t,r in zip(args.words,sim,strict=True)]))
        return
    from vibeweights.qwen11az import Qwen,acquire
    if args.acquire:
        acquire(args.teacher)
    teacher=Qwen(args.teacher)
    center,result=build(teacher,args.student)
    print(json.dumps(result),flush=True)
    if args.evaluate:
        result.update(evaluate(teacher,args.student,center,args.az))
        result['passes']=result['counts_pass'] and result['total_bytes']<=result['embedding_bytes']/10
        result['elapsed_note']='Conversion time excludes acquisition, teacher verification and evaluation.'
        args.evaluate.write_text(json.dumps(result,allow_nan=False,indent=1)+'\n')
        print({k:v['correct'] for k,v in result['metrics'].items()})


if __name__=='__main__':
    main()
