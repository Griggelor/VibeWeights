"""Small deterministic transfer panel. No world name is supplied to EQ."""
import argparse
from collections import Counter
from dataclasses import replace
import json
from pathlib import Path

from vibeweights.demand11eo import Workshop
from vibeweights.discovery11eq import Experience, confirm, propose
from vibeweights.experts11el import Council
from vibeweights.inquiry11ek import Inquiry
from vibeweights.triad11du import parse
from vibeweights.world11eh import School

SCOPE = 'discovery'
CUE = 'calm'
TERMS = ('assistant', 'manager')
TOPICS = (('ofen', 'ton', 'brennschale'), ('wind', 'rad', 'generatorwelle'),
          ('ofen', 'erz', 'schmelztiegel'), ('wind', 'eis', 'gletscherzunge'))
ARMS = ('baseline', 'sentence', 'short', 'long', 'counter')


def initial(reverse=False):
    inquiry = Inquiry((('ofen warm', 'bakery'), ('ofen voll', 'bakery'),
                       ('wind stark', 'sailing'), ('wind frisch', 'sailing')), (),
                      confirm=True)
    start = Workshop.empty(School(SCOPE, inquiry.router, TERMS, (CUE,),
                                  ('alpha', 'beta', 'delta', 'gamma')))
    for w in inquiry.router.labels:
        start = start.revise(start.pin, SCOPE, w, 'alpha', CUE, 1, TERMS[int(reverse)])
    return start


def lesson(topic, reverse, arm):
    old, short, long = topic
    known, new = TERMS[::(-1 if reverse else 1)]
    first = f'{old} heute {short} {long}'
    second = f'heute {short} {long} bereit'
    # Select from public texts alone, without seeing the topic inventory.
    common = sorted(set(first.split()) & set(second.split()), key=lambda w: (len(w), w))
    focus = {'short': common[0], 'long': common[-1]}.get(arm)
    learn = [Experience(first, CUE, new, 'alpha', focus),
             Experience(second, CUE, new, 'beta', focus),
             Experience('probe vertagt', CUE, None, 'alpha')]
    if arm == 'counter':
        # The same known context without the technical words reverses the answer.
        learn.append(Experience(f'{old} heute', CUE, known, 'beta'))
    checks = [Experience(f'{short} gelagert', CUE, new, 'gamma'),
              Experience(f'{long} bewegt', CUE, new, 'delta'),
              Experience(f'{old} geprueft', CUE, known, 'gamma'),
              Experience(f'{old} probe vertagt', CUE, None, 'delta')]
    return ([] if arm == 'baseline' else learn), checks


def exam(topic, reverse):
    old, short, long = topic
    known, new = TERMS[::(-1 if reverse else 1)]
    return dict(new=[(f'{short} draussen', new), (f'{long} dort', new),
                     (f'{short} jetzt {long}', new), (f'{long} {old} {short} fertig', new)],
                retained=[('ofen brot', known), ('wind segel', known)],
                denied=[('vertagt probe', None), (f'probe {short} vertagt morgen', None),
                        (f'vertagt {old} probe draussen', None)],
                unknown=[('lager heute', None), ('wind ofen', None), (f'kein {short}', None)],
                substitution=[(f'{old} pruefung verschoben', None)])


def run(host=None):
    parent = None
    if host is not None:
        import coverage11ef4 as cover
        parent = cover.ef.recipient(host).model
    frames = []
    for a, b in (TERMS, TERMS[::-1]):
        prefix = f'With Greta as the {a} and Jonah as the {b} '
        for tail in ('the calm salutes Selma', 'Selma comforts the calm'):
            frames.append((parse(prefix + tail, ('Greta', 'Jonah', 'Selma')), a, tail))
    rows = []
    for reverse in (False, True):
        base = initial(reverse)
        raw = base.council.pack()
        for topic in TOPICS:
            for arm in ARMS:
                learn, checks = lesson(topic, reverse, arm)
                proposal = propose(base, SCOPE, learn)
                if proposal.status != 'pending':
                    checks = []
                branch = confirm(proposal, SCOPE, checks)
                # Round-trip the learned router and actual heads before evaluation.
                active = branch.active
                restored = Workshop(Council.unpack(active.council.pack(), active.pin))
                branch = replace(branch, active=restored)
                if branch.rollback().council.pack() != raw:
                    raise ArithmeticError('parent changed')
                scores = {}
                for group, panel in exam(topic, reverse).items():
                    counts = Counter(right=0, wrong=0, missing=0, abstained=0, calls=0)
                    for text, gold in panel:
                        result = branch.ask(SCOPE, text, CUE)
                        counts['calls'] += result.calls
                        counts['abstained' if result.answer is None and gold is None
                               else 'missing' if result.answer is None
                               else 'right' if result.answer == gold else 'wrong'] += 1
                        if parent is not None:
                            for frame, first, tail in frames:
                                event = branch.infer(parent, SCOPE, text, frame)
                                name = 'Greta' if result.answer == first else 'Jonah'
                                expected = ((name, 'salutes', 'Selma') if tail.startswith('the')
                                            else ('Selma', 'comforts', name))
                                if (event.answer != (expected if result.answer else None)
                                        or event.expert != result.expert):
                                    raise ArithmeticError('event and lexical choice diverge')
                                counts['events'] += 1
                    scores[group] = counts
                rows.append(dict(topic=topic[1], reverse=reverse, arm=arm,
                                 status=branch.status, anchors=proposal.anchors,
                                 missed=proposal.missed, unresolved=proposal.open_count,
                                 lessons=len(learn), checks=len(checks) if proposal.status == 'pending' else 0,
                                 focused_letters=sum(len(r.focus or '') for r in learn),
                                 heads=len(restored.council.heads), pin=restored.pin, scores=scores))
    summary = {}
    for arm in ARMS:
        subset = [r for r in rows if r['arm'] == arm]
        combined = {k: Counter() for k in subset[0]['scores']}
        for row in subset:
            for group, counts in row['scores'].items():
                combined[group].update(counts)
        summary[arm] = dict(status=Counter(r['status'] for r in subset), scores=combined)
    return dict(schema='vw-eq-1', event_model=parent is not None, published=0,
                summary=summary, rows=rows)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--host', type=Path)
    args = parser.parse_args()
    print(json.dumps(run(args.host), sort_keys=True, separators=(',', ':'), allow_nan=False))
