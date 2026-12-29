"""PT11FD. Freeze four paid requests before an optional native W8 read."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import sys
from time import perf_counter

from vibeweights.advice11fd import CAP, PREFIX, MatchedInquiry, gate
from vibeweights.inquiry11ek import priorities
from vibeweights.world11eh import School, tokens
if __package__:
    from . import sparse11ey as ey
else:
    import sparse11ey as ey

ek = ey.ek
PANELS = ('ek', 'next', 'probe', 'fresh')
STARTS = 16
PAID = ('none', 'local')
NATIVE = ('subset', 'permuted', 'uniform', 'full', 'shuffled')


def digest(obj):
    return sha256(ek.packed(obj)).hexdigest()


def write(root, name, data):
    ek.save(root/(name+'.json'), data)
    ey._pin(root, name, ek.packed(data)+b'\n')


def read(root, name):
    raw = (root/(name+'.json')).read_bytes()
    ey._verify(root, name, raw)
    return json.loads(raw)


def absent(*paths):
    if any(p.exists() or p.is_symlink() for p in paths):
        raise ValueError('stage isolation failed')


def reply(teacher, q):
    if q.kind == 'scene':
        return teacher['scenes'][q.item]
    label = teacher['words'][q.item]
    return label == q.hypothesis if q.kind == 'counter' else label


def price(actor):
    return sum(r.sent for r in actor.log), sum(r.received for r in actor.log)


def prefix(pool, answer):
    actor = MatchedInquiry(**pool, confirm=True)
    for i in range(PREFIX):
        q = actor.next_question(remaining=ek.LIMITS['bits']-sum(price(actor)))
        if q is None:
            raise ValueError('incomplete prefix')
        actor.answer(q, answer(i, q))
    return actor


def prepare(root, panel, front):
    absent(front)
    root.mkdir()
    pool, teacher, exam = ey.lesson11ek.split(Path(__file__).parent, panel)
    actor = prefix(pool, lambda i, q: reply(teacher, q))
    write(root, 'public', dict(pool=pool, paid=[r.answer for r in actor.log]))
    write(root, 'teacher', teacher)
    write(root, 'exam', exam)


def inventory(public):
    pool, paid = public['pool'], public['paid']
    if len(paid) != PREFIX:
        raise ValueError('invalid prefix')
    actor = prefix(pool, lambda i, q: paid[i])
    plan = gate(actor, ek.LIMITS['bits']-sum(price(actor)))
    anchors = {w for w, _, n in actor.initial.weights if n >= 2}
    full = sorted(set(actor.words).union(*(tokens(s) for s, _ in actor.seed)))
    q = actor.next_question(remaining=ek.LIMITS['bits']-sum(price(actor)))
    allowed = sorted(k.item for k, _ in actor._options(None)
                     if q and k.kind == q.kind != 'scene')
    return dict(plan, public=digest(public), part=sorted(anchors | set(plan['local'])),
                full=full, allowed=allowed, sent=price(actor)[0], received=price(actor)[1])


def freeze(root, front):
    absent(front, root/'teacher.json', root/'exam.json')
    plan = inventory(read(root, 'public'))
    write(root, 'plan', plan)
    return bool(plan['threshold'])


def checked(root):
    public = read(root, 'public')
    plan = read(root, 'plan')
    if ek.packed(inventory(public)) != ek.packed(plan):
        raise ValueError('changed selection')
    return public, plan


def extract(root, front, mode, reader=None):
    absent(root/'teacher.json', root/'exam.json')
    public, plan = checked(root)
    if mode not in ('part', 'full'):
        raise ValueError('unknown read mode')
    if not plan['threshold']:
        return
    if reader is None:
        if __package__:
            from .slim11eg3 import extract as reader
        else:
            from slim11eg3 import extract as reader
    selected = tuple(plan[mode])
    matrix, trace = reader(front, selected)
    ey._check_trace(trace, selected)
    if (matrix.shape != (len(selected), 2048)
            or sha256(matrix.astype('<f8').tobytes()).hexdigest() != trace['inputs']):
        raise ValueError('invalid matrix')
    raw = priorities(public['pool']['seed'], selected, matrix)
    words = plan['local'] if mode == 'part' else plan['allowed']
    write(root, mode, dict(plan=digest(plan), trace=trace, scores={w:min(CAP, raw[w]) for w in words}))


def controls(root, plan, native):
    arms = dict(none={}, local=plan['local'])
    traces = {}
    if not native or not plan['threshold']:
        absent(root/'part.json', root/'full.json')
        return arms, traces
    for mode, name, shuffle in (('part','subset','permuted'), ('full','full','shuffled')):
        record = read(root, mode)
        trace, scores = record['trace'], record['scores']
        ey._check_trace(trace, tuple(plan[mode]))
        keys = sorted(plan['local'] if mode == 'part' else plan['allowed'])
        if (record['plan'] != digest(plan) or type(scores) is not dict or sorted(scores) != keys
                or any(type(v) is not int or not 0 <= v <= CAP for v in scores.values())
                or trace['hashed_bytes'] != 2584136912 or trace['tokenizer_bytes'] != 4827458):
            raise ValueError('inconsistent read')
        traces[mode] = trace
        order = keys.copy()
        Random(11051).shuffle(order)
        arms[name] = scores
        arms[shuffle] = {k:scores[j] for k, j in zip(keys, order, strict=True)}
        if mode == 'part':
            arms['uniform'] = dict.fromkeys(keys, round(sum(scores.values())/len(keys)))
    pieces = dict(zip(plan['full'], traces['full']['pieces'], strict=True))
    if (traces['part']['rows'] > traces['full']['rows']
            or traces['part']['pieces'] != [pieces[w] for w in plan['part']]):
        raise ValueError('inconsistent subset')
    return arms, traces


def teach(public, teacher, bonus, budget, start):
    pool = public['pool']
    offers = pool['offers'].copy()
    Random(start).shuffle(offers)
    actor = prefix(dict(pool, offers=offers), lambda i, q: public['paid'][i])
    hints = dict.fromkeys(actor.words, 0) | bonus
    fifth = None
    while budget == 'bits' or len(actor.log) < ek.LIMITS['calls']:
        left = ek.LIMITS['bits']-sum(price(actor)) if budget == 'bits' else None
        pivot = len(actor.log) == PREFIX
        q = actor.next_question(remaining=left, hints=hints if pivot else None)
        if q is None:
            break
        if pivot:
            fifth = digest([q.kind, q.item, q.hypothesis])
        actor.answer(q, reply(teacher, q))
    school = School('inquiry', actor.router, ek.TERMS, ek.CUES, ('local',))
    for j, world in enumerate(actor.router.labels):
        for i, cue in enumerate(ek.CUES):
            school = school.record('inquiry', world, 'local', cue, 1, ek.TERMS[(i+j) % len(ek.TERMS)])
    raw = ek.Council.from_school(school).pack()
    sent, received = price(actor)
    transcript = [(r.question.kind, r.question.item, r.question.hypothesis, r.answer) for r in actor.log]
    audit = dict(calls=len(actor.log), sent=sent, received=received, bits=sent+received,
                 fifth=fifth, model=sha256(raw).hexdigest(), transcript=digest(transcript))
    return raw, audit


def train(root, front, native):
    absent(front, root/'exam.json')
    public, plan = checked(root)
    hints, traces = controls(root, plan, native)
    teacher = read(root, 'teacher')
    pool = public['pool']
    prefix(pool, lambda i, q: verify_answer(public['paid'][i], reply(teacher, q)))
    rows = {}
    for budget in ek.LIMITS:
        rows[budget] = {}
        for arm in (*ek.BASIC, *ek.FOLLOW, *hints):
            results = []
            for start in range(STARTS):
                if arm in hints:
                    raw, audit = teach(public, teacher, hints[arm], budget, start)
                else:
                    raw, audit = ek.teach(**pool, reply=lambda q: reply(teacher, q),
                                          policy=arm, budget=budget, start=start)
                path = root/(audit['model']+'.el')
                if not path.exists():
                    with path.open('xb') as f:
                        f.write(raw)
                if path.read_bytes() != raw:
                    raise ArithmeticError('changed recipient')
                results.append(audit)
            rows[budget][arm] = results
    info = {k:plan[k] for k in ('failed','affected','gaps','sent','received')}
    thresholds = plan['threshold']
    info.update(selected=len(thresholds), plan=digest(plan), traces=traces,
                actionable=sum(hints['subset'][w] >= n for w,n in thresholds.items()) if traces else None)
    write(root, 'receipts', dict(rows=rows, donor=info))


def verify_answer(expected, actual):
    if ek.packed(expected) != ek.packed(actual):
        raise ValueError('changed paid answers')
    return expected


def assess(root, front):
    absent(front, *(root/(k+'.json') for k in ('public','teacher','plan','part','full','hint','pool')))
    read(root, 'receipts')
    read(root, 'exam')
    report = ek.evaluate(root, front)
    info = report['donor']
    traces = info.pop('traces')
    info['reads'] = {k:{a:b for a,b in t.items() if a != 'pieces'} for k,t in traces.items()}
    paired = PAID + (NATIVE if traces else ())
    result = dict(info=info, exam=report['exam'], budgets={})
    for budget, arms in report['budgets'].items():
        if set(arms) != {*ek.BASIC,*ek.FOLLOW,*paired} or any(len(a['runs']) != STARTS for a in arms.values()):
            raise ValueError('incomplete arms')
        reference = arms['none']['runs']
        for i in range(STARTS):
            costs = {(arms[k]['runs'][i]['sent'], arms[k]['runs'][i]['received'],
                      arms[k]['runs'][i]['calls']) for k in paired}
            sent, received, calls = next(iter(costs))
            if len(costs) != 1 or (sent+received if budget == 'bits' else calls) > ek.LIMITS[budget]:
                raise ArithmeticError('unequal or excessive tuition')
        summary = {}
        for k, a in arms.items():
            runs = a['runs']
            stats = {key:a['stats'][key] for key in ('right','wrong','false','old_missed',
                     'cost','low','high','sd','sent','received','calls','bits')}
            stats.update(models=len({r['model'] for r in runs}), pin=digest(runs))
            if k in paired:
                for key in ('fifth', 'model', 'transcript'):
                    stats[key+'_changed'] = sum(r[key] != ref[key] for r,ref in zip(runs, reference, strict=True))
            summary[k] = stats
        if traces:
            candidate = summary['subset']
            candidate['passes'] = (not any(candidate[k] for k in ('wrong','false','old_missed'))
                and all(candidate['cost'] < summary[k]['cost'] for k in (*PAID,'uniform','permuted'))
                and candidate['cost'] <= summary['full']['cost']
                and traces['part']['bytes_read'] < traces['full']['bytes_read'])
        result['budgets'][budget] = summary
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('split','plan','part','full','train','run'))
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--front', type=Path, required=True)
    parser.add_argument('--native', action='store_true')
    args = parser.parse_args()
    stage, front = args.stage, args.front
    if stage == 'split':
        args.out.mkdir()
    results = {}
    for panel in PANELS:
        root = args.out/panel
        start = perf_counter()
        if stage == 'split':
            prepare(root, panel, front)
        elif stage == 'plan':
            results[panel] = freeze(root, front)
        elif stage in ('part','full'):
            if not args.native:
                parser.error('explicit --native required for extraction')
            extract(root, front, stage)
        elif stage == 'train':
            train(root, front, args.native)
        else:
            results[panel] = assess(root, front)
        print('FDTIME', stage, panel, perf_counter()-start, file=sys.stderr, flush=True)
    if stage == 'plan' and any(results.values()):
        (args.out/'eligible').touch(exist_ok=False)
    if stage == 'run':
        passed = all(d['budgets']['bits'].get('subset', {}).get('passes', False) for d in results.values())
        print(ek.packed(dict(schema='vw-fd-1', published=0, limits=ek.LIMITS, starts=STARTS,
                             passes=passed, panels=results)).decode())


if __name__ == '__main__':
    main()
