"""Read variable-size underlined forms from grayscale pixels and a written reference."""
import re
import numpy as np


def runs(line):
    edges=np.diff(np.r_[0,line.astype(int),0])
    return list(zip(np.flatnonzero(edges==1),np.flatnonzero(edges==-1)))


def scan(page):
    rows=[]
    for y in np.flatnonzero((page>0).sum(1)>=14):
        cells=[]
        for a,b in runs(page[y]>0):
            if b-a<14 or y<16 or not np.all(page[y,a:b]==page[y,a]):
                continue
            n=round((b-a)/14)
            if not 0<=b-a-14*n<=4:
                continue
            left=a+(b-a-14*n)//2
            ink=page[y-16:y-2,left:left+14*n].reshape(14,n,14).transpose(1,0,2)
            cells.append((ink.reshape(n,196),page[y,a]>128))
        if cells:
            rows.append(cells)
    return rows


def locate(rows,ref):
    m=re.fullmatch(r'Zeile (\d+) von (oben|unten), (.+)',ref)
    if not m or not 1<=int(m[1])<=len(rows):
        return None
    r=rows[int(m[1])-1 if m[2]=='oben' else -int(m[1])]
    if m[3]=='markierte Felder von links':
        result=[v for v,mark in r if mark]
    else:
        f=re.fullmatch(r'Felder (\d+(?:/\d+){3}) von (rechts|links)',m[3])
        if not f:
            return None
        ids=[int(k) for k in f[1].split('/')]
        if min(ids)<1 or max(ids)>len(r):
            return None
        result=[r[-i if f[2]=='rechts' else i-1][0] for i in ids]
    return result if len(result)==4 else None


def numbers(hand,blocks):
    sizes=np.array([len(q) for q in blocks])
    ink=np.vstack(blocks)
    digits=np.concatenate([hand.read(ink[i:i+1024].astype(float)/255.)
                           for i in range(0,len(ink),1024)])
    end=np.cumsum(sizes)
    factors=10.**(np.repeat(end,sizes)-1-np.arange(len(ink)))
    return np.add.reduceat(digits*factors,end-sizes)
