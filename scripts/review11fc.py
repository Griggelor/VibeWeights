"""Join a calibrated FA head to EX under FC. Run a second process to read it."""
from argparse import ArgumentParser
from dataclasses import replace
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from vibeweights.assess11fa import Case, Head, encode, pin
from vibeweights.portfolio11eu import assemble
from vibeweights.review11fc import Review

if __package__:
    from . import registry11ex as lab
else:
    import registry11ex as lab


def complaint(parent, raw, head):
    school = assemble(parent, (raw,), (pin(raw),)).active.council.school
    world, = set(school.router.labels) - set(parent.council.school.router.labels)
    return Review(raw, Case(world, lab.eq.CUE, 'alpha', 'gamma', 2, 5,
                            'pending', 0, False, 0., 0.), head, 'delta', 'epsilon')


def answers(review, registry):
    return [review.ask(registry, lab.eq.SCOPE, text, lab.eq.CUE).answer
            for text in ('ton', 'rad', 'ofen', 'ton rad')]


def restart(root, head):
    registry = lab.registry(root)
    review = complaint(registry.read().branch.base, (root/'receipt').read_bytes(), head)
    view = review.gate(registry).read()
    if view.status != 'verified':
        raise ValueError('lost candidate')
    return dict(payload=pin(view.payload), answers=answers(review, registry))


def trial(root, head, reverse, headfile, expected):
    registry = lab.registry(root)
    s = lab.teach(registry, reverse)
    raw, sibling = (lab.receipt(s, i, reverse) for i in range(2))
    review = complaint(s.branch.base, raw, head)
    gate = review.gate(registry)
    v = gate.read()
    for row in (raw, sibling):
        v = gate.admit(v, row, s.generations)
    (root/'receipt').write_bytes(raw)
    before = answers(review, registry)
    bound = review.bind(registry, v)
    held = answers(review, registry)
    child = subprocess.run([sys.executable, '-B', '-W', 'error', __file__, '--head', str(headfile),
                            '--expected', expected, '--read', str(root)], check=True,
                           timeout=45, capture_output=True)
    if json.loads(child.stdout) != dict(payload=pin(bound.payload), answers=held):
        raise ArithmeticError('different review on restart')
    detached = gate.detach(bound)
    if detached.portfolio != v.portfolio or answers(review, registry) != before:
        raise ArithmeticError('changed original')
    resolved = replace(review, case=replace(review.case, status='withdrawn'))
    kept = resolved.bind(registry, detached)
    if answers(resolved, registry) != before or resolved.action != 'keep':
        raise ArithmeticError('complaint not released')
    # Only the host may actually remove a member. Re-read with the
    # matching verifier before replacing the previous assessment.
    final = gate.withdraw(review.bind(registry, gate.read()))
    lab.verify(final.portfolio, [sibling])
    remaining = answers(review, registry)
    target = lab.eq.TERMS[int(not reverse)]
    if (before != [target, target, lab.eq.TERMS[int(reverse)], None]
            or held != [None, *before[1:]] or remaining != [*held[:3], target]
            or final.portfolio.used != s.used or kept.portfolio != v.portfolio):
        raise ArithmeticError('unexpected review scope')
    return dict(reverse=reverse, before=before, reviewed=held, after=remaining, charges=s.used,
                action=review.action, restored=resolved.action, member=review.member,
                bytes=len(bound.payload), payload=pin(bound.payload), final=final.portfolio.tip)


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--head', type=Path, required=True)
    parser.add_argument('--expected', required=True)
    parser.add_argument('--read', type=Path)
    args = parser.parse_args()
    head = Head.unpack(args.head.read_bytes(), args.expected)
    if args.read:
        report = restart(args.read, head)
    else:
        report = []
        for reverse in (False, True):
            with TemporaryDirectory() as tmp:
                report.append(trial(Path(tmp), head, reverse, args.head, args.expected))
    print(encode(report).decode())
