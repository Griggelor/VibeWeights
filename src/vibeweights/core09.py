"""PT09: interventions on disposable copies and revision-bound evidence archives.

This is a trusted-host experiment, not an attribution method for neural weights.
Archives are inert snapshots: they cannot write to or revive a ledger.
"""
import json
import sqlite3
import zlib

from .knowledge import KnowledgeLedger, integer
from .revision08 import RevisionBook, address, check


def _json(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=False).encode('utf-8')


def _snapshot(book, tick):
    with book._at(tick):
        live, _ = book._heads(tick)
        records = []
        for rid, data in live.items():
            record = book.ledger.read(rid, book.access)
            records.append({'id': rid, 'parents': list(record.parents), 'data': data})
    return records


def _answers(book, tick, queries):
    projection = book.project(tick)
    return {label: projection.answer(world, path, key)
            for label, _, world, path, key in queries}


def measure_evidence_impact(book, evidence_id, queries, *, tick):
    """Withdraw one atomic head on a copy, then restore an untouched backup.

    Queries are pre-registered (label, group, world, tuple-of-relations, key).
    Counts are observed answer changes, not claims about unqueried paths.
    The original ledger and its clock are not modified. Predicted effects are
    the transitive descendants of the withdrawn head among queried answers.
    """
    check(book.classroom is None, 'classroom intervention not supported')
    integer(evidence_id)
    integer(tick, 0)
    check(type(queries) is tuple and len(queries) > 0, 'queries required')
    labels = set()
    for q in queries:
        check(type(q) is tuple and len(q) == 5, 'invalid query')
        label, group, world, path, key = q
        check(type(label) is str and label and label not in labels, 'invalid query label')
        check(group in ('dependent', 'independent', 'rare'), 'invalid query group')
        address(world, path, key)
        labels.add(label)
    check(not book.db.in_transaction, 'idle ledger required')
    pristine = sqlite3.connect(':memory:')
    db = sqlite3.connect(':memory:')
    restored_db = sqlite3.connect(':memory:')
    try:
        book.db.backup(pristine)
        pristine.backup(db)
        ledger = KnowledgeLedger.on_connection(db)
        copy = RevisionBook(ledger, book.access.expert)
        initial = _snapshot(copy, tick)
        target = next((r for r in initial if r['id'] == evidence_id), None)
        check(target is not None and not target['parents'], 'live atomic evidence required')
        baseline = _answers(copy, tick, queries)
        # Compute predictions before the intervention from graph topology alone.
        affected = {evidence_id}
        for row in initial:
            if any(parent in affected for parent in row['parents']):
                affected.add(row['id'])
        owners = {address(r['data']['world'], tuple(r['data']['path']), r['data']['key']):
                  r['id'] for r in initial}
        predicted = {label: owners.get(address(world, path, key)) in affected
                     for label, _, world, path, key in queries}
        copy.withdraw(evidence_id, tick=tick)
        absent = _answers(copy, tick, queries)
        # This is a real backup restore, not reversal of the withdrawal.
        pristine.backup(restored_db)
        restored_book = RevisionBook(KnowledgeLedger.on_connection(restored_db), book.access.expert)
        restored = _answers(restored_book, tick, queries)
        by_group = {}
        for group in ('dependent', 'independent', 'rare'):
            members = [q[0] for q in queries if q[1] == group]
            by_group[group] = {'queries': len(members),
                               'predicted': sum(predicted[k] for k in members),
                               'changed': sum(baseline[k] != absent[k] for k in members),
                               'restored': sum(baseline[k] == restored[k] for k in members),
                               'prediction_errors': sum(predicted[k] != (baseline[k] != absent[k])
                                                        for k in members)}
        return {'evidence_id': evidence_id, 'groups': by_group,
                'answers': {k: {'baseline': baseline[k], 'removed': absent[k],
                                'restored': restored[k], 'predicted_change': predicted[k]}
                            for k in baseline}}
    finally:
        db.close()
        pristine.close()
        restored_db.close()


def _raw(book, tick):
    raw = _json({'format': 'pt09-evidence-1', 'scope': book.scope,
                 'tick': tick, 'records': _snapshot(book, tick)})
    check(len(raw) <= 16 * 1024 * 1024, 'archive too large')
    return raw


def compact_evidence(book, *, tick):
    """Return a lossless, deterministic compressed snapshot of live evidence paths."""
    return zlib.compress(_raw(book, tick), level=9)


def _decode(archive):
    check(type(archive) is bytes, 'archive bytes required')
    try:
        decoder = zlib.decompressobj()
        raw = decoder.decompress(archive, 16 * 1024 * 1024 + 1)
        check(len(raw) <= 16 * 1024 * 1024 and decoder.eof and
              not decoder.unused_data and not decoder.unconsumed_tail, 'invalid archive stream')
        obj = json.loads(raw)
        check(type(obj) is dict and obj.get('format') == 'pt09-evidence-1' and
              type(obj.get('scope')) is str and type(obj.get('records')) is list,
              'invalid archive')
        integer(obj.get('tick'), 0)
        seen = set()
        for row in obj['records']:
            check(type(row) is dict and set(row) == {'id', 'parents', 'data'} and
                  type(row['parents']) is list and type(row['data']) is dict,
                  'invalid archive record')
            integer(row['id'])
            check(row['id'] not in seen and all(type(p) is int and p in seen
                                                for p in row['parents']), 'invalid archive graph')
            seen.add(row['id'])
        return obj
    except (ValueError, TypeError, KeyError, zlib.error, UnicodeError) as exc:
        from .abi import ContractError
        raise ContractError('invalid archive') from exc


def revalidate_compact(book, archive, *, tick):
    """Match every archived record to a currently live, identical revision.

    Never restores anything. Parent closure is checked against both the archive
    and live revision; an expired, withdrawn, changed or absent record is stale.
    """
    obj = _decode(archive)
    integer(tick, 0)
    check(obj['scope'] == book.scope and tick >= obj['tick'], 'archive scope or time mismatch')
    current = {row['id']: row for row in _snapshot(book, tick)}
    valid, stale = [], []
    valid_ids = set()
    for row in obj['records']:
        if current.get(row['id']) == row and all(p in valid_ids for p in row['parents']):
            valid.append(row)
            valid_ids.add(row['id'])
        else:
            stale.append(row['id'])
    return {'records': valid, 'stale': stale}


def compare_compaction(book, *, tick):
    """Measure UTF-8 bytes and lost records; naive baseline keeps first half."""
    raw = _raw(book, tick)
    obj = json.loads(raw)
    compact = zlib.compress(raw, 9)
    count = len(obj['records'])
    truncated = dict(obj, records=obj['records'][:count // 2])
    naive = _json(truncated)
    check(zlib.decompress(compact) == raw, 'archive round trip failed')
    def metrics(blob, records):
        atomic = [r for r in records if not r['parents']]
        return {'bytes': len(blob), 'records': len(records),
                'atomic': len(atomic),
                'witnesses': sum(len(r['data']['evidence']) for r in atomic)}

    full = metrics(raw, obj['records'])
    packed = metrics(compact, obj['records'])
    cut = metrics(naive, truncated['records'])
    for result in (full, packed, cut):
        result['lost'] = count - result['records']
        result['lost_witnesses'] = full['witnesses'] - result['witnesses']
    return {'original': full, 'compact': packed, 'naive': cut}
