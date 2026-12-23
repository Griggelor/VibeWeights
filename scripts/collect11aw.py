"""Noncommercial research. Build temporal observations from a new MIT OCW course."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
import json
import re
import subprocess
import tempfile
from urllib.parse import urljoin
import numpy as np
from sources11av import retry, fetch, caption
from video11ah import sha

BASE='https://ocw.mit.edu/courses/18-01-single-variable-calculus-fall-2006/'
NUMBERS='zero one two three four five six seven eight nine'.split()
POINT={'this','these','here','there','that','those'}


def movie(n,page):
    raw=retry(lambda:fetch(page))
    media=re.search(r'data-downloadlink\s*=\s*"([^"]+\.mp4)"',raw)
    track=re.search(r'<track[^>]+src="([^"]+\.vtt)"',raw)
    if not track or not media:
        raise ValueError('missing media')
    url=urljoin(page,track[1])
    video=re.sub(r'^https?://(www\.)?archive.org/','https://archive.org/',media[1])
    if not url.startswith(BASE) or not video.startswith('https://archive.org/download/'):
        raise ValueError('unexpected host')
    r=dict(n=n,page=page,url=url,video=video,sha=sha256(retry(lambda:fetch(url)).encode()).hexdigest())
    words,times=caption(r)
    with tempfile.TemporaryDirectory() as work:
        path=Path(work)/'lesson.mp4'
        subprocess.run(['curl','-fsSL','--proto','=https','--proto-redir','=https','--retry','1',
             '--max-time','210','--max-filesize','450000000','-o',str(path),video],check=True,timeout=450)
        r['film']=sha(path)
        raw=subprocess.check_output(['ffmpeg','-loglevel','error','-threads','2','-i',str(path),
             '-an','-vf','fps=1,scale=64:48:flags=area,format=gray','-f','rawvideo','-'],timeout=160)
        frames=np.frombuffer(raw,np.uint8).reshape(-1,48,64)
        r['frames']=len(frames)
    last=-100
    rows=[]
    for j,w in enumerate(words):
        t=times[j]
        if w not in NUMBERS or t-last<6 or t<4 or t+4>=len(frames):
            continue
        last=t
        text=words[max(0,j-8):j]+words[j+1:j+9]
        seq=frames[t-4:t+5].astype(float)/255.
        grid=seq.reshape(9,8,6,8,8)
        x=np.r_[grid.mean((0,2,4)).ravel(),grid.std((2,4)).mean(0).ravel(),
                np.abs(np.diff(grid,axis=0)).reshape(4,2,8,6,8,8).mean((1,3,5)).ravel()]
        rows.append((n,t,NUMBERS.index(w),int(bool(POINT.intersection(text))),text,x))
    r['events']=len(rows)
    print('usable',n,len(rows),flush=True)
    return r,rows


def collect(item):
    try:
        return movie(*item)
    except (ValueError,OSError,subprocess.SubprocessError) as err:
        print('unavailable',item[0],str(err)[:160],flush=True)
        return None


def main():
    html=retry(lambda:fetch(BASE+'resources/lecture-videos/'))
    pages={}
    for link in re.findall('href="([^"]+)"',html):
        url=urljoin(BASE,link)
        if url.startswith(BASE+'resources/'):
            m=re.search(r'/lecture-(\d+)(?:-|/)',url)
            if m:
                pages.setdefault(int(m[1]),url)
    picks=sorted((n,url) for n,url in pages.items() if n<=22)
    print('lessons',picks,flush=True)
    with ThreadPoolExecutor(4) as pool:
        results=[a for a in pool.map(collect,picks) if a]
    if len(results)<5 or sum(r['n']%4==0 for r,_ in results)<2:
        raise ValueError('insufficient coverage')
    rows=[row for _,group in results for row in group]
    freq=Counter(w for n,_,_,_,text,_ in rows if n%4 for w in text)
    vocab={w:i for i,(w,_) in enumerate(freq.most_common(768))}
    a=np.zeros((len(rows),768),np.uint8)
    for x,(_,_,_,_,words,_) in zip(a,rows):
        for w in words:
            if w in vocab:
                x[vocab[w]]+=1
    data={'text':a,'image':np.float32([z[-1] for z in rows]),'events':np.int32([z[:4] for z in rows])}
    info=dict(films=[r for r,_ in results],hashes={k:sha256(x.tobytes()).hexdigest() for k,x in data.items()},
              vocabulary=sha256(json.dumps(vocab,sort_keys=True).encode()).hexdigest())
    np.savez_compressed('pointing.npz',**data)
    Path('pointing.json').write_text(json.dumps(info,indent=2)+'\n')
    print('events',len(rows))


if __name__=='__main__':
    main()
