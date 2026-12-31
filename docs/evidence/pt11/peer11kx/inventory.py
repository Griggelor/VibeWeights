"""Count only. Replay both archived selections before opening a third pool."""
from collections import Counter
import json
from pathlib import Path
import sys

import pools11ks as ks

kk = ks.kk
ARCHIVE = Path(__file__).resolve().parents[1] / 'lease11kk'


def restore(directory):
    blocked, authors, threads = kk.Exclusion(), set(), set()
    for example in kk.previous(directory):
        words = kk.jo.tokens(example)
        if words:
            blocked.add(words, kk.jo.encode(words))
    previous = len(blocked.rows)
    candidates = list(kk.comments(directory))
    data, reasons = ks._select(candidates, dict.fromkeys(kk.LABELS, 368), blocked, authors, threads)
    panels = ks._blocks(data, kk.LABELS, 8, 46)
    past = dict(schema='vw-pools-1', published=0, files=kk.FILES, labels=list(kk.LABELS),
                previous=previous, authors=len(authors), threads=len(threads), excluded=reasons,
                train=kk.jo.digest(panels[:, :, :36].tobytes()),
                exam=kk.jo.digest(panels[:, :, 36:].tobytes()))
    if kk.jo.digest(kk.jo.wire(past)+b'\n') != ks.KK:
        raise ValueError('KK mismatch')
    limits = dict.fromkeys(ks.OWN, 576) | dict.fromkeys(ks.FOREIGN, 160)
    data, reasons = ks._select(candidates, limits, blocked, authors, threads)
    manifest = dict(kk=ks.KK, authors=len(authors), threads=len(threads), excluded=reasons,
                    own=kk.jo.digest(ks._blocks(data, ks.OWN, 16, 36).tobytes()),
                    foreign=kk.jo.digest(ks._blocks(data, ks.FOREIGN, 16, 10).tobytes()))
    if (manifest != json.loads((ARCHIVE/'ks.json').read_bytes())['data']
            or len(blocked.rows) != previous+11776):
        raise ValueError('KS mismatch')
    return candidates, blocked, authors, threads


def available(directory):
    candidates, blocked, authors, threads = restore(directory)
    counts = Counter()
    for label, author, thread, text in candidates:
        if author in authors or thread in threads:
            continue
        words = kk.jo.tokens(text)
        if not words:
            continue
        row = kk.jo.encode(words).astype('<i2')
        if kk.old.fingerprint(row) in blocked.rows or blocked.near(words):
            continue
        blocked.add(words, row)
        authors.add(author)
        threads.add(thread)
        counts[label] += 1
    return {k: counts[k] for k in kk.LABELS}


if __name__ == '__main__':
    print('ELIGIBLE', available(sys.argv[1]))
