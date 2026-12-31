"""Rebuild KY from the nine originals. Only historical verifiers and NumPy are used."""
from base64 import b64encode
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import runpy
import struct
import sys

import numpy as np


ARCHIVE = Path(__file__).resolve().parents[1] / 'lease11kk'
KS = runpy.run_path(str(ARCHIVE / 'verify_ks.py'))
KR, wire = KS['KR'], KS['wire']
KS_HASH = '9bbc9d54d0923b28b3db46d15eadb7b48610d0cd092a27ddb9b014447430f737'
MODES = ('all', 'half', 'none')


def pinned(name, digest):
    raw = (ARCHIVE / name).read_bytes()
    if sha256(raw).hexdigest() != digest:
        raise ValueError(f'KY requires the frozen {name}')
    return json.loads(raw)


def reserve(folder):
    registry, candidates = KS['restore'](KS['KK']['inputs'](folder))
    previous = KS['reserve'](registry, candidates)[0]
    if wire(previous) != wire(pinned('ks.json', KS_HASH)['data']):
        raise ValueError('KY prior KS exclusions differ')

    local = (0, 1, 2, 3, 4, 7, 10, 15)
    slots = [j for j, label in enumerate(KS['KK']['LABELS']) if label in local]
    others = [j for j in range(16) if j not in slots]
    quotas = {j: 432 if j in slots else 72 for j in range(16)}
    rows, dropped = registry.select(candidates, quotas)
    if len(registry.authors) != 15808 or len(registry.threads) != 15808:
        raise ValueError('KY author or thread coverage mismatch')

    def blocks(indices, n):
        # Split each label in scan order, then bring the family axis first.
        by_label = np.asarray([rows[j] for j in indices], dtype='<i2')
        return by_label.reshape(8, 9, n, 2048).swapaxes(0, 1).copy()

    own, foreign = blocks(slots, 48), blocks(others, 8)
    data = dict(kk=KS['KK_HASH'], own=sha256(own.tobytes()).hexdigest(),
                foreign=sha256(foreign.tobytes()).hexdigest(), excluded=dropped,
                authors=len(registry.authors), threads=len(registry.threads))
    return data, own.astype(np.int64), foreign.astype(np.int64)


def identity(bank):
    """The JV key covers the sealed anonymous JO packet, including its newline."""
    if bank.shape != (8, 2048) or bank.dtype.kind != 'i' or abs(bank.astype(float)).max() > 32768:
        raise ValueError('KY invalid JV bank')
    if np.any(abs(np.linalg.norm(bank, axis=1) - 32768) > np.sqrt(2048)/2):
        raise ValueError('KY invalid JV norm')
    rows = sorted(row.tobytes() for row in bank.astype('<i4'))
    packet = struct.pack('<4sII', b'JO01', 8, 2048) + b''.join(rows)
    inner = dict(data=b64encode(packet).decode('ascii'), format='jv-source-v1',
                 features='jo-ascii-word4-trigram1-crc32-2048-l2-1024-v1')
    envelope = dict(inner, sha256=sha256(wire(inner)).hexdigest())
    return sha256(wire(envelope) + b'\n').hexdigest()


def observe(model, local, bank, test):
    # Apply the same content ordering independently, including ambiguous matches.
    bank = np.stack([np.frombuffer(raw, '<i4') for raw in
                     sorted(row.tobytes() for row in bank.astype('<i4'))]).astype(np.int64)
    samples, own, _ = local
    heads = {'own': own}
    for name, head, slots, _ in KR['KL']['variants'](model, local, bank):
        heads[name] = head
        links = slots.tolist()
    for name, head, _ in KR['KQ']['controls'](own, bank):
        heads[name] = head
    heads.update(KR['projection'](samples, own, bank)[0])
    x = KR['features'](own, bank, samples.shape[1], links)
    ordered = [heads[name] for name in KR['METHODS']]
    # Score all 16 positions with integer dot products, retaining who changed.
    answers = (np.stack(ordered) @ test.T).argmax(axis=1)
    right = answers == np.arange(16)//2
    fixes = (right & ~right[0]).sum(axis=1)
    harms = (~right & right[0]).sum(axis=1)
    record = dict(heads=[KR['stamp'](h) for h in ordered], own=int(right[0].sum()),
                  effects=np.column_stack((fixes, harms)).tolist())
    return dict(x=x), record, right


