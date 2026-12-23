"""Portable inference. Only the standard library and the student's own state."""
from collections import Counter
import base64,zlib
import json
import math
from pathlib import Path
import re
import sys


def features(text):
    counts=Counter()
    for word in re.findall(r'[^\W\d_]+',text.casefold()):
        counts['='+word]+=1.7
        word='^'+word+'$'
        for n in (3,4):
            for i in range(len(word)-n+1):
                counts[word[i:i+n]]+=1/math.sqrt(n)
    return counts


class Child:
    def __init__(self,state):
        if state['format']!='VibeWeights-PT11BA-1':
            raise ValueError('state')
        self.names=state['names']
        raw=base64.b64decode(state['lexicon'],validate=True)
        decoder=zlib.decompressobj()
        packed=decoder.decompress(raw,16*1024*1024)
        if not decoder.eof or decoder.unused_data:
            raise ValueError('lexicon')
        self.lexicon=json.loads(packed)
        if any(len(row)!=len(self.names) for _,row in self.lexicon.values()):
            raise ValueError('shape')
        self.skills=state['skills']
        self.parent=state['parent']

    @classmethod
    def load(cls,path):
        return cls(json.loads(Path(path).read_text(encoding='utf-8')))

    def choose(self,text):
        if not isinstance(text,str) or not 1<=len(text)<=500:
            raise ValueError('text')
        z=[0.]*len(self.names)
        for word,c in features(text).items():
            if word in self.lexicon:
                scale,row=self.lexicon[word]
                for i,w in enumerate(row):
                    z[i]+=c*scale*w
        if not any(z):
            return -1
        return max(range(len(z)),key=z.__getitem__)

    def calculate(self,slot,a,b):
        if not (-1<=a<=1 and -1<=b<=1):
            raise ValueError('Beide Eingaben müssen zwischen −1 und 1 liegen.')
        spec=self.skills.get(str(slot))
        if spec is None:
            return None
        if spec['type']=='osc':
            return math.fsum(b**d*(c*math.cos(math.pi*(i*a+j*b))+s*math.sin(math.pi*(i*a+j*b)))
                             for i,j,d,c,s in spec['weights'])
        if spec['type']=='cheb':
            def basis(x):
                t=[1.,x]
                for _ in range(3):
                    t.append(2*x*t[-1]-t[-2])
                return t
            u,v=basis(a),basis(b)
            return math.fsum(k*x for k,x in zip(spec['weights'],
                (u[i]*v[j] for i in range(5) for j in range(5-i)),strict=True))
        raise ValueError('type')


def main():
    # In test mode the worker has one state file and receives unlabeled requests on stdin.
    if sys.argv[1:]==['--worker']:
        def audit(event,args):
            if event.startswith(('socket.','subprocess.','os.system','ctypes.','import')):
                raise RuntimeError(event)
            if event=='open' and args[0]!='child.json':
                raise RuntimeError('unexpected input')
        sys.addaudithook(audit)
        with open('child.json',encoding='utf-8') as f:
            s=Child(json.load(f))
        data=json.load(sys.stdin)
        labels=[s.choose(t) for t in data['texts']]
        y={k:[s.calculate(int(k),*x) for x in data['points']] for k in s.skills}
        json.dump(dict(labels=labels,values=y),sys.stdout,allow_nan=False)
        return
    s=Child.load(sys.argv[1])
    if len(sys.argv)==2:
        for i,k in enumerate(s.names):
            if str(i) in s.skills:
                print(i,k)
        return
    slot=s.choose(sys.argv[2])
    if slot<0:
        print('Unbekannt')
        return
    print(s.names[slot])
    if len(sys.argv)==5:
        value=s.calculate(slot,float(sys.argv[3]),float(sys.argv[4]))
        print('Kein eigener Physikkopf für diese Frage.' if value is None else value)


if __name__=='__main__':
    main()
