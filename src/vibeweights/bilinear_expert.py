"""Experimental two-class expert over typed identities. No persistent example store."""
from dataclasses import dataclass
from math import exp, isfinite, log1p
from random import Random


@dataclass
class BilinearExpert:
    rooms: list
    symbols: list

    @classmethod
    def create(cls, size, seed):
        rng = Random(seed)
        return cls([rng.uniform(-0.1, 0.1) for _ in range(size)],
                   [rng.uniform(-0.1, 0.1) for _ in range(size)])

    def __post_init__(self):
        if not self.rooms or len(self.rooms) != len(self.symbols) or not all(
                isfinite(x) for x in self.rooms + self.symbols):
            raise ValueError("invalid factor vectors")

    def index(self, i):
        return type(i) is int and 0 <= i < len(self.rooms)

    def predict(self, i, j):
        if not self.index(i) or not self.index(j):
            return 0
        score = self.rooms[i] * self.symbols[j]
        return 0 if abs(score) < 1.0 else (1 if score > 0 else -1)

    def step(self, samples, *, local_room=None, rate=0.5):
        if not samples or not 0 < rate <= 1 or (local_room is not None and not self.index(local_room)):
            raise ValueError("invalid training budget")
        u, v = self.rooms, self.symbols
        du, dv, loss = [0.0]*len(u), [0.0]*len(v), 0.0
        for i, j, y in samples:
            if not self.index(i) or not self.index(j) or y not in (-1, 1):
                raise ValueError("invalid example")
            if local_room is not None and local_room != i:
                raise ValueError("room mismatch")
            margin = y*u[i]*v[j]
            loss += max(0.0, -margin) + log1p(exp(-abs(margin)))
            p = exp(-abs(margin))
            grad = -y * ((p if margin >= 0 else 1.0) / (1.0+p))
            du[i] += grad*v[j]
            dv[j] += grad*u[i]
        scale = rate/len(samples)
        for k in range(len(u)):
            if local_room is None or k == local_room:
                u[k] -= scale*du[k]
            if local_room is None:
                v[k] -= scale*dv[k]
        return loss/len(samples)

    def withdraw(self, room):
        if not self.index(room):
            raise ValueError("unknown room")
        self.rooms[room] = 0.0
