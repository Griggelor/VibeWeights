"""Portable vocabulary student with reversible online enrolment. Only NumPy at runtime."""
import argparse
from hashlib import sha256
import io
import json
from pathlib import Path
import numpy as np


def normalize(x):
    return x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1.e-12)


def score(prototypes,vectors):
    center=prototypes.mean(axis=0)
    return normalize(vectors-center)@normalize(prototypes-center).T


def convert(words,x,width=128):
    if (len(words)<2 or len(set(words))!=len(words) or sorted(words)!=words or
            not all(isinstance(w,str) and w.isalpha() for w in words)
            or x.ndim!=2 or len(x)!=len(words) or not np.isfinite(x).all()
            or type(width) is not int or width<1):
        raise ValueError('bad vocabulary')
    features=normalize(x.astype('d'))
    features-=features.mean(axis=0)
    d,basis=np.linalg.eigh(features@features.T)
    z=basis[:,-width:]*np.sqrt(np.maximum(d[-width:],0))
    scale=np.maximum(abs(z).max(axis=1),1.e-12)/127
    body=io.BytesIO()
    np.savez_compressed(body,words=np.array(words),scale=scale.astype('<f4'),
                        codes=np.rint(z/scale[:,None]).astype('i1'))
    data=body.getvalue()
    return b'VWD1'+sha256(data).digest()+data


class Vocabulary:
    def __init__(self,blob):
        if blob[:4]!=b'VWD1' or sha256(blob[36:]).digest()!=blob[4:36]:
            raise ValueError('vocabulary checksum')
        self.source=blob[4:36].hex()
        with np.load(io.BytesIO(blob[36:]),allow_pickle=False) as data:
            words=data['words'].tolist()
            codes,scale=data['codes'],data['scale']
        if (len(words)<2 or sorted(set(words))!=words or not all(type(w) is str and w.isalpha() for w in words)
                or codes.dtype!=np.int8 or codes.ndim!=2 or len(codes)!=len(words) or not codes.shape[1]
                or scale.shape!=(len(words),) or not np.isfinite(scale).all() or not (scale>0).all()):
            raise ValueError('invalid vocabulary')
        self.vectors=dict(zip(words,codes.astype('d')*scale[:,None],strict=True))

    def matrix(self,words):
        if not words or any(w not in self.vectors for w in words):
            raise ValueError('outside vocabulary')
        return np.stack([self.vectors[w] for w in words])


class Concepts:
    def __init__(self,model,anchors):
        if len(anchors)<2 or len(set(anchors))!=len(anchors):
            raise ValueError('distinct anchors required')
        self.model=model
        self.anchors=tuple(anchors)
        self.base=model.matrix(anchors)
        self.examples={}
        self.weights=self.base.copy()
        self.revision=0

    def teach(self,word,target,revision):
        if type(revision) is not int or revision!=self.revision:
            raise ValueError('stale lesson')
        if word not in self.model.vectors:
            raise ValueError('outside vocabulary')
        updated=self.examples.copy()
        if target is None:
            if word not in updated:
                raise ValueError('no active lesson')
            del updated[word]
        else:
            if type(target) is not int or not 0<=target<len(self.anchors):
                raise ValueError('bad label')
            updated[word]=target
        w=self.base.copy()
        n=np.ones(len(w))
        for key in sorted(updated):
            i=updated[key]
            w[i]+=self.model.vectors[key]
            n[i]+=1
        self.examples=updated
        self.weights=w/n[:,None]
        self.revision+=1

    def scores(self,words):
        return score(self.weights,self.model.matrix(words))

    def suggest(self,word):
        if word not in self.model.vectors:
            return dict(action='unknown',revision=self.revision)
        row=self.scores([word])[0]
        i=int(row.argmax())
        return dict(action='review',candidate=self.anchors[i],revision=self.revision,
                    margin=float(row[i]-np.partition(row,-2)[-2]))


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('model',type=Path)
    parser.add_argument('--anchors',nargs='+',required=True)
    parser.add_argument('--words',nargs='+',required=True)
    args=parser.parse_args()
    student=Concepts(Vocabulary(args.model.read_bytes()),args.anchors)
    print(json.dumps([student.suggest(w) for w in args.words],allow_nan=False))


if __name__=='__main__':
    main()
