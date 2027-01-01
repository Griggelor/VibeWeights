"""Synthetic LP storage controls. Run with PYTHONPATH=src OPENBLAS_NUM_THREADS=1.

Measure a warm in-memory read, update and write. The replay control reconstructs
an equally usable Student from all lessons and the original non-local impulse.
Peaks are additional traced allocations, excluding existing inputs and native
workspaces invisible to tracemalloc. No disk I/O, prediction or teacher fitting
is timed. All four representations contain sensitive statistics or examples.
"""
from io import BytesIO
import json
import os
import platform
from time import perf_counter_ns
import tracemalloc

import numpy as np

from vibeweights import compact11lp as lp, prior11lg as lg


def stream(width, sparse):
    rng = np.random.default_rng(11016 + width)
    x = rng.integers(1, 1025, size=(6, 26, width), dtype=np.int16)
    bank = rng.integers(-32768, 32769, size=(6, width), dtype=np.int32)
    if sparse:
        x[rng.random(x.shape) > 0.015] = 0
        x[:, :, -1] = 0
        x[np.arange(6), :, np.arange(6)] = 1024
        bank[rng.random(bank.shape) > 0.03] = 0
        bank[:, -1] = -32768
    term = lg.impulse(x[:, :6], bank, np.arange(6))
    return x, np.stack((np.zeros_like(term), term), axis=1)


def _compressed(student):
    fields = dict(factor=student.factor, signed=student.signed)
    buf = BytesIO()
    np.savez_compressed(buf, meta=lg.le.bind(student.count, student.energy, **fields), **fields)
    return buf.getvalue()


def _archive(x, prior):
    buf = BytesIO()
    np.savez_compressed(buf, lessons=x, impulses=prior[:, 1:])
    return buf.getvalue()


def _replay(raw, lesson):
    with np.load(BytesIO(raw), allow_pickle=False) as data:
        x = np.concatenate((data['lessons'], lesson), axis=1)
        impulses = data['impulses']
    prior = np.concatenate((np.zeros_like(impulses[:, :1]), impulses), axis=1)
    state = lg.Student.start(x[:, :6], prior)
    for n in range(6, x.shape[1], 2):
        state = state.advance(x[:, n:n+2])
    return state, _archive(x, prior)


def _update(name, raw, lesson):
    if name == 'replay':
        return _replay(raw, lesson)
    reader, writer = {
        'lg': (lg.Student.load, lg.Student.dump),
        'deflate': (lg.Student.load, _compressed),
        'lp': (lp.load, lp.dump),
    }[name]
    student = reader(raw).advance(lesson)
    return student, writer(student)


def measure(x, prior, repeats=3):
    state = lg.Student.start(x[:, :6], prior)
    packets = dict(lg=state.dump(), deflate=_compressed(state), lp=lp.dump(state),
                   replay=_archive(x[:, :6], prior))
    rows = []
    for n in range(6, 27, 2):
        local = state.factor.any(axis=0)
        union = local | state.signed.any(axis=(1, 2))
        compact = lp.load(packets['lp'])
        if (compact.dump() != state.dump() or compact.heads().tobytes() != state.heads().tobytes()
                or compact.withdraw().dump() != state.withdraw().dump()):
            raise ArithmeticError('LP restart or withdrawal mismatch')
        row = dict(examples=state.count, rank=int(np.linalg.matrix_rank(state.factor)),
                   rows=len(state.factor), local=int(local.sum()), union=int(union.sum()),
                   bytes={name: len(raw) for name, raw in packets.items()})
        rows.append(row)
        if n == 26:
            break
        lesson = x[:, n:n+2]
        state = state.advance(lesson)
        row['peak_bytes'], row['update_us'] = {}, {}
        # Rotate the order of the four paths between steps.
        names = list(packets)
        start = len(rows) % len(names)
        for name in names[start:] + names[:start]:
            raw = packets[name]
            warm, packet = _update(name, raw, lesson)
            if warm.dump() != state.dump():
                raise ArithmeticError(f'{name} update mismatch')
            samples = []
            for _ in range(repeats):
                begin = perf_counter_ns()
                _update(name, raw, lesson)
                samples.append((perf_counter_ns() - begin) / 1000)
            row['update_us'][name] = samples
            tracemalloc.start()
            try:
                _update(name, raw, lesson)
                row['peak_bytes'][name] = tracemalloc.get_traced_memory()[1]
            finally:
                tracemalloc.stop()
            packets[name] = packet
    return rows


def summary(rows):
    result = {}
    for name in rows[0]['bytes']:
        samples = [v for r in rows[:-1] for v in r['update_us'][name]]
        result[name] = dict(max_packet=max(r['bytes'][name] for r in rows),
                            max_peak=max(r['peak_bytes'][name] for r in rows[:-1]),
                            min_median_max_us=[min(samples), float(np.median(samples)), max(samples)])
    return result


if __name__ == '__main__':
    report = dict(python=platform.python_version(), numpy=np.__version__, machine=platform.machine(),
                  openblas_threads=os.getenv('OPENBLAS_NUM_THREADS'), cases={})
    for key, width, sparse in [('sparse', 2048, True), ('dense', 2048, False), ('narrow', 61, False)]:
        rows = measure(*stream(width, sparse))
        report['cases'][key] = dict(width=width, rows=rows, summary=summary(rows))
    print(json.dumps(report, allow_nan=False))
