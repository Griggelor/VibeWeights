"""Alternate correction, reversal and restoration with two hard process exits."""
import argparse
from collections import Counter
from contextlib import closing
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

import choice11ed as ed
from vibeweights.durable11en import RevisionJob, sign


# Public fixtures for a local simulation only.
KEYS = {'anna': b'a'*32, 'ben': b'b'*32}


def plan(seed):
    data = ed.du.material()
    offers = tuple(f.tokens for f, _, _ in data)
    school = ed.ActionSchool(offers, ed.du.MARGIN)
    bad, _ = ed.teach_run(data, school, offers, seed, 'value', True)
    return data, offers, bad


def open_job(path, seed, offers, bad, *, cls=RevisionJob, **kwargs):
    return cls(path, 40, offers, 'value', bad, session=f'en-{seed}',
               teachers=KEYS, margin=ed.du.MARGIN, **kwargs)


def reply(request, label):
    return request, label, sign(KEYS[request[1]], request, label)


class CrashDuringCommit(RevisionJob):
    def _open(self):
        db = super()._open()
        db.create_function('crash', 0, lambda: os._exit(47))
        db.execute('CREATE TEMP TRIGGER fail AFTER INSERT ON receipts '
                   'BEGIN SELECT crash(); END')
        return db


def child(path, seed, mode):
    data, offers, bad = plan(seed)
    job = open_job(path, seed, offers, bad,
                   cls=CrashDuringCommit if mode == 'during' else RevisionJob)
    req = job.request()
    label = ed.ORDERS.index(tuple(ed.np.argsort(ed.target(*data[req[-1]]))))
    if job.submit(*reply(req, label)) and mode == 'after':
        os._exit(48)
    raise ArithmeticError('fault missed')


def study(path, seed):
    data, offers, bad = plan(seed)
    clean, _ = ed.teach_run(data, ed.ActionSchool(offers, ed.du.MARGIN),
                            offers, seed, 'value', False)
    idx = tuple(bad)[6]

    def load(**kwargs):
        return open_job(path, seed, offers, bad, **kwargs)

    job = load(create=True)
    records = []
    previous = bad
    first = None
    for rev, control in enumerate((clean, bad, clean), 1):
        before = job.used
        correction = reply(job.request(idx), control[idx])
        if not job.submit(*correction):
            raise ArithmeticError('missing revision')
        job = load()
        if rev == 1:
            first = correction
            req = job.request()
            for mode, code in [('during', 47), ('after', 48)]:
                run = subprocess.run([sys.executable, Path(__file__).resolve(), '--worker',
                                      mode, '--path', path, '--seed', str(seed)], timeout=60)
                job = load()
                if run.returncode != code or job.used != (1 if mode == 'during' else 2):
                    raise ArithmeticError('non-atomic booking')
                if mode == 'during' and job.request() != req:
                    raise ArithmeticError('lost pending question')
            if job.submit(*reply(req, control[req[-1]])):
                raise ArithmeticError('duplicate booking after lost acknowledgement')
        if rev == 3:
            try:
                job.submit(*first)
            except ValueError:
                pass
            else:
                raise ArithmeticError('revived first correction')
        while job.result() is None:
            req = job.request()
            i = req[-1]
            label = ed.ORDERS.index(tuple(ed.np.argsort(ed.target(*data[i]))))
            if i in previous or not job.submit(*reply(req, label)):
                raise ArithmeticError('unexpected question')
            job = load()
        expected = ed.fit(data, control).pack()
        new = len(control.keys() - previous.keys())
        if (job.result().pack() != expected or job.path != tuple(control)
                or job.used - before != new + 1 or job.revision != rev):
            raise ArithmeticError('repair differs from independent control')
        records.append(dict(revision=rev, new_answers=new, corrections=1,
                            reused=len(control)-new-1, path=list(job.path),
                            head=sha256(expected).hexdigest()))
        previous = control
    with closing(job._open()) as db:
        teachers = Counter(json.loads(r)[1] for r, in db.execute('SELECT request FROM receipts'))
    return dict(seed=seed, revisions=records, accepted=job.used, teachers=teachers,
                full_reteach=3*len(clean), exits=[47, 48], duplicate_acknowledgements=1,
                rejected_old_corrections=1)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--worker', choices=['during', 'after'])
    parser.add_argument('--seed', type=int)
    parser.add_argument('--path', type=Path)
    args = parser.parse_args()
    if args.worker:
        child(args.path, args.seed, args.worker)
    else:
        with tempfile.TemporaryDirectory() as temp:
            reports = [study(Path(temp)/str(s), s) for s in range(3)]
        print(json.dumps(reports, sort_keys=True))
