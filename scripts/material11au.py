"""Prepare non-commercial research features, keeping recordings and words on the runner."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
from urllib.parse import urljoin, urlsplit
import json
import re
import subprocess
import tempfile
import time
import zipfile
import numpy as np
from ocw11au import BASE, COURSES, fetch, resources
from video11ah import DATA, SPLITS, CLASSES, sha, decode


def announce(tag, value):
    print('PT11AU '+tag+' '+json.dumps(value, sort_keys=True), flush=True)


def retry(fn):
    for attempt in range(3):
        try:
            return fn()
        except (OSError,ValueError):
            if attempt==2:
                raise
            time.sleep(2+attempt)


def read_caption(entry):
    course, n, page = entry
    html = retry(lambda: fetch(page))
    track = re.search(r'<track[^>]+src="([^"]+\.vtt)"', html)
    media = re.search(r'data-downloadlink\s*=\s*"([^"]+\.mp4)"', html)
    if not track:
        announce('MISS', page)
        return None
    url = urljoin(page,track[1])
    if not url.startswith(BASE+COURSES[course]+'/'):
        raise ValueError(url)
    raw = retry(lambda:fetch(url))
    lines = [s for s in raw.splitlines() if '-->' not in s and not s.isdigit() and not s.startswith('WEBVTT')]
    words = re.findall(r"[a-z]+",re.sub(r'<[^>]+>', ' ', ' '.join(lines)).lower())
    movie = None if not media else re.sub(r'^https?://(www\.)?archive.org/', 'https://archive.org/',media[1])
    return dict(course=course,n=n,url=url,words=words,video=movie,
                source=page,sha=sha256(raw.encode()).hexdigest())


def captions():
    files = []
    for c, name in enumerate(COURSES):
        refs,_ = retry(lambda:resources(name))
        for page in refs:
            match = re.search('/resources/lecture-([0-9]+)(?:-|/)',page)
            if match:
                files.append((c,int(match[1]),page))
    with ThreadPoolExecutor(4) as pool:
        rows = [r for r in pool.map(read_caption,sorted(set(files))) if r and len(r['words'])>200]
    # Deduplicate before splitting. Hold out entire lectures, including their frames.
    used = set()
    for r in rows:
        key = sha256(' '.join(r['words']).encode()).hexdigest()
        if key in used:
            raise ValueError('repeated lecture')
        used.add(key)
        r['split'] = 'test' if r['n']%4==0 else 'train'
        announce('LECTURE', {**r,'words':len(r['words'])})
    return rows


def context(rows, c, data):
    # Predict a frequent content word from ±6 words. Exclude target repetitions.
    train = Counter(w for r in rows if r['course']==c and r['split']=='train' for w in r['words'])
    labels = [w for w,_ in train.most_common() if len(w)>=6][:64]
    if len(labels)!=64:
        raise ValueError('incomplete vocabulary')
    mapping = {w:i for i,w in enumerate(labels)}
    vocab = {w:i for i,(w,_) in enumerate(train.most_common(768))}
    announce('VOCAB',[c,sha256(json.dumps([labels,vocab]).encode()).hexdigest()])
    for split in ('train','test'):
        x,y,group = [],[],[]
        for r in rows:
            if r['course']!=c or r['split']!=split:
                continue
            words = r['words']
            for j in range(6,len(words)-6):
                target = words[j]
                if target not in mapping:
                    continue
                ids = [vocab[w] for w in words[j-6:j+7] if w!=target and w in vocab]
                if ids:
                    x.append(ids+[-1]*(12-len(ids)))
                    y.append(mapping[target])
                    group.append(r['n'])
        put(data,'words'+str(c),split,np.asarray(x,np.int16),y,group)


def put(data,name,split,x,y,groups):
    if len(y)<64 or not len(x)==len(y)==len(groups):
        raise ValueError((name,split,len(y)))
    for k,a in zip(('x','y','g'),(x,y,groups)):
        data[f'{name}_{split}_{k}']=np.asarray(a)
    announce('BANK',[name,split,len(y),len(set(groups)),list(x.shape)])


def lecture_frames(r):
    url=r['video']
    if not url or not url.startswith('https://archive.org/download/'):
        return None
    with tempfile.TemporaryDirectory() as work:
        path=Path(work)/'source.mp4'
        try:
            subprocess.run(['curl','--proto','=https','--proto-redir','=https','-fsSL','--retry','1',
                            '--max-time','190','--max-filesize','260000000','-o',str(path),url],
                           timeout=260,check=True)
            result=subprocess.run(['ffmpeg','-loglevel','error','-threads','2','-i',str(path),
                         '-an','-vf','fps=1,scale=32:24:flags=area,format=gray','-f','rawvideo','-'],
                          capture_output=True,timeout=140,check=True)
            frames=np.frombuffer(result.stdout,np.uint8).reshape(-1,24,32)
            announce('FILM',[r['course'],r['n'],url,sha(path),len(frames)])
            return frames
        except (OSError,ValueError,subprocess.SubprocessError) as err:
            announce('UNAVAILABLE',[url,str(err)[:160]])
            return None


def lectures(rows,data):
    select = [r for c in range(3) for split,n in [('train',2),('test',1)]
              for r in [r for r in rows if r['course']==c and r['split']==split and r['video']][:n]]
    parts={'train':[], 'test':[]}
    with ThreadPoolExecutor(3) as pool:
        for r, f in zip(select,pool.map(lecture_frames,select)):
            if f is None or len(f)<100:
                continue
            # At second t predict whether another substantial visual change occurs in t+1..t+3.
            a=f.astype(float)/255.
            diff=np.abs(np.diff(a,axis=0)).reshape(-1,4,6,4,8).mean((2,4))
            x=np.concatenate([diff[j:len(diff)-10+j].reshape(-1,16) for j in range(8)],axis=1)
            y=np.stack([diff[j:len(diff)-10+j].mean((1,2)) for j in (8,9,10)]).max(0)
            parts[r['split']].append((x,y,[1000*r['course']+r['n']]*len(y)))
    if all(parts.values()):
        threshold=np.quantile(np.concatenate([v[1] for v in parts['train']]),.75)
        announce('THRESHOLD',float(threshold))
        for split,lst in parts.items():
            x,y,g=map(np.concatenate,zip(*lst))
            put(data,'change',split,x.astype(np.float32),(y>threshold).astype(int),g)


def activity_features(frames):
    # Temporal order, movement by region, autocorrelation and changes of centroid.
    f = frames.astype(np.float32)/255
    v = np.abs(np.diff(f,axis=0))
    grid = v.reshape(len(v),4,12,8,8).mean((2,4)).reshape(len(v),32)
    starts = np.arange(0,len(v)-31,4)
    if not len(starts):
        return np.empty((0,144))
    block = grid[starts[:,None]+np.arange(32)]
    temporal = block.mean(2)
    centred = temporal-temporal.mean(1,keepdims=True)
    spec = np.abs(np.fft.rfft(centred,axis=1))[:,1:]
    return np.column_stack((block.mean(1),block.std(1),block[:,:8].mean(1),
                            block[:,-8:].mean(1),spec)).astype(np.float32)


def physical(root, data):
    sums=json.loads((DATA/'kth.json').read_text())
    seen=set()
    parts={'train':[], 'test':[]}
    for label,name in enumerate(CLASSES):
        path=root/(name+'.zip')
        if sha(path)!=sums[path.name]:
            raise ValueError('recording hash mismatch')
        with zipfile.ZipFile(path) as z:
            for file in sorted(z.namelist()):
                m=re.search(r'person(\d+)_'+name+r'_d([1-4])(?:_uncomp)?\.avi$',file,re.I)
                if m:
                    person=int(m[1])
                    split,=[k for k,p in SPLITS.items() if person in p]
                    if split=='cal':
                        continue
                    raw=z.read(file)
                    key=sha256(raw).hexdigest()
                    if key in seen:
                        raise ValueError('duplicate movie')
                    seen.add(key)
                    x=activity_features(decode(raw))
                    parts[split].append((x,[label]*len(x),[person]*len(x)))
    for split,records in parts.items():
        announce('RECORDINGS',[split,len(records)])
        x,y,g=map(np.concatenate,zip(*records))
        put(data,'actions',split,x,y,g)


if __name__=='__main__':
    data={}
    rows=captions()
    for c in range(3):
        context(rows,c,data)
    lectures(rows,data)
    physical(Path('kth'),data)
    for key in sorted(data):
        announce('DIGEST',[key,sha256(data[key].tobytes()).hexdigest()])
    np.savez_compressed('material.npz',**data)
