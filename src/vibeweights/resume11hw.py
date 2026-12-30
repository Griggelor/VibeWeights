"""One local SQLite publication per FT period. Only serialized data survive a restart."""
from contextlib import closing
from pathlib import Path
import sqlite3

from .assess11fa import pin


class StalePeriod(ValueError):
    """The requested period is already closed, out of order or past the end."""


def _open(path):
    # A missing journal must never silently become an empty course.
    return sqlite3.connect(Path(path).resolve().as_uri()+'?mode=rw',uri=True,timeout=5)


def _read(db,contract):
    heads = db.execute('SELECT course, intro, tip FROM head').fetchall()
    if len(heads)!=1 or heads[0][0]!=contract:
        raise ValueError('different FT course')
    _,intro,tip = heads[0]
    parent = pin(contract+b'\n'+intro)
    rows = []
    for t,previous,body in db.execute('SELECT t, previous, body FROM receipt ORDER BY t'):
        if t!=len(rows) or not 0<=t<6 or previous!=parent or type(body) is not bytes:
            raise ValueError('interrupted receipt chain')
        parent = pin(parent.encode()+body)
        rows.append(body)
    if parent!=tip:
        raise ValueError('unconfirmed FT receipts')
    return intro,tuple(rows),tip


def create(path,contract,intro):
    """Explicit, exclusive initialization. No overwrite on retry."""
    tip = pin(contract+b'\n'+intro)
    Path(path).touch(exist_ok=False)
    with closing(_open(path)) as db, db:
        db.execute('BEGIN IMMEDIATE')
        db.execute('CREATE TABLE head(course BLOB NOT NULL, intro BLOB NOT NULL, tip TEXT NOT NULL)')
        db.execute('CREATE TABLE receipt(t INTEGER PRIMARY KEY, previous TEXT NOT NULL, body BLOB NOT NULL)')
        db.execute('INSERT INTO head VALUES (?,?,?)',(contract,intro,tip))
        if _read(db,contract)!=(intro,(),tip):
            raise ArithmeticError('failed FT initialization')


def read(path,contract):
    with closing(_open(path)) as db, db:
        db.execute('BEGIN')
        return _read(db,contract)


def advance(path,contract,t,calculate,*,checkpoint=None):
    """Lock before reading and calculating. A stale request cannot consume a lesson."""
    with closing(_open(path)) as db, db:
        db.execute('BEGIN IMMEDIATE')
        intro,rows,tip = _read(db,contract)
        if type(t) is not int or t!=len(rows) or t>=6:
            raise StalePeriod('unexpected FT period')
        body = calculate(intro,rows)
        updated = pin(tip.encode()+body)
        inserted = db.execute('INSERT INTO receipt VALUES (?,?,?)',(t,tip,body))
        changed = db.execute('UPDATE head SET tip=? WHERE tip=?',(updated,tip))
        if (inserted.rowcount!=1 or changed.rowcount!=1
                or _read(db,contract)!=(intro,rows+(body,),updated)):
            raise ArithmeticError('failed FT publication')
        if checkpoint:
            checkpoint('before')
        db.commit()
        if checkpoint:
            checkpoint('after')
    return body
