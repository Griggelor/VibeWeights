"""Small frame sample keyed to references in verified PT11AW subtitle tracks."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import tempfile
import json
import subprocess
from hashlib import sha256
import numpy as np
from sources11av import caption
from collect11aw import POINT
from video11ah import sha

SOURCE=Path('docs/evidence/pt11/sheet11aw/pointing.json')
PICKS=(2,4,5,7,11,12,16,20,21,22)


def one(r):
    n=r['n']
    try:
        words,times=caption(r)
        eligible=[i for i,w in enumerate(words) if w in POINT and 20<times[i]<r['frames']-20]
        rng=np.random.default_rng([9824,n])
        selected=[]
        for i in rng.permutation(eligible):
            if all(abs(times[i]-times[j])>=55 for j in selected):
                selected.append(i)
                if len(selected)==16:
                    break
        selected.sort()
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'ocw.mp4'
            url=r['video']
            if not url.startswith('https://archive.org/download/'):
                raise ValueError('host')
            subprocess.run(['curl','-fsSL','--proto','=https','--proto-redir','=https',
                 '--max-time','450','--max-filesize','200000000','-o',str(path),url],
                 check=True,timeout=468)
            if sha(path)!=r['film']:
                raise ValueError('film changed')
            which='+'.join('eq(n\\,%d)'%(times[i]+1) for i in selected)
            output=subprocess.check_output(['ffmpeg','-loglevel','error','-threads','2','-i',str(path),'-an',
                 '-vf',f'fps=1,select={which},scale=256:192:flags=area,format=gray','-fps_mode','vfr',
                 '-f','rawvideo','-'],timeout=128)
            frames=np.frombuffer(output,np.uint8).reshape(len(selected),192,256)
        print('extracted',n,len(frames),flush=True)
        return [(n,times[i]+1,words[i-16:i+17],frame) for i,frame in zip(selected,frames)]
    except (ValueError,OSError,subprocess.SubprocessError) as err:
        print('unavailable',n,type(err).__name__,flush=True)
        return []


def main():
    rows=[r for r in json.loads(SOURCE.read_text())['films'] if r['n'] in PICKS]
    with ThreadPoolExecutor(5) as pool:
        data=[v for part in pool.map(one,rows) for v in part]
    if not any(n%4==0 for n,*_ in data) or not any(n%4 for n,*_ in data):
        raise ValueError('missing split')
    order=np.random.default_rng(94562).permutation(len(data))
    examples=[data[i] for i in order]
    from collections import Counter
    freq=Counter(w for n,t,words,img in examples if n%4 for w in words)
    vocab={w:i for i,(w,_) in enumerate(freq.most_common(512))}
    x=np.zeros((len(data),len(vocab)),np.uint8)
    for a,(_,_,words,_) in zip(x,examples):
        for w in words:
            if w in vocab:
                a[vocab[w]]+=1
    a=dict(text=x,frames=np.stack([r[-1] for r in examples]),origin=np.int32([r[:2] for r in examples]))
    np.savez_compressed('boards.npz',**a)
    print('sample',len(data),{k:sha256(x.tobytes()).hexdigest() for k,x in a.items()})


if __name__=='__main__':
    main()
