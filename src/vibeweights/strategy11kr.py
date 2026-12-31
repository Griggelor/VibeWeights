"""Learn an intervention choice from closed schools, without current labels."""
from dataclasses import dataclass

import numpy as np

from . import utility11jy as jy

METHODS = ('own','quarter','half','kd','mutual','full','single','project')
CHANNELS = ('learned','age','blind')
SCALE = 32768**2


def features(own, bank, count, ids):
    """Integer sufficient inputs. This experiment uses equal class lists."""
    if type(count) is not int or count < 2:
        raise ValueError('invalid support')
    scores = jy.ju.products(own,bank)
    if bank.shape[1]*SCALE*len(own)**2 >= 2**53:
        raise ValueError('inexact summary products')
    if (type(ids) is not np.ndarray or ids.shape != (len(own),) or ids.dtype.kind != 'i'
            or ids.min() < -1 or ids.max() >= len(bank)
            or len(set(ids[ids >= 0].tolist())) != int((ids >= 0).sum())):
        raise ValueError('invalid mapping')
    ordered = np.sort(scores,axis=1)
    first, second = ordered[:,-1], ordered[:,-2]
    tied = (scores == scores.max(axis=0))
    mutual = (scores == first[:,None]) & (first > second)[:,None] & tied & (tied.sum(axis=0) == 1)
    return [count,int(mutual.sum()),int(first.sum()),int(first.max()),
            int((first-second).sum()),int(scores.sum()),int((ids >= 0).sum())]


def _design(rows, classes):
    if (type(rows) is not list or any(type(x) is not list or len(x) != 7
            or any(type(y) is not int or abs(y) >= 2**53 for y in x)
            or x[0]<2 or not 0<=x[1]<=classes or not 0<=x[6]<=classes or x[4]<0 for x in rows)):
        raise ValueError('invalid context')
    values = np.asarray(rows,float).reshape(-1,7)
    values[:,0] = np.log2(values[:,0])
    return values/[1,classes,classes*SCALE,SCALE,classes*SCALE,classes**2*SCALE,classes]


@dataclass(frozen=True)
class Strategy:
    mean: np.ndarray
    divisor: np.ndarray
    intercept: np.ndarray
    slopes: np.ndarray
    classes: int

    @classmethod
    def fit(cls, inputs, effects, channel='learned', *, classes=8, per_class=2):
        """One paired observation for each prior lesson, offer and receiver."""
        if channel not in CHANNELS:
            raise ValueError('unknown control')
        if any(type(n) is not int or n<1 for n in (classes,per_class)) or classes<2 or classes*per_class >= 2**53:
            raise ValueError('invalid support')
        x = _design(inputs,classes)
        if type(effects) is not list or len(effects) != len(x):
            raise ValueError('unpaired effects')
        if not len(x):
            return cls(np.zeros(7),np.ones(7),np.zeros(16),np.zeros((7,16)),classes)
        y = np.asarray(effects,object)
        if (y.shape != (len(x),len(METHODS),2)
                or any(type(v) is not int or not 0 <= v <= classes*per_class for v in y.flat)
                or y[:,0].any() or (y.sum(axis=2)>classes*per_class).any()):
            raise ValueError('invalid earlier effects')
        y = y.astype(float).reshape(len(x),-1)
        if channel == 'blind':
            x[:] = 0
        if channel == 'age':
            x[:,1:] = 0
        mean, sigma = x.mean(axis=0),x.std(axis=0)
        sigma[x.min(axis=0)==x.max(axis=0)] = np.inf
        z = (x-mean)/sigma
        intercept = y.mean(axis=0)
        slopes = np.linalg.solve(z.T@z + (len(z)/7)*np.eye(7),z.T@(y-intercept))
        return cls(mean,sigma,intercept,slopes,classes)

    def choose(self, inputs, price=1):
        if type(price) is not int or price < 1 or price > 2**53:
            raise ValueError('invalid price')
        z = (_design(inputs,self.classes)-self.mean)/self.divisor
        estimates = np.maximum(0,(self.intercept+z@self.slopes).reshape(len(z),len(METHODS),2))
        utility = estimates[:,:,0]-price*estimates[:,:,1]
        return np.round(utility,9).argmax(axis=1).tolist()
