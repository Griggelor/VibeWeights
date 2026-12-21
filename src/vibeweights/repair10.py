"""Verified offline repair of a School journal after evidence is revoked.

The caller is the trusted host: it supplies complete original and corrected
lesson manifests, teacher checks, and live evidence tokens. Hashes detect
accidental corruption or stale inputs, not a malicious database writer.
"""
from contextlib import closing
from dataclasses import asdict, replace
import json
import os
from pathlib import Path
import sqlite3
import tempfile

from .school10 import School, digest, encode, require


def _content(proposal):
    value = asdict(proposal)
    del value['parent']
    return value


def repair(original, destination, *, settings, originals, corrected, affected,
           original_verify, verify, current_source, step, probability):
    """Fork before the first affected zero-based round and replay its suffix.

    ``affected`` maps round numbers to (original source, original proposal
    digest); this binds revocations to one ordinal and one exact branch.
    Both manifests cover every recorded round. Their parents are ignored only
    for corrected material, because replay creates new checkpoint stamps.
    The destination is published atomically and must not already exist.
    """
    original, destination = Path(original), Path(destination)
    require(original.resolve() != destination.resolve(), 'destination is original')
    require(not destination.exists(), 'destination exists')
    require(type(affected) is dict and affected, 'no affected rounds')
    require(all(type(i) is int and i >= 0 for i in affected), 'invalid affected round')
    require(len(originals) == len(corrected) and max(affected) < len(originals),
            'invalid manifest length')
    # Read a consistent snapshot without creating or changing the source DB.
    uri = original.resolve().as_uri() + '?mode=ro'
    db = sqlite3.connect(uri, uri=True)
    try:
        db.execute('BEGIN')
        rows = db.execute('SELECT n,parent,payload,model,stamp FROM lessons10 ORDER BY n').fetchall()
        head = db.execute('SELECT singleton,stamp FROM head10').fetchall()
        origin = digest([settings['course'], settings['subjects'], settings['initial'],
                         settings['strategy'], settings['seed'], settings['budget'], settings['limit']])
        require(len(rows) == len(originals) + 1 and len(rows) <= settings['limit'] + 1,
                'wrong branch length')
        previous, spent = origin, 0
        for i, (n, parent, payload, state, stamp) in enumerate(rows):
            require(n == i and parent == previous and stamp == digest([n, parent, payload, state]),
                    'invalid school history or changed course')
            event = json.loads(payload)
            json.loads(state)
            if i == 0:
                require(payload == encode({'spent': 0}) and state == encode(settings['initial']),
                        'invalid course origin')
            else:
                p = originals[i-1]
                require(p.round == i-1 and p.parent == parent, 'wrong original ordinal or parent')
                p.validate(settings['subjects'], original_verify)
                require(event['proposal'] == digest(asdict(p)) and event['source'] == p.source and
                        event['blocks'] == [b.source for b in p.menu+p.probes],
                        'original manifest mismatch')
                spent += 2*event['cost']['updates'] + event['cost']['forwards']
                require(event['spent'] == spent <= settings['budget'], 'invalid expenditure')
            previous = stamp
        require(head == [(1, previous)], 'missing journal tail')
        for n, (old, new) in enumerate(zip(originals, corrected, strict=True)):
            require(new.round == n, 'wrong corrected ordinal')
            new.validate(settings['subjects'], verify)
            changed = _content(old) != _content(new)
            require(changed == (n in affected), 'undeclared or unchanged correction')
            if n in affected:
                require(affected[n] == (old.source, digest(asdict(old))), 'wrong revoked evidence')
        first = min(affected)
        # A fresh evidence source must vouch for the entire corrected course.
        for n, p in enumerate(corrected):
            require(current_source(n) == p.source, 'stale corrected evidence')
        require(destination.parent.is_dir(), 'destination directory missing')
        fd, tmp = tempfile.mkstemp(prefix='.repair10-', suffix='.sqlite', dir=destination.parent)
        os.close(fd)
        try:
            with closing(sqlite3.connect(tmp)) as out, out:
                out.execute('CREATE TABLE lessons10(n INTEGER PRIMARY KEY,parent TEXT NOT NULL,payload TEXT NOT NULL,model TEXT NOT NULL,stamp TEXT NOT NULL)')
                out.execute('CREATE TABLE head10(singleton INTEGER PRIMARY KEY CHECK(singleton=1),stamp TEXT NOT NULL)')
                out.executemany('INSERT INTO lessons10 VALUES(?,?,?,?,?)', rows[:first+1])
                out.execute('INSERT INTO head10 VALUES(1,?)', (rows[first][4],))
            with School(tmp, **settings) as school:
                school.history()
                for n in range(first, len(corrected)):
                    p = replace(corrected[n], parent=school.snapshot()[1])
                    school.confirm(p, current_source=lambda n=n: current_source(n),
                                   authorized=digest(asdict(p)), verify=verify,
                                   step=step, probability=probability)
                events = school.history()
                snapshot = school.snapshot()
                for n, p in enumerate(corrected):
                    require(current_source(n) == p.source, 'stale corrected evidence')
            # Hard link is an atomic no-clobber publication in the same directory.
            os.link(tmp, destination)
            return {'first': first, 'replayed': len(corrected)-first,
                    'saved': first, 'snapshot': snapshot, 'events': events}
        finally:
            if os.path.exists(tmp):
                os.unlink(tmp)
    finally:
        db.close()
