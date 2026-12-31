"""Reproduce the complete KK selection before adding disjoint KS schools."""
from collections import Counter
from pathlib import Path

import numpy as np

if __package__:
    from . import schools11kk as kk
else:
    import schools11kk as kk


INVENTORY = Path(__file__).resolve().parents[1]/'docs/evidence/pt11/lease11kk/kk.json'
KK = 'a7ef708b1babc078d0c78ac18e001a000adff5b3ebf86bf758a04edc107db433'
OWN = (0, 1, 3, 4, 7, 10, 15, 18)
FOREIGN = (2, 5, 6, 9, 17, 20, 25, 26)


def _select(candidates, limits, blocked, authors, threads):
    groups = {k: [] for k in limits}
    excluded = Counter()
    for label, author, thread, text in candidates:
        if len(groups[label]) == limits[label]:
            excluded['full'] += 1
            continue
        if author in authors or thread in threads:
            excluded['source'] += 1
            continue
        terms = kk.jo.tokens(text)
        if not terms:
            excluded['empty'] += 1
            continue
        row = kk.jo.encode(terms).astype('<i2')
        if kk.old.fingerprint(row) in blocked.rows:
            excluded['exact'] += 1
            continue
        if blocked.near(terms):
            excluded['similar'] += 1
            continue
        blocked.add(terms, row)
        authors.add(author)
        threads.add(thread)
        groups[label].append(row)
    missing = {k: limits[k]-len(v) for k, v in groups.items() if len(v) != limits[k]}
    if missing:
        raise ValueError(f'insufficient examples by label: {missing}')
    return groups, dict(excluded)


def _blocks(groups, labels, schools, size):
    ordered = np.asarray([groups[k] for k in labels], dtype='<i2')
    rows = ordered.reshape(len(labels), schools, size, 2048)
    return rows.transpose(1, 0, 2, 3).copy()


def build(original_directory):
    raw = INVENTORY.read_bytes()
    if kk.jo.digest(raw) != KK:
        raise ValueError('unexpected KK inventory')
    blocked = kk.Exclusion()
    for text in kk.previous(original_directory):
        terms = kk.jo.tokens(text)
        if terms:
            blocked.add(terms, kk.jo.encode(terms))
    previous = len(blocked.rows)
    authors, threads = set(), set()
    # Freeze one ordered snapshot. All candidates, including KK acceptances
    # and quota exclusions, re-enter the second pass at their original place.
    candidates = list(kk.comments(original_directory))
    past, reasons = _select(candidates, dict.fromkeys(kk.LABELS, 368), blocked, authors, threads)
    panels = _blocks(past, kk.LABELS, 8, 46)
    replay = dict(schema='vw-pools-1', published=0, files=kk.FILES, labels=list(kk.LABELS),
                  previous=previous, authors=len(authors), threads=len(threads), excluded=reasons,
                  train=kk.jo.digest(panels[:, :, :36].tobytes()),
                  exam=kk.jo.digest(panels[:, :, 36:].tobytes()))
    if kk.jo.wire(replay) + b'\n' != raw:
        raise ValueError('KK exclusions, inventory or tensors differ')
    del past, panels

    limits = dict.fromkeys(OWN, 576) | dict.fromkeys(FOREIGN, 160)
    fresh, reasons = _select(candidates, limits, blocked, authors, threads)
    if (len(authors) != 11776 or len(threads) != 11776 or len(blocked.rows) != previous+11776):
        raise ValueError('KS overlap with KK or earlier inputs')
    own = _blocks(fresh, OWN, 16, 36)
    foreign = _blocks(fresh, FOREIGN, 16, 10)
    manifest = dict(kk=KK, own=kk.jo.digest(own.tobytes()), foreign=kk.jo.digest(foreign.tobytes()),
                    authors=len(authors), threads=len(threads), excluded=reasons)
    return manifest, own, foreign
