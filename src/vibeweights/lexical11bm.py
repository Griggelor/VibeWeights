"""A small word-vector student. Runtime needs no teacher or prototype examples."""
import hashlib
from pathlib import Path
import numpy as np
from .language11az import Tokens, unit

REV = '5cf2132abc99cad020ac570b19d031efec650f2b'
TOKENIZER = '83cdf8c3a34f68862319cb1810ee7b1e2c0a44e0864ae930194ddb76bb7feb8d'


def compress(rows):
    if (rows.ndim!=2 or not rows.size or rows.shape[1]%2 or
            not np.isfinite(rows).all()):
        raise ValueError('vectors')
    norm = abs(rows).max(axis=1,keepdims=True)
    codes = np.rint(7*rows/np.maximum(norm,1.e-20)).astype(np.int8)+7
    return (codes[:,::2] | (codes[:,1::2]<<4)).astype('u1')


def decompress(codes):
    if codes.ndim!=2 or codes.dtype!=np.uint8 or not codes.size:
        raise ValueError('packed vectors')
    v = np.stack((codes&15,codes>>4),axis=-1).reshape(len(codes),-1)
    if np.any(v>14):
        raise ValueError('invalid code')
    # Each vector is normalized before pooling. Its positive scale cancels.
    return unit(v.astype('f')-7)


def forms(codec,word):
    if not isinstance(word,str) or not word.isalpha() or len(word)>100:
        raise ValueError('one word')
    low = word.lower()
    return [codec.encode(t)[:-1] for t in (low, ' '+low,low.capitalize(),' '+low.capitalize())]


def embed(codec,fetch,words):
    rows = [r for t in words for r in forms(codec,t)]
    if not rows or min(map(len,rows))<1:
        raise ValueError('unknown token')
    ids,inv = np.unique(np.concatenate(rows),return_inverse=True)
    x = unit(fetch(ids))[inv]
    group = unit(np.add.reduceat(x,np.cumsum([0]+list(map(len,rows[:-1]))),axis=0))
    return unit(group.reshape(len(words),4,-1).sum(axis=1))


def rank(x,y):
    # Remove the common component estimated on enrolled anchors only.
    mu = x.mean(axis=0)
    return unit(y-mu)@unit(x-mu).T


class Lexicon:
    def __init__(self,folder):
        folder = Path(folder)
        tokenizer = folder/'tokenizer.json'
        if hashlib.sha256(tokenizer.read_bytes()).hexdigest()!=TOKENIZER:
            raise ValueError('tokenizer')
        self.codec = Tokens(tokenizer)
        self.packed = np.load(folder/'student.npy',mmap_mode='r',allow_pickle=False)
        if self.packed.dtype!=np.uint8 or self.packed.shape!=(151665,128):
            raise ValueError('incompatible student')

    def vectors(self,words):
        return embed(self.codec,lambda ids:decompress(self.packed[ids]),words)

    def enroll(self,anchors):
        if len(anchors)<2 or len(set(anchors))!=len(anchors):
            raise ValueError('need distinct anchors')
        return self.vectors(anchors)

    def match(self,bank,words):
        if (bank.ndim!=2 or bank.shape[1]!=256 or len(bank)<2 or
                not np.isfinite(bank).all()):
            raise ValueError('invalid concept bank')
        return rank(bank,self.vectors(words))
