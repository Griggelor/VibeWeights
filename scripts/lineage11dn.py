"""Cross-check role teaching and verb bindings with declared observation roots."""
import argparse
from hashlib import sha256
from pathlib import Path

import curriculum11dg as teaching
from assign11dc import fit
from clarify11dh import SCOPE
from matching11df import emit
from plan11dh import arm
from scenes11df import scenes, truth
from vibeweights.corroborate11dn import Ledger
from vibeweights.curriculum11dg import Curriculum
from vibeweights.tensor11cn import parse_json


ARCHIVE = Path(__file__).resolve().parents[1]/'docs/evidence/pt11/matching11df'
ROOTS = {'teacher': ('lecture', 'account'), 'copy': ('account', 'transcript'),
         'witness': ('direct',)}


def prior(name):
    data = (ARCHIVE/(name+'.json')).read_bytes()
    if sha256(data).hexdigest() != parse_json((ARCHIVE/'index.json').read_bytes())[name+'.json']['replay']:
        raise ArithmeticError('prior digest mismatch')
    return parse_json(data)


def persist(root, ledger, name, replay):
    blob = ledger.pack()
    pin = sha256(blob).hexdigest()
    path = root/(name+'.json')
    if not replay:
        with path.open('xb') as f:
            f.write(blob)
    saved = Ledger.load(path, pin)
    if saved != ledger:
        raise ArithmeticError('lost history')
    return saved, pin


def roles(root, replay):
    expected = prior('curriculum')
    base = Curriculum(teaching.lab.lessons())
    material = teaching.material()
    pool = tuple(material)
    q1 = base.ask(pool)
    q2 = base.revise(q1, material[q1], pool).ask(pool)
    if [pool.index(q) for q in (q1, q2)] != expected['questions']:
        raise ArithmeticError('teaching changed')
    original = base.model.pack()
    previous = teaching.readings(base.model, teaching.lab.holdout)

    def evaluate(state):
        return dict(**teaching.compare(state.model, previous),
                    pin=sha256(state.model.pack()).hexdigest())

    # Host binds each event to its report, name inventory and confirmed verb.
    # This experiment changes actor direction only.
    def key(q):
        return 'role.'+sha256(repr((q.text, q.names, material[q][1])).encode()).hexdigest()

    def labels(q):
        a, verb, b = material[q]
        # Independent simulated report in a known form, read by the frozen parent.
        direct = base.model.discover(f'{a} {verb} {b}', q.names)
        if direct is None or direct[1] != verb:
            raise ArithmeticError('no independent interpretation')
        return a == q.names[0], direct[0] == q.names[0]

    def rebuild(book):
        if book.scope != SCOPE:
            raise ValueError('scope mismatch')
        child = base
        for q in (q1, q2):
            vote = book.resolve(key(q))
            if vote is not None:
                a, b = q.names if vote else q.names[::-1]
                child = child.revise(q, (a, material[q][1], b), pool)
        return evaluate(child)

    a, verb, b = material[q1]
    result = dict(parent=evaluate(base), unguarded=evaluate(base.revise(q1, (b, verb, a), pool)))
    teacher, witness = labels(q1)
    current = Ledger(SCOPE, ROOTS).tell(SCOPE, 'teacher', key(q1), not teacher, 1)
    result['shared'] = rebuild(current.tell(SCOPE, 'copy', key(q1), not teacher, 1))
    result['false_lineage'] = rebuild(current.tell(SCOPE, 'witness', key(q1), not witness, 1))
    conflict = current.tell(SCOPE, 'witness', key(q1), witness, 1)
    result['conflict'] = rebuild(conflict)
    corrected = conflict.tell(SCOPE, 'teacher', key(q1), teacher, 2)
    result['corrected'] = rebuild(corrected)
    left, right = labels(q2)
    later = corrected.tell(SCOPE, 'teacher', key(q2), left, 1).tell(SCOPE, 'witness', key(q2), right, 1)
    result['both'] = rebuild(later)
    removed = later.withdraw(SCOPE, 'teacher', key(q1), 3)
    saved, pin = persist(root, removed, 'role-history', replay)
    result['withdrawn'] = rebuild(saved)
    try:
        saved.tell(SCOPE, 'teacher', key(q1), teacher, 2)
    except ValueError:
        pass
    else:
        raise ArithmeticError('stale lesson accepted')
    result['restored'] = rebuild(saved.tell(SCOPE, 'teacher', key(q1), teacher, 4))
    mapping = dict(parent='base', unguarded='false0', shared='base', conflict='base',
                   false_lineage='false0', corrected='one', both='chosen', withdrawn='only1',
                   restored='chosen')
    for k, name in mapping.items():
        if result[k] != dict(**expected['roles'][name], pin=expected['pins'][name]):
            raise ArithmeticError('role or revision drift '+k)
    if base.model.pack() != original:
        raise ArithmeticError('parent changed')
    return dict(results=result, history=pin, questions=expected['questions'])


def bindings(root, replay):
    original = prior('invariant')
    pairs = tuple(tuple(row) for row in original['selected'])
    _, cases, gold = zip(*scenes())
    counts = fit()
    if len(set(pairs)) != 16:
        raise ArithmeticError('unexpected question budget')

    def key(pair):
        return 'verb.'+'.'.join(pair)

    class Answers:
        def __init__(self, ledger):
            self.ledger = ledger
            self.scope = ledger.scope

        def resolve(self, pair):
            return self.ledger.resolve(key(pair))

    def measure(book):
        return arm(cases, gold, counts, Answers(book), pairs)

    def responses(speaker, flip_a, flip_b):
        book = Ledger(SCOPE, ROOTS)
        for pair in pairs:
            verdict = truth(pair)
            book = book.tell(SCOPE, 'teacher', key(pair), verdict ^ flip_a, 1)
            book = book.tell(SCOPE, speaker, key(pair), verdict ^ flip_b, 1)
        return book

    independent = responses('witness', False, False)
    shared = responses('copy', True, True)
    conflict = responses('witness', True, False)
    false = responses('witness', True, True)
    result = {k: measure(b) for k, b in dict(independent=independent, shared=shared,
                                               conflict=conflict, false_lineage=false).items()}
    revised = conflict
    for pair in pairs:
        revised = revised.tell(SCOPE, 'teacher', key(pair), truth(pair), 2)
    result['corrected'] = measure(revised)
    held, pin = persist(root, revised, 'binding-history', replay)
    for pair in pairs:
        held = held.withdraw(SCOPE, 'teacher', key(pair), 3)
    result['withdrawn'] = measure(held)
    for k in ('independent', 'corrected', 'shared', 'conflict', 'withdrawn', 'false_lineage'):
        target = 'native' if k in ('independent', 'corrected') else 'empty'
        expected = original['both_wrong'] if k == 'false_lineage' else original['results'][target]
        if result[k] != expected:
            raise ArithmeticError('unexpected outcome '+k)
    return dict(results=result, history=pin, answers_per_arm=2*len(pairs))


def run(root, replay):
    if not replay:
        root.mkdir(exist_ok=False)
    report = dict(roles=roles(root, replay), bindings=bindings(root, replay))
    emit(root/'lineage.json', report, replay)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', required=True, type=Path)
    parser.add_argument('--replay', action='store_true')
    args = parser.parse_args()
    run(args.out, args.replay)