def choices(full, age, effects):
    """Axes within one family: school, lesson, bank, method, repair/harm."""
    result = []
    for s in range(4):
        # Read only completed schools. Each contributes four equally weighted lessons.
        prior = effects[:s].sum(axis=(0, 1))
        delta = (prior - age[:s].sum(axis=(0, 1))) / (4 + 4*s)
        pure = np.broadcast_to(prior / (4*s), age[s].shape) if s else age[s]
        expected = np.stack((full[s] + delta, age[s] + delta,
                             full[s] + delta[[1, 2, 0]], pure, full[s], age[s]), axis=2)
        repair, harm = np.maximum(0, expected).transpose(4, 0, 1, 2, 3)
        fixed = np.broadcast_to(np.arange(8), (4, 3, 8))
        selections = []
        for price in (1, 4):
            scores = np.round(repair - price*harm, 9)
            selections.extend((scores.argmax(axis=-1), fixed))
        result.append(np.concatenate(selections, axis=-1))
    return np.stack(result)


def overlap(right, picks):
    """Compare changed positions across three offers, separately for each choice."""
    local = right[0, 0]
    if not np.all(right[:, 0] == local):
        raise ValueError('KY local correctness differs across banks')
    selected = right[np.arange(3)[:, None], picks]
    multiplicity = (selected != local).sum(axis=0)
    return [[int(np.count_nonzero(row[subset] == n))
             for subset in (~local, local) for n in (1, 2, 3)] for row in multiplicity]


def evaluate(own, foreign, history):
    model = KR['KL']['frozen_model']()
    rows, groups, seen = [], [], set()
    for f, (local_data, other) in enumerate(zip(own, foreign, strict=True)):
        perm = Random(f'ky-{f}').sample(range(8), 8)
        native = KR['KQ']['fit'](local_data[:, :8])[perm]
        alien = KR['KQ']['fit'](other)[perm]
        banks = (native, np.vstack([native[:4], alien[4:]]), alien)
        keys = [identity(bank) for bank in banks]
        if len(set(keys)) != 3 or seen.intersection(keys):
            raise ValueError('KY repeated donor identity')
        seen.update(keys)

        queries, family, hits = [], [], []
        for s, stream in enumerate(np.split(local_data[:, 8:], 4, axis=1)):
            for t, n in enumerate((2, 4, 6, 8)):
                local = KR['KL']['KD']['local_model'](stream[:, :n])
                exam = stream[:, n:n+2].reshape(16, 2048)
                for mode, key, bank in zip(MODES, keys, banks, strict=True):
                    query, record, right = observe(model, local, bank, exam)
                    queries.append(query)
                    family.append(dict(f=f, s=s, t=t, mode=mode, key=key, peers=s, **record))
                    hits.append(right)

        shape = (4, 4, 3, 8, 2)
        forecasts = [KR['predict'](history, queries, k).reshape(shape) for k in (7, 1)]
        effects = np.array([r['effects'] for r in family]).reshape(shape)
        picks = choices(*forecasts, effects)
        for row, selected in zip(family, picks.reshape(-1, 28), strict=True):
            rows.append(dict(row, picks=selected.tolist()))
        positions = np.array(hits).reshape(4, 4, 3, 8, 16)
        for s, t in np.ndindex(4, 4):
            groups.append(dict(f=f, s=s, t=t, counts=overlap(positions[s, t], picks[s, t])))
    if len(seen) != 27 or len(rows) != 432 or len(groups) != 144:
        raise ValueError('KY incomplete families')
    return rows, groups


def expected(folder):
    prior = pinned('kr.json', KS['KR_HASH'])
    data, own, foreign = reserve(folder)
    rows, groups = evaluate(own, foreign, prior['rows'])
    return dict(schema='vw-peers-1', published=0, kr=KS['KR_HASH'], data=data,
                rows=rows, overlap=groups)


def verify(raw, result):
    if raw != wire(result) + b'\n':
        raise ValueError('KY source, chronology, choice, head, effects or overlap mismatch')


if __name__ == '__main__':
    if len(sys.argv) != 3:
        raise SystemExit('usage: verify_ky.py ORIGINAL_DIRECTORY RECORD')
    verify(Path(sys.argv[2]).read_bytes(), expected(sys.argv[1]))
    print('PT11KY OK: 9 original files, 27 banks, 36 schools, 2304 questions, 3456 heads')
