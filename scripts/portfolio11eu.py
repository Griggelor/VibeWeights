"""Build independent receipts and exercise the joined portfolio after restart."""
import argparse
from collections import Counter
from dataclasses import replace
from hashlib import sha256
from itertools import permutations
import json
from pathlib import Path

from vibeweights.demand11eo import Workshop
from vibeweights.experts11el import Council
from vibeweights.portfolio11eu import assemble
from vibeweights.retention11eq3 import pack
from vibeweights.triad11du import parse
if __package__:
    from . import discover11eq as eq
else:
    import discover11eq as eq


PATTERNS = ('probe vertagt','auftrag storniert','schicht abgesagt','messung verschoben')


def encode(obj):
    return json.dumps(obj, sort_keys=True, separators=(',', ':')).encode()+b'\n'


def pin(raw):
    return sha256(raw).hexdigest()


def train(root):
    root.mkdir(exist_ok=False)
    manifest = []
    for reverse in (False, True):
        base = eq.initial(reverse)
        (root/base.pin).write_bytes(base.council.pack())
        members = []
        for topic, phrase in zip(eq.TOPICS, PATTERNS, strict=True):
            train, checks = eq.lesson(topic, reverse, 'counter')
            train[2] = replace(train[2], text=phrase)
            checks[-1] = replace(checks[-1], text=topic[0]+' '+phrase)
            raw = pack(base, train, checks)
            (root/pin(raw)).write_bytes(raw)
            members.append(pin(raw))
        manifest.append(dict(parent=base.pin, members=members))
    (root/'manifest.json').write_bytes(encode(manifest))


def audit(branch, reverse, included, reader=None):
    known, new = eq.TERMS[::(-1 if reverse else 1)]
    scores = Counter()
    def probe(group, text, target):
        result = branch.ask(eq.SCOPE, text, eq.CUE)
        if result.answer != target:
            raise ArithmeticError('joint answers diverged')
        scores[group] += 1
        if reader is not None:
            person = 'Greta' if target == eq.TERMS[0] else 'Jonah'
            for tail, gold in [('the calm salutes Selma', (person,'salutes','Selma')),
                               ('Selma comforts the calm', ('Selma','comforts',person))]:
                frame = parse('With Greta as the assistant and Jonah as the manager '+tail,
                              ('Greta','Jonah','Selma'))
                event = branch.infer(reader, eq.SCOPE, text, frame)
                if event.answer != (gold if target else None) or event.expert != result.expert:
                    raise ArithmeticError('joint event path diverged')
                scores['events'] += 1

    for world in ('ofen', 'wind'):
        probe('old', world+' morgens', known)
    for i, (old, short, long) in enumerate(eq.TOPICS):
        for text in (short+' leuchtet', 'vorne '+long, long+' nahe '+short):
            if i in included:
                probe('new', text, new)
            else:
                probe('absent', text, None)
        if i in included:
            probe('conflict', long+' neben '+old, None)
            probe('denied', PATTERNS[i]+' morgen '+short, None)
            probe('denied', old+' heute '+' '.join(reversed(PATTERNS[i].split())), None)
        else:
            probe('released', old+' heute '+PATTERNS[i], known)
    for a, b in permutations(sorted(included), 2):
        probe('mixed', eq.TOPICS[a][1]+' neben '+eq.TOPICS[b][2], None)
    probe('alien', 'unbekanntes gebiet', None)
    return scores


def evaluate(root, host):
    import coverage11ef4 as cover
    model = cover.ef.recipient(host).model
    raw = (root/'manifest.json').read_bytes()
    manifest = json.loads(raw)
    if len(manifest) != 2:
        raise ValueError('missing parent')
    reports = []
    for reverse, row in zip((False, True), manifest, strict=True):
        parent, members = row['parent'], row['members']
        for key in [parent, *members]:
            if len(key) != 64 or any(c not in 'abcdef0123456789' for c in key):
                raise ValueError('invalid member identifier')
        base = Workshop(Council.unpack((root/parent).read_bytes(), parent))
        blobs = [(root/key).read_bytes() for key in members]
        if len(blobs) != 4:
            raise ValueError('missing head')
        seen = {}
        def join(indices):
            ids = tuple(members[i] for i in indices)
            branch = assemble(base, tuple(blobs[i] for i in indices), ids[::-1])
            if len(branch.active.council.heads) != 2+len(indices):
                raise ArithmeticError('head count')
            state = (branch.active.pin, branch.denied)
            if seen.setdefault(frozenset(indices), state) != state or branch.rollback().pin != parent:
                raise ArithmeticError('order dependence')
            return branch
        all_ids = tuple(range(4))
        start = join(())
        if start.active.pin != parent:
            raise ArithmeticError('lost parent')
        prefixes = Counter()
        for order in permutations(all_ids):
            for size in range(1, 5):
                part = order[:size]
                prefixes.update(audit(join(part), reverse, part))
        final = join(all_ids)
        transfer = audit(final, reverse, all_ids, model)
        removed = Counter()
        for missing in all_ids:
            rest = tuple(i for i in all_ids if i != missing)
            removed.update(audit(join(rest), reverse, rest, model))
            join(rest+(missing,))
        reports.append(dict(reverse=reverse, parent=parent, active=final.active.pin,
                            final_bytes=len(final.active.council.pack()), evidence_bytes=sum(map(len, blobs)),
                            members=members, distinct_sets=len(seen), prefixes=prefixes,
                            final=transfer, removed=removed, orders=24, withdrawals=4))
    return dict(schema='vw-eu-1', published=0, manifest=pin(raw), reports=reports)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('stage', choices=('train','run','replay'))
    p.add_argument('--out', required=True, type=Path)
    p.add_argument('--host', type=Path)
    args = p.parse_args()
    if args.stage == 'train':
        train(args.out)
    else:
        raw = encode(evaluate(args.out, args.host))
        dest = args.out/'portfolio.json'
        if args.stage == 'run':
            with dest.open('xb') as f:
                f.write(raw)
        elif dest.read_bytes() != raw:
            raise ArithmeticError('changed evaluation')
        print(pin(raw))
