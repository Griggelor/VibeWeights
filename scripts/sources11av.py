"""Research inputs. Only the derived lecture features leave this job."""
import gzip
import json
import re
import struct
import subprocess
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
import numpy as np
from material11au import retry, fetch, lecture_frames
from expand11au import BASELINE

DIGITS = 'https://storage.googleapis.com/cvdf-datasets/mnist/'
TERMS = (r'\bdeterminants?\b', r'\btrace\b', r'\b(?:dot|inner)\s+products?\b')
TOKEN = re.compile('[a-z]+')


def handwriting():
    result = {}
    manifest = {}
    for split,n in [('train',60000),('t10k',10000)]:
        for role,magic in [('images-idx3',2051),('labels-idx1',2049)]:
            file = f'{split}-{role}-ubyte.gz'
            raw = subprocess.check_output(['curl','-fsSL','--retry','3','--max-time','90',
                                           '--max-filesize','12000000',DIGITS+file])
            manifest[file] = sha256(raw).hexdigest()
            decoded = gzip.decompress(raw)
            if struct.unpack('>II',decoded[:8]) != (magic,n):
                raise ValueError(file)
            if magic==2051:
                a = np.frombuffer(decoded[16:],np.uint8).reshape(n,14,2,14,2)
                result[split+'x'] = a.mean((2,4)).round().astype(np.uint8)
            else:
                result[split+'y'] = np.frombuffer(decoded[8:],np.uint8).reshape(n)
    np.savez_compressed('digits.npz',**result)
    return manifest


def caption(r):
    s=retry(lambda:fetch(r['url']))
    if sha256(s.encode()).hexdigest()!=r['sha']:
        raise ValueError('caption changed')
    words=[]
    times=[]
    stamp=None
    for line in s.splitlines():
        if '-->' in line:
            a=line.split()[0].replace(',','.').split(':')
            stamp=sum(float(v)*60**i for i,v in enumerate(reversed(a)))
        elif stamp is not None and line and not line.isdigit():
            tokens=TOKEN.findall(re.sub('<[^>]*>',' ',line.lower()))
            times.extend([int(stamp)]*len(tokens))
            words.extend(tokens)
    return words,times


def clips(r):
    words,times=caption(r)
    found=[]
    last=-100
    for i,w in enumerate(words):
        phrase=' '.join(words[i:i+2])
        for j,term in enumerate(TERMS):
            if re.match(term,phrase) and times[i]-last>=8:
                last=times[i]
                found.append((j,i,last))
    print('mentions',r['n'],r['split'],dict(Counter(z[0] for z in found)),flush=True)
    if not found or not (r['n'] in (14,15,16,17,18,19,20,21,22,25,27,28,32,34) or r['split']=='test'):
        return words,[]
    f=lecture_frames(r)
    if f is None:
        return words,[]
    out=[]
    for j,i,t in found:
        if t<4 or t+4>=len(f):
            continue
        span=words[max(0,i-24):i+25]
        clip=f[t-4:t+5].astype(float)/255.
        grid=clip.reshape(9,6,4,8,4).mean((2,4))
        motion=np.abs(np.diff(clip,axis=0)).reshape(8,4,6,4,8).mean((2,4))
        image=np.r_[grid.mean(0).ravel(),grid.std(0).ravel(),motion.ravel()]
        out.append((r['n'],t,j,span,image))
    return words,out


def main():
    hashes=handwriting()
    old=json.loads(BASELINE.read_text())
    rows=old['lecture']+json.loads((BASELINE.parent/'later.json').read_text())['later']
    rows=sorted((r for r in rows if r['course']==0),key=lambda r:r['n'])
    first={r['n'] for r in old['lecture'] if r['course']==0 and r['split']=='train'}
    with ThreadPoolExecutor(3) as pool:
        results=list(pool.map(clips,rows))
    freq=Counter(w for r,(words,_) in zip(rows,results) if r['n'] in first for w in words)
    vocab={w:i for i,(w,_) in enumerate(freq.most_common(768))}
    if list(vocab)[:1]==[]:
        raise ValueError('empty')
    records=[z for _,part in results for z in part]
    out={}
    for mask,key in [(False,'words'),(True,'masked')]:
        x=np.zeros((len(records),768),np.float32)
        for a,(_,_,j,span,_) in zip(x,records):
            for w in span:
                if w in vocab and not (mask and w in {'determinants','determinant','trace','inner','dot','product','products'}):
                    a[vocab[w]]+=1
        out[key]=x
    out['grid']=np.float32([z[-1] for z in records])
    for key,vals in zip(('lecture','seconds','kind'),zip(*[z[:3] for z in records])):
        out[key]=np.int32(vals)
    np.savez_compressed('clips.npz',**out)
    info=dict(digits=hashes,terms=TERMS,vocab=sha256(json.dumps(vocab,sort_keys=True).encode()).hexdigest(),
              samples=[list(z[:3]) for z in records],hashes={k:sha256(x.tobytes()).hexdigest() for k,x in out.items()})
    Path('aligned.json').write_text(json.dumps(info,indent=1)+'\n')
    print('usable',Counter((i%4==0,j) for i,t,j in info['samples']))


if __name__=='__main__':
    main()
