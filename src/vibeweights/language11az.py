"""Portable Qwen tokenizer for ordinary German and English cues, and route readouts."""
import json,re,unicodedata
import numpy as np

PATTERN=re.compile(
 r"(?i:'s|'t|'re|'ve|'m|'ll|'d)|(?:[^\w\r\n]|_)?[^\W\d_]+|\d| ?(?:[^\s\w]|_)+[\r\n]*|\s*[\r\n]+|\s+(?!\S)|\s+")


class Tokens:
    def __init__(self,path):
        with path.open(encoding='utf-8') as f:
            model=json.load(f)['model']
        self.vocab=model['vocab']
        self.rank={tuple(v):i for i,v in enumerate(model['merges'])}
        self.table={}
        j=256
        for b in range(256):
            if 33<=b<=126 or 161<=b<=172 or 174<=b<=255:
                self.table[b]=chr(b)
            else:
                self.table[b]=chr(j)
                j+=1

    def encode(self,text):
        if not 1<=len(text)<=500:
            raise ValueError('Bitte kürzeren Text eingeben.')
        ids=[]
        for piece in PATTERN.findall(unicodedata.normalize('NFC',text)):
            letters=[self.table[b] for b in piece.encode()]
            while len(letters)>1:
                rank,i=min((self.rank.get((letters[i],letters[i+1]),10**9),i) for i in range(len(letters)-1))
                if rank==10**9:
                    break
                letters[i:i+2]=[letters[i]+letters[i+1]]
            ids.extend(self.vocab[k] for k in letters)
        return ids+[151645]


def unit(x):
    return x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1.e-12)


def fit(x,y,alpha=.12):
    mean=x.mean(0)
    z=unit(x-mean)
    head=z.T@np.linalg.solve(z@z.T+alpha*np.eye(len(z)),y)
    return mean,head


def scores(x,model):
    mean,head=model
    return unit(x-mean)@head


def average(rows,ids,w):
    idx={int(k):i for i,k in enumerate(ids)}
    def one(row):
        return w[[idx[j] for j in row[:-1]]].mean(0)
    return np.stack([one(r) for r in rows])


def options(root):
    folder=root/'data/language'
    ready=(folder/'routes.npz').is_file() and (folder/'tokenizer.json').is_file()
    from .qwen11az import FILES
    return dict(compact=ready,full=ready and all((root/'qwen4b'/k).is_file() for k in FILES))


class Adapter:
    def __init__(self,root):
        self.root=root
        folder=root/'data/language'
        from .qwen11az import FILES,digest
        if digest(folder/'tokenizer.json')!=FILES['tokenizer.json']:
            raise ValueError('Falscher Tokenizer')
        self.codec=Tokens(folder/'tokenizer.json')
        with np.load(folder/'routes.npz',allow_pickle=False) as data:
            self.head=data['mean'],data['head']
            self.sources=data['sources'].tolist()
            self.codes=data['codes']
            self.scale=data['scale']
        self.q=None

    def choose(self,cue,mode):
        ids=self.codec.encode(cue)
        if not 1<len(ids)<=256:
            raise ValueError('Bitte eine kürzere Aufgabe eingeben.')
        if mode=='full':
            if self.q is None:
                from .qwen11az import Qwen
                self.q=Qwen(self.root/'qwen4b')
            v=self.q.forward([ids],save=())['final']
            output=scores(v,self.head)[0]
        elif mode=='compact':
            tokens=ids[:-1]
            output=(self.codes[tokens]*self.scale[tokens]).mean(0)
        else:
            raise ValueError('Unbekannter Sprachmodus.')
        if not np.isfinite(output).all():
            raise ValueError('Unbrauchbare Sprachdaten.')
        return self.sources[int(output.argmax())]
