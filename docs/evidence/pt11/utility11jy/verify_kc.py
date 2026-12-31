"""Recompute KC from the public input files, without importing learner modules."""
from base64 import b64encode
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import runpy
import struct
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
js = runpy.run_path(str(HERE.parent/'transfer11ji/verify_js.py'))
jo = js['jo']
wire = jo['wire']
FEATURES = 'jo-ascii-word4-trigram1-crc32-2048-l2-1024-v1'
LABELS = [f'class{k:03}' for k in range(77)]
# Parent, local school, A, B, changed slot, transition. A reinstatement is
# distinct from returning to the same effective model along another branch.
STAGES = [
    (None, 'L4', None, None, 'local', 'put'),
    (0, 'L4', 'A4', None, 'A', 'put'),
    (1, 'L4', 'A4', 'B10', 'B', 'put'),
    (2, 'L4', 'A10', 'B10', 'A', 'put'),
    (3, 'L4', 'A10', 'B1', 'B', 'put'),
    (4, 'L12', 'A10', 'B1', 'local', 'put'),
    (5, 'L12', 'A10', 'B10', 'B', 'restore'),
    (6, 'L12', None, 'B10', 'A', 'drop'),
    (7, 'L12', None, None, 'B', 'drop'),
    (6, 'L12', 'A10', None, 'B', 'drop'),
    (8, 'L12', 'A10', None, 'A', 'restore'),
    (10, 'L4', 'A10', None, 'local', 'restore'),
    (11, 'L4', None, None, 'A', 'drop'),
]


def digest(blob):
    return sha256(blob).hexdigest()


def pack(rows):
    return struct.pack('<4sII', b'JO01', 77, 2048) + rows.astype('<i4').tobytes()


def seal(tag, data):
    inner = dict(format=tag, features=FEATURES, data=data)
    return wire(dict(inner, sha256=digest(wire(inner)))) + b'\n'


def school(train, questions, seed):
    slots = [Random(f'kc-{seed}-{k}').sample(range(len(block)), 32)
             for k, block in enumerate(train)]
    x = np.stack([block[order] for block, order in zip(train, slots, strict=True)])
    matrix, content, payload, anonymous, packages = {}, {}, {}, {}, {}
    for key, start, stop in [('L4',20,24), ('L12',20,32), ('A4',0,4),
                             ('A10',0,10), ('B10',10,20), ('B1',10,11)]:
        # JV learns in example space here. The JO check solves in feature space.
        rows = jo['normalize'](jo['ridge'](x[:, start:stop]))
        payload[key] = b64encode(pack(rows)).decode()
        ordered = sorted(range(77), key=lambda k: rows[k].astype('<i4').tobytes())
        matrix[key] = rows if key.startswith('L') else rows[ordered]
        anonymous[key] = b64encode(pack(rows[ordered])).decode()
        package = seal('jv-source-v1', anonymous[key])
        content[key] = digest(package)
        if not key.startswith('L'):
            packages[key] = dict(key=content[key], size=len(package))

    steps, events, aligned = [], [], {}
    for parent, local, a, b, slot, op in STAGES:
        active = [k for k in (local, a, b) if k]
        table = {} if parent is None else steps[parent]['status'].copy()
        prior = table[slot]['token'] if slot in table else 'new'
        key = content.get(dict(local=local, A=a, B=b)[slot])
        order = digest(wire([LABELS, payload[local]])) if slot == 'local' else None
        event = [slot, prior, op, key, order]
        events.append(([] if parent is None else events[parent]) + [event])
        token = digest(wire(['kc-receiver-v1', LABELS, event]))
        table[slot] = dict(content=key, order=order, token=token)
        receiver = dict(names=LABELS, own=payload[local],
                        sources={content[k]:anonymous[k] for k in active[1:]})
        snapshot = digest(seal('jv-receiver-v1', receiver))
        size = len(seal('kc-receiver-v1', dict(receiver=receiver, events=events[-1])))
        weights = matrix[local].copy()
        for donor in active[1:]:
            if (local, donor) not in aligned:
                costs = jo['products'](matrix[local], matrix[donor])
                aligned[local, donor] = matrix[donor][js['optimum'](costs)]
            weights += aligned[local, donor]
        head = pack(weights)
        manifest = seal('jv-classes-v1', dict(head=digest(head), names=LABELS))
        predictions = jo['products'](questions, weights).argmax(axis=1).tolist()
        steps.append(dict(parent=parent, active=active, answers=predictions, snapshot=snapshot,
                          revision_bytes=size, status=table, head=digest(head),
                          deploy_bytes=len(head)+len(manifest)))
    return dict(seed=seed, split=digest(wire(slots)), packages=packages,
                rejected_copies=1, steps=steps)


def compare(raw, expected):
    data = json.loads(raw)
    if raw != wire(data)+b'\n':
        raise ValueError('noncanonical KC archive')
    for i, reference in enumerate(expected['schools']):
        if wire(reference) != wire(data['schools'][i]):
            for k, step in enumerate(reference['steps']):
                other = data['schools'][i]['steps'][k]
                for field in step:
                    if wire(step[field]) != wire(other[field]):
                        raise ValueError(f'KC mismatch: school {i}, step {k}, field {field}')
            raise ValueError(f'KC school {i} differs')
    if wire(expected)+b'\n' != raw:
        raise ValueError('unexpected archive contents')


def verify(folder, archive):
    raw = Path(archive).read_bytes()
    train, test = js['corpus'](folder)
    questions = np.concatenate([group[:16] for group in test])
    expected = dict(files=js['FILES'], schema='vw-banking-kc-1',
                    schools=[school(train, questions, seed) for seed in range(80000, 80004)])
    compare(raw, expected)
    for field in ('answers', 'active', 'status', 'head', 'revision_bytes', 'parent',
                  'snapshot', 'deploy_bytes', 'rejected_copies'):
        case = json.loads(raw)
        entry = case['schools'][1]
        step = entry['steps'][6]
        if field == 'rejected_copies':
            entry[field] = 0
        elif field == 'answers':
            step[field][2] = (step[field][2]+1) % 77
        elif field == 'deploy_bytes':
            step[field] += 1
        elif field == 'status':
            step[field]['B']['token'] = entry['steps'][2]['status']['B']['token']
        else:
            step[field] = entry['steps'][4][field]
        try:
            compare(wire(case)+b'\n', expected)
        except ValueError:
            continue
        raise ValueError(f'KC undetected mutation: {field}')
    print('KC: 4 schools, 52 states and 64064 decisions OK, 9 changes detected')


if __name__ == '__main__':
    if len(sys.argv) not in (2, 3):
        raise SystemExit('usage: verify_kc.py BANKING_DIRECTORY [ARCHIVE]')
    verify(sys.argv[1], sys.argv[2] if len(sys.argv) == 3 else HERE/'kc.json')
