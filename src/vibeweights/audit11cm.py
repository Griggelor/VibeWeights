"""Confirm a proposed wiring against every deterministic 4-state, 2-command rival."""
from dataclasses import dataclass
from functools import lru_cache

import numpy as np

from . import align11cl as cl, core11cg as cg


@lru_cache(maxsize=1)
def catalogue():
    # Exactly 65,536 x 112 bytes of answer data, immutable across assessments.
    states = np.arange(65536, dtype=np.uint32)
    tables = ((states[:, None] >> (2*np.arange(8))) & 3).astype(np.uint8).reshape(-1, 4, 2)
    outcomes = np.empty((len(tables), len(cl.QUERIES)), dtype=np.uint8)
    for i, question in enumerate(cl.QUERIES):
        outcomes[:, i] = cl.endpoints(tables, *question)
    return np.frombuffer(outcomes.tobytes(), np.uint8).reshape(outcomes.shape)


@dataclass(frozen=True)
class Assessment:
    status: str
    transcript: tuple
    kernel: bytes | None


class Auditor:
    """A proposal can shorten the search, but can never count as an observation."""
    def __init__(self, kernel, source, expected):
        self.kernel, self.source, self.expected = bytes(kernel), source, expected
        core = cl.read_kernel(self.kernel, source, expected)
        self.library = cl.conjugates(cl.observe_steps(core))
        self.predictions = cl.prepare(self.library)

    def evaluate(self, query, budget=8):
        if type(budget) is not int or budget not in range(1, len(cl.QUERIES)+1):
            raise ValueError('invalid budget')
        initial = cl.calibrate(self.predictions, query, budget=min(4, budget))
        log = [(i, v) for i, v, _ in initial.log]
        if initial.choice is None:
            return Assessment('no unique proposal', tuple(log), None)
        proposed = self.predictions[initial.choice]
        remaining = catalogue()
        for i, value in log:
            remaining = remaining[remaining[:, i] == value]
        while len(remaining) > 1 and len(log) < budget:
            counts = (remaining == proposed).sum(axis=0)
            i = int(counts.argmin())
            if counts[i] == len(remaining):
                break
            value = query(*cl.QUERIES[i])
            if type(value) is not int or value not in range(4):
                raise ValueError('invalid challenge response')
            log.append((i, value))
            if value != proposed[i]:
                return Assessment('counterexample', tuple(log), None)
            remaining = remaining[remaining[:, i] == value]
        if len(remaining) != 1:
            return Assessment('unresolved alternatives', tuple(log), None)
        packet = cl.transplant(self.kernel, self.source, self.expected, initial.log)
        adopted = cl.observe_steps(cg._read(packet, cg.KERNEL, cg.CORE, self.source))
        if not np.array_equal(adopted, self.library[initial.choice]):
            raise ValueError('incorrectly wired kernel')
        return Assessment('isolated', tuple(log), packet)
