"""Discover later lectures and encode their contexts using only the initial vocabulary."""
from collections import Counter
import json
from hashlib import sha256
from pathlib import Path
import re
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urljoin
import numpy as np
from material11au import BASE,COURSES,read_caption,retry,fetch,announce,put

BASELINE=Path(__file__).resolve().parents[1]/'docs/evidence/pt11/campus11au/sources.json'


def school_files(c,initial):
    page=BASE+COURSES[c]+'/resources/lecture-videos/'
    raw=retry(lambda:fetch(page))
    entries={r['n']:r['source'] for r in initial}
    for ref in re.findall(r'href="([^"]+)"',raw):
        url=urljoin(page,ref)
        if not url.startswith(BASE+COURSES[c]+'/resources/'):
            continue
        match=re.search(r'/resources/lecture-(\d+)(?:-|/)',url)
        if match:
            entries.setdefault(int(match[1]),url)
    return [(c,n,entries[n]) for n in sorted(entries)]


def main():
    old=json.loads(BASELINE.read_text())
    data={}
    tokens={}
    for c in range(len(COURSES)):
        previous=[r for r in old['lecture'] if r['course']==c]
        known={r['n']:r['sha'] for r in previous}
        with ThreadPoolExecutor(4) as pool:
            rows=[r for r in pool.map(read_caption,school_files(c,previous)) if r and len(r['words'])>200]
        seen={r['n']:r['sha'] for r in rows}
        if not all(seen[n]==value for n,value in known.items()):
            raise ValueError('initial source changed')
        freq=Counter(w for r in rows if r['n'] in known and r['n']%4 for w in r['words'])
        labels=[w for w,_ in freq.most_common() if len(w)>=6][:64]
        vocab={w:i for i,(w,_) in enumerate(freq.most_common(768))}
        if sha256(json.dumps([labels,vocab]).encode()).hexdigest()!=dict(old['vocab'])[c]:
            raise ValueError('encoding changed')
        tokens['words'+str(c)]=[labels,vocab]
        mapping={w:i for i,w in enumerate(labels)}
        new=[r for r in rows if r['n'] not in known]
        if len(new)<2:
            raise ValueError('not enough additional lectures')
        held={r['n'] for r in new if r['n']%4==0} or {new[-1]['n']}
        seen_text=set()
        for r in rows:
            key=sha256(' '.join(r['words']).encode()).hexdigest()
            if key in seen_text:
                raise ValueError('duplicate captions')
            seen_text.add(key)
            if r in new:
                r['split']='test' if r['n'] in held else 'train'
                announce('LATER',{**r,'words':len(r['words'])})
        for split in ('train','test'):
            x,y,g=[],[],[]
            for r in new:
                if r['split']!=split:
                    continue
                words=r['words']
                for j in range(6,len(words)-6):
                    target=words[j]
                    if target in mapping:
                        ids=[vocab[w] for w in words[j-6:j+7] if w!=target and w in vocab]
                        if ids:
                            x.append(ids+[-1]*(12-len(ids)))
                            y.append(mapping[target])
                            g.append(r['n'])
            put(data,'words'+str(c),split,np.asarray(x,np.int16),y,g)
    np.savez_compressed('later.npz',**data)
    Path('vocab.json').write_text(json.dumps(tokens))


if __name__=='__main__':
    main()
