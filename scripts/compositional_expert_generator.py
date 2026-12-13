"""LGM research reference: meta-learn a map from bounded textual task descriptors to weights.

Not an LLM, tokenizer, production Expert, or natural-language comprehension.
The generated affine expert runs using its emitted weights and inputs only.
"""
import hashlib
import itertools
import json
import numpy as np
from bounded_weightspace_compiler import digest, require

VOCAB=('amber','cobalt','jade','ochre','pearl','violet')
PAIR=tuple(itertools.combinations(range(len(VOCAB)),2))
SHAPE=(8,8)
def describe(ids):return 'expert: '+' '.join(VOCAB[i] for i in ids)
def descriptor(text):
    require(type(text) is str and text.startswith('expert: ') and len(text)<=100,'bounded descriptor')
    words=text[8:].split(' ')
    require(0<len(words)<=len(VOCAB) and len(set(words))==len(words) and all(w in VOCAB for w in words),
            'unknown or duplicate descriptor token')
    z=np.zeros(len(VOCAB),dtype=np.float64)
    for w in words:z[VOCAB.index(w)]=1
    return z
def features(text,interactions):
    z=descriptor(text)
    require(type(interactions) is bool,'fixed feature mode')
    return np.concatenate((z,np.array([z[i]*z[j] for i,j in PAIR]))) if interactions else z
def fit(descriptions,weights,interactions):
    require(isinstance(weights,np.ndarray) and weights.dtype==np.float32
            and weights.shape==(len(descriptions),*SHAPE) and np.isfinite(weights).all()
            and len({tuple(descriptor(t)) for t in descriptions})==len(descriptions),'distinct training experts')
    X=np.stack([features(t,interactions) for t in descriptions])
    require(np.linalg.matrix_rank(X)==X.shape[1],'identified meta-feature map')
    W=np.linalg.lstsq(X,weights.astype(np.float64).reshape(len(X),-1),rcond=None)[0].astype(np.float32)
    require(np.isfinite(W).all(),'finite learned generator')
    return np.ascontiguousarray(W)
def generate(description,decoder,interactions):
    x=features(description,interactions)
    require(isinstance(decoder,np.ndarray) and decoder.dtype==np.float32
            and decoder.shape==(len(x),SHAPE[0]*SHAPE[1]) and np.isfinite(decoder).all(),'exact generator ABI')
    before=digest(decoder)
    W=(x@decoder.astype(np.float64)).reshape(SHAPE).astype(np.float32)
    require(np.isfinite(W).all() and digest(decoder)==before,'immutable generator material')
    return np.ascontiguousarray(W)
def forward(W,X):
    require(W.shape==SHAPE and X.ndim==2 and X.shape[1]==SHAPE[1]
            and W.dtype==X.dtype==np.float32 and np.isfinite(W).all() and np.isfinite(X).all(),'standalone affine expert ABI')
    return X@W.T
def train_ids():
    return tuple(itertools.combinations(range(len(VOCAB)),1))+PAIR
def held_ids():
    return tuple(itertools.combinations(range(len(VOCAB)),3))+tuple(itertools.combinations(range(len(VOCAB)),4))
