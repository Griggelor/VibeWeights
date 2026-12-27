"""Audit an embedding-only import against EG, including the complete recipient trace."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from time import perf_counter

from vibeweights.alias11ef import Lexicon
from vibeweights.budget11eg import teach
from vibeweights.inquiry11ef3 import Review, propose
from vibeweights.mutual11ef2 import Links
from vibeweights.tensor11cn import parse_json

import measure11eg as eg


EXPECTED = '5ed28afabfb8d26d19af91f64f1237e37289896a14af6c297e781a5908f9f349'


def prepare(root, front):
    from slim11eg3 import extract
    start = perf_counter()
    books = eg.vocab()
    words = tuple(sorted(x for terms, cues in books.values() for x in terms+cues))
    matrix, trace = extract(front, words)
    eg.timing('sparse_native', start)
    start = perf_counter()
    result = {}
    for name, (terms, cues) in books.items():
        subset = matrix[[words.index(w) for w in sorted(terms+cues)]]
        plan = propose((Lexicon.from_vectors(terms, cues, subset),), 16)
        raw = plan.offers.pack()
        with (root/(name+'.slim')).open('xb') as f:
            f.write(raw)
        result[name] = dict(pin=sha256(raw).hexdigest(), order=plan.order,
                            inputs=sha256(subset.astype('<f8', copy=False).tobytes()).hexdigest())
    with (root/'import.eg3').open('x') as out:
        json.dump(dict(trace=trace, plans=result), out, sort_keys=True, allow_nan=False)
    eg.timing('sparse_plans', start)


def train(root, front):
    if front.exists():
        raise ValueError('remove source before teaching')
    data = parse_json((root/'import.eg3').read_bytes())
    for name, (terms, cues) in eg.vocab().items():
        info = data['plans'][name]
        plan = Review(Links.load(root/(name+'.slim'), info['pin']), tuple(info['order']))
        if (plan.offers.terms, plan.offers.cues) != (terms, cues):
            raise ValueError('changed vocabulary')
        lesson = teach(plan, eg.votes(name, terms, cues), 15)
        raw = lesson.unit.pack()
        with (root/(name+'.student')).open('xb') as f:
            f.write(raw)
        info['student'] = sha256(raw).hexdigest()
        info['calls'] = lesson.questions
        (root/(name+'.slim')).unlink()
    with (root/'trained.eg3').open('x') as out:
        json.dump(data, out, sort_keys=True, allow_nan=False)
    (root/'import.eg3').unlink()


def study(root, front):
    if front.exists() or (root/'import.eg3').exists() or list(root.glob('*.slim')):
        raise ValueError('source or questions present')
    import people11eg
    import objects11eg
    import places11eg
    groups = dict(people=people11eg, objects=objects11eg, places=places11eg)
    raw = (eg.HERE.parent/'docs/evidence/pt11/transfer11eg/budget.json').read_bytes()
    if sha256(raw).hexdigest() != EXPECTED:
        raise ValueError('reference mismatch')
    reference = parse_json(raw)
    data = parse_json((root/'trained.eg3').read_bytes())
    base, counts = eg.ef.recipient(root), eg.du.counts(root)
    results = {}
    for name, group in groups.items():
        info, ref = data['plans'][name], reference['groups'][name]
        unit = Links.load(root/(name+'.student'), info['student'])
        words = eg.score(unit, group)
        host = eg.full_host(base, counts, unit, group)
        expected = ref['arms']['bits']['inputs']
        if (info['inputs'] != ref['trace']['inputs'] or info['calls'] != 15
                or words != expected[7:10] or host != expected[10] or len(unit.pack()) != expected[6]):
            raise ArithmeticError('input or decision drift')
        results[name] = dict(inputs=info['inputs'], pin=info['student'], size=len(unit.pack()),
                             links=len(unit.pairs), words=words, host=host)
    return dict(schema='vw-eg3-1', trace=data['trace'], results=results, reference=EXPECTED,
                donor_removed=True, published=0, invocations=3*304*12)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('extract', 'teach', 'run', 'replay'))
    parser.add_argument('--out', required=True, type=Path)
    parser.add_argument('--front', required=True, type=Path)
    args = parser.parse_args()
    if args.stage == 'extract':
        prepare(args.out, args.front)
    elif args.stage == 'teach':
        train(args.out, args.front)
    else:
        eg.du.lab.emit(args.out/'inputs.json', study(args.out, args.front), args.stage == 'replay')
