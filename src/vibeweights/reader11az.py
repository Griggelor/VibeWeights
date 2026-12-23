"""Meta-regression from unordered ReLU neurons to a stand-alone polynomial."""
import numpy as np


def terms(x,degree=4):
    a,b=np.polynomial.chebyshev.chebvander(x,degree).transpose(1,2,0)
    return np.stack([a[i]*b[j] for i in range(degree+1) for j in range(degree+1-i)],1)


def features(weights,centers):
    # One row per neuron. Pair the output edge with its input edges and bias.
    v,out=weights
    length=np.linalg.norm(v,axis=1)
    u=v/np.where(length,length,1.)[:,None]
    return (out*length)@np.exp(5*(u@centers.T-1))


class Reader:
    def __init__(self,n=128,seed=88201):
        x=np.random.default_rng(seed).normal(size=(n,3))
        self.centers=x/np.linalg.norm(x,axis=1,keepdims=True)

    def fit(self,networks,coefficients):
        x=np.stack([features(w,self.centers) for w in networks])
        self.decoder=np.linalg.solve(x.T@x+1.e-5*np.eye(x.shape[1]),x.T@coefficients)
        return self

    def read(self,weights):
        return features(weights,self.centers)@self.decoder
