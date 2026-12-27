"""Lose the first reply after teacher commit, resume, then verify offline."""
import argparse
from contextlib import closing
from hashlib import sha256
from pathlib import Path
import sqlite3
from uuid import uuid4

import choice11ed as ed
from vibeweights.durable11ej import Durable


def study(out, stage):
    data = ed.du.material()
    offers = tuple(f.tokens for f, _, _ in data)
    school = ed.ActionSchool(offers, ed.du.MARGIN)
    log, actual = ed.teach_run(data, school, offers, 0, 'value', True)
    idx = tuple(log)[6]
    session = out/'session.ej'
    ledger = out/'teacher.ej'
    if stage == 'save':
        with session.open('x') as f:
            f.write(uuid4().hex)
        with closing(sqlite3.connect(ledger)) as db:
            db.execute('CREATE TABLE replies(key TEXT PRIMARY KEY, i INTEGER UNIQUE, y INTEGER, calls INTEGER)')

    def load(create=False):
        return Durable(out/'job.ej', 11, offers, 'value', log, idx, actual[idx],
                       session=session.read_text(), create=create, margin=ed.du.MARGIN)

    job = load(stage == 'save')

    def teach(key, i):
        if stage == 'replay' or i != job.pending or i in log:
            raise ArithmeticError('unexpected teacher call')
        with closing(sqlite3.connect(ledger)) as db, db:
            db.execute('BEGIN IMMEDIATE')
            row = db.execute('SELECT i,y FROM replies WHERE key=?', (key,)).fetchone()
            if row:
                if row[0] != i:
                    raise ArithmeticError('key reused for another question')
                db.execute('UPDATE replies SET calls=calls+1 WHERE key=?', (key,))
                return row[1]
            y = ed.ORDERS.index(tuple(ed.np.argsort(ed.target(*data[i]))))
            db.execute('INSERT INTO replies VALUES(?,?,?,1)', (key, i, y))
        if stage == 'save':
            raise TimeoutError('reply lost after commit')
        return y

    if stage == 'save':
        try:
            job.advance(teach)
        except TimeoutError:
            saved = load()
            if saved.used == 1 and saved.pending == job.pending:
                return
        raise ArithmeticError('missing outstanding charge')
    if stage == 'run' and (job.used != 1 or job.pending is None):
        raise ArithmeticError('missing restart boundary')
    head = job.advance(teach)
    clean, _ = ed.teach_run(data, school, offers, 0, 'value', False)
    missing = [i for i in clean if i not in log]
    with closing(sqlite3.connect(ledger.resolve().as_uri()+'?mode=ro', uri=True)) as db:
        rows = db.execute('SELECT i,y,calls FROM replies ORDER BY rowid').fetchall()
    if (head is None or head.pack() != ed.fit(data, clean).pack() or job.path != tuple(clean)
            or job.used != len(missing)
            or rows != [(i, clean[i], 2 if n == 0 else 1) for n, i in enumerate(missing)]):
        raise ArithmeticError('divergent repairs or duplicate effect')
    return dict(schema='vw-ej-1', seed=0, policy='value', charged=job.used,
                calls=sum(r[2] for r in rows), effects=len(rows), path=list(job.path),
                head=sha256(head.pack()).hexdigest())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('save', 'run', 'replay'))
    parser.add_argument('--out', required=True, type=Path)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    report = study(args.out, args.stage)
    if report is not None:
        ed.du.lab.emit(args.out/'durable.json', report, args.stage == 'replay')
