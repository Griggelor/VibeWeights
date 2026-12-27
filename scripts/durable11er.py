"""Reproduce the offline ER course with two known panels and hard process exits."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

from ask11ek import CUES, TERMS
from grow11eo import meanings
from lesson11ek import split
from vibeweights.demand11eo import Workshop
from vibeweights.durable11er import Course, sign
from vibeweights.inquiry11ek import Inquiry
from vibeweights.world11eh import School


HERE = Path(__file__).resolve()
KEYS = {'anna': b'a'*32, 'ben': b'b'*32}  # Public simulation only.


def course(root, pool, cls=Course):
    return cls(root/'authority.db', root/'local', session='demo', scope='demand',
               terms=TERMS, cues=CUES, teachers=KEYS, budget=20, **pool)


def answer(q, teacher, roles):
    if q.kind == 'role':
        return roles[q.item, q.hypothesis]
    y = teacher['scenes' if q.kind == 'scene' else 'words'][q.item]
    return y == q.hypothesis if q.kind == 'counter' else y


def reply(q, teacher, roles):
    y = answer(q, teacher, roles)
    return q, y, sign(KEYS[q.teacher], q, y)


def reference(pool, teacher, roles):
    d = Inquiry(**pool, confirm=True)
    for _ in range(6):
        q = d.next_question()
        d.answer(q, answer(q, teacher, roles))
    tasks = [(s, k) for s in pool['offers'] for k in CUES]
    w = Workshop.empty(School('demand', d.router, TERMS, CUES, tuple(KEYS)))
    for i in range(4):
        w, need, _ = w.lesson('demand', tasks, tuple(KEYS)[i%2], i+1, lambda a, b: roles[a, b])
        if need is None:
            raise ArithmeticError('incomplete control')
    return d.log, w.council


def check(snapshot, control, exam, roles):
    log, council = control
    got = snapshot.council
    if (got.school.router != council.school.router or got.heads != council.heads
            or tuple(r for _, r in snapshot.dialogue) != log or snapshot.pending):
        raise ArithmeticError('restart differs from uninterrupted tuition')
    correct = missing = calls = 0
    for context, label, _ in exam['reserve']:
        for cue in CUES:
            expected = roles.get((label, cue))
            pair = [expected, next(t for t in TERMS if t != expected)] if expected else TERMS[:2]
            result = got.ask('demand', context, cue, *pair)
            calls += result.calls
            if result != council.ask('demand', context, cue, *pair):
                raise ArithmeticError('changed serving path')
            if result.answer is None:
                missing += 1
            elif result.answer != expected:
                raise ArithmeticError('wrong serving result')
            else:
                correct += 1
    if not correct:
        raise ArithmeticError('inactive control')
    return dict(correct=correct, abstained=missing, calls=calls)


class Crash(Course):
    def _cache(self, state, events):
        result = super()._cache(state, events)
        if state.revision == self.target:
            os._exit(47)  # Candidate cache visible, authoritative transaction not committed.
        return result


def transition(c, op, before, teacher, roles):
    r = before.revision
    if op in ('ek', 'eo'):
        return c.reserve(r, 'anna', op)
    if op == 'redirect':
        return c.redirect(r, 'ben')
    if op == 'replace':
        return c.replace_source(r, 'ben', 2)
    if op == 'submit':
        return c.submit(*reply(before.pending, teacher, roles))
    raise ValueError('unknown transition')


def worker(root, panel, op, when):
    pool, teacher, _ = split(HERE.parent, panel)
    before = course(root, pool).read()
    roles = meanings(before.council.school.router.labels, 298)
    c = course(root, pool, Crash if when == 'during' else Course)
    c.target = before.revision+1
    transition(c, op, before, teacher, roles)
    if when == 'after':
        os._exit(48)
    if when != 'normal':
        raise ArithmeticError('missed interruption')


def child(root, panel, op, when, code):
    p = subprocess.run([sys.executable, HERE, root, panel, op, when], timeout=30)
    if p.returncode != code:
        raise ArithmeticError('unexpected worker exit')


def fault_trial(root):
    pool, teacher, _ = split(HERE.parent)
    c = course(root, pool)
    c.create()
    count = 0
    roles = meanings(c.read().council.school.router.labels, 298)
    for op in ('ek', 'redirect', 'submit', 'eo', 'submit', 'replace'):
        if op == 'eo':
            for _ in range(5):
                q = c.reserve(c.read().revision, 'anna', 'ek')
                c.submit(*reply(q, teacher, roles))
        before = c.read()
        child(root, 'ek', op, 'during', 47)
        restored = c.read()
        if not restored.repaired or c.read() != before:
            raise ArithmeticError('lost previous revision')
        child(root, 'ek', op, 'after', 48)
        after = c.read()
        if after.revision != before.revision+1 or after.used != before.used+int(op == 'submit'):
            raise ArithmeticError('incorrect recovery')
        if op == 'submit' and c.submit(*reply(before.pending, teacher, roles)):
            raise ArithmeticError('duplicate charge')
        if op == 'redirect' and after.pending.teacher != 'ben':
            raise ArithmeticError('lost reassignment')
        if op == 'replace' and (after.dialogue or not after.council.heads):
            raise ArithmeticError('lost independent role or revived dialogue')
        count += 2
    return count


def study(root, panel):
    pool, teacher, exam = split(HERE.parent, panel)
    c = course(root, pool)
    roles = meanings(c.create().council.school.router.labels, 298)
    control = reference(pool, teacher, roles)
    for i in range(10):
        q = c.reserve(2*i, tuple(KEYS)[i%2], 'ek' if i < 6 else 'eo')
        if i == 1:
            shutil.copytree(root/'local', root/'old')
            child(root, panel, 'submit', 'normal', 0)
        elif not c.submit(*reply(q, teacher, roles)):
            raise ArithmeticError('missing charge')
    original = c.read()
    served = check(original, control, exam, roles)
    kept = c.replace_source(original.revision, 'ben', 2)
    shutil.rmtree(root/'local')
    shutil.copytree(root/'old', root/'local')
    if not c.read().repaired or c.read() != kept:
        raise ArithmeticError('local rollback accepted')
    for kind, n in [('ek', 6-len(kept.dialogue)), ('eo', 4-len(kept.council.school.history))]:
        for _ in range(n):
            q = c.reserve(c.read().revision, 'ben', kind)
            c.submit(*reply(q, teacher, roles))
    final = c.read()
    if check(final, control, exam, roles) != served or original.used != 10 or final.used != 17:
        raise ArithmeticError('unexpected reuse or outcome')
    return dict(panel=panel, revision=final.revision, tip=final.tip, served=served,
                full=original.used, full_ek_bits=[original.sent, original.received],
                retained_ek=len(kept.dialogue), retained_eo=len(kept.council.school.history),
                additional=final.used-original.used, total_by_teacher=dict(final.charges),
                additional_ek_bits=[final.sent-original.sent, final.received-original.received],
                journal_bytes=(root/'authority.db').stat().st_size,
                local_bytes=(root/'local'/'course11er.json').stat().st_size)


if __name__ == '__main__':
    if len(sys.argv) > 1:
        worker(Path(sys.argv[1]), *sys.argv[2:])
    else:
        results = []
        for panel in ('ek', 'next'):
            with TemporaryDirectory() as tmp:
                results.append(study(Path(tmp), panel))
        with TemporaryDirectory() as tmp:
            faults = fault_trial(Path(tmp))
        print(json.dumps(dict(schema='vw-er-1', hard_exits=faults, results=results), sort_keys=True))
