"""Paired BW training, partial readout transmission and actual BX adoption."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

import team11bw as bw
from vibeweights.capsule11bo import export_head, import_head
from vibeweights.carve11by import apply, pack, rank
from vibeweights.dispatch11bx import Dispatch
from vibeweights.expert11bn import Specialist
from vibeweights.journal11bx import Journal
from vibeweights.population11bn import Population
from vibeweights.team11bw import Team, encode

RANDOM = tuple('random'+str(i) for i in range(4))
REVIEW = ('ten', 'int4', 'full')


def standalone(root, trained):
    head, detectors = trained
    group = Population.decode(root)
    group.add(head)
    return group.encode(), detectors['full']


def offer(pair):
    model, detector = pair
    group = Population.decode(model)
    key, = group.keys
    return export_head(group, key), detector


def combine(root, *offers):
    group = Population.decode(root)
    rules = {}
    for capsule, detector in offers:
        group, key = import_head(group, capsule)
        rules[key] = detector
    return encode(group.encode(), rules)


def packets(old, new, reserve, practice, seed):
    def reader(pair):
        group = Population.decode(pair[0])
        return group._heads[group.keys[0]].expert
    models = reader(old), reader(new)
    streams = np.random.SeedSequence([seed, 11, 25]).spawn(5)
    trace = np.random.default_rng(streams[0]).permutation(practice)[:16]
    order = rank(*models, trace)
    masks = dict(ten=order[:10], twenty=order[:20], forty=order[:40],
                 one=rank(*models, trace[:1])[:10],
                 foreign=rank(*models, reserve[:16])[:10],
                 activity=rank(*models, trace, mode='activity')[:10],
                 strength=rank(*models, mode='strength')[:10])
    for name, stream in zip(RANDOM, streams[1:], strict=True):
        masks[name] = np.random.default_rng(stream).permutation(80)[:10]
    result = {name: pack(*old, *new, rows=ids) for name, ids in masks.items()}
    for name, material in (('fit_old', reserve), ('fit_target', practice)):
        result[name] = pack(*old, *new, rows=order[:10], reconstruct=material)
    result['int4'] = pack(*old, *new, int4=True)
    result['full'] = pack(*old, *new)
    return result, order[:10].tolist()


def checks(x, voice):
    audio = x[voice][:, [21, 22, 24, 25, 27, 28]].reshape(60, 480)
    return audio, np.repeat(np.eye(10), 6, axis=0)


def review(path, root, incumbent, prior, proposed, audio, votes, reserve):
    db = Journal.create(path, root, core=b'fixed', profile=b'local')
    a = db.enroll('A', *incumbent, 'A1', db.read().token)
    before = db.enroll('C', *prior, 'C', a.token)
    active, report = db.consider(before.offer('A', *proposed, 'BY'), audio, votes, reserve)
    expected = proposed if report['accept'] else incumbent
    if active.team != combine(root, expected, prior) or db.read() != active:
        raise AssertionError('review and publication disagree')
    return db, active, report


def score(before, after, order):
    masks = (order < 300, (order >= 300) & (order < 500),
             (order >= 500) & (order < 700), order >= 700)
    return [[int((after & mask).sum()), int((~before & after & mask).sum()),
             int((before & ~after & mask).sum())] for mask in masks]


def line(x, old, seed):
    rng = np.random.default_rng(seed)
    voices = rng.permutation(sorted(set(range(6))-set(old))).tolist()
    samples = bw.lab.samples
    reserve = rng.permutation(samples(x, old, 30, 40)[0])[:250]
    root = bw.lab.founder(samples(x, old, 0, 30), seed, rng)
    base = Population.decode(root).base
    first, revised = bw.heads(x, base, reserve, voices[0], upgrade=True)
    prior, = bw.heads(x, base, reserve, voices[1])
    old_pair, new_pair = standalone(root, first), standalone(root, revised)
    incumbent, c = offer(old_pair), offer(standalone(root, prior))

    # Repeat from the receiver's deserialized A1 without using A2's readout.
    audio, labels = samples(x, [voices[0]], 4, 20)
    order = np.arange(160).reshape(10, 16).T.ravel()
    practice = audio[order]
    receiver = Population.decode(old_pair[0])
    head = receiver._heads[receiver.keys[0]]
    replay, info = bw.lab.instructed(head.expert, practice, labels[order])
    local = Population(receiver.base)
    local.add(Specialist(receiver.base, replay, head.gate))
    if local.encode() != new_pair[0] or info['used'] != 160:
        raise AssertionError('local replay drift')
    # Identical local calibration parameters follow from the unchanged gate.
    from vibeweights.routing11bt import bind
    local_pair = local.encode(), bind('full', local.encode(), old_pair[1][5:-32])
    wire, ids = packets(old_pair, new_pair, reserve, practice, seed)
    offers = {name: apply(*old_pair, blob) for name, blob in wire.items()}
    if not offers['full'] == offer(new_pair) == offer(local_pair):
        raise AssertionError('full readout drift')
    offers.update(keep=incumbent, local=offer(local_pair))
    a_check, votes = checks(x, voices[0])
    protected = np.vstack((reserve, checks(x, voices[1])[0]))
    with TemporaryDirectory() as tmp:
        decisions = {arm: review(Path(tmp)/arm, root, incumbent, c, offers[arm],
                                 a_check, votes, protected) for arm in REVIEW}
        later, = bw.heads(x, base, reserve, voices[2])
        b = offer(standalone(root, later))
        teams = {name: combine(root, candidate, c, b) for name, candidate in offers.items()}
        for name, (db, snapshot, decision) in decisions.items():
            final = db.enroll('B', *b, 'B', snapshot.token)
            expected = name if decision['accept'] else 'keep'
            if final.team != teams[expected]:
                raise AssertionError('independent learning drift')
            teams['bx_'+name] = final.team
            if decision['accept']:
                final = Journal(db.path).revert('A', 2, final.token)
            if final.team != teams['keep']:
                raise AssertionError('failed rollback')

    left, right = samples(x, old, 40, 50), samples(x, voices, 30, 50)
    order = rng.permutation(900)
    exam = np.vstack((left[0], right[0]))[order]
    gold = np.r_[left[1], right[1]][order]
    results = {}
    for name, team in teams.items():
        scores, owners = Dispatch(team).predict(exam)
        if name in ('full', 'keep', 'ten', 'int4'):
            ref, chosen = Team(team).predict(exam)
            if not np.array_equal(ref, scores) or not np.array_equal(owners, chosen):
                raise AssertionError('BW inference drift')
        results[name] = scores.argmax(1) == gold
    if len(set(map(len, teams.values()))) != 1:
        raise AssertionError('unexpected executable size')
    sizes = dict(root=len(root), shared_solo=len(old_pair[0]), detector=len(old_pair[1]),
                 incumbent_team=len(combine(root, incumbent, c)), final_team=len(teams['keep']),
                 packets={k: len(v) for k, v in wire.items()})
    return dict(seed=seed, old=old, voices=voices, rows=ids,
                full_sha256=sha256(teams['full']).hexdigest(),
                reviews={k: d[2] for k, d in decisions.items()},
                stats={name: score(results['keep'], values, order)
                       for name, values in results.items()}), sizes


def summarize(rows, start):
    if [(r['seed'], tuple(r['old'])) for r in rows] != [(start+i, s) for i, s in enumerate(bw.lab.SPLITS)]:
        raise ValueError('incomplete splits')
    totals = {arm: np.sum([r['stats'][arm] for r in rows], axis=0).tolist()
              for arm in rows[0]['stats']}
    def hits(name):
        return totals[name][1][0]
    def losses(name):
        return sum(totals[name][part][2] for part in (0, 2, 3))
    gain, full = hits('ten')-hits('keep'), hits('full')-hits('keep')
    trace = (hits('ten') > max(hits('strength'), hits('foreign'))
             and 4*hits('ten') > sum(map(hits, RANDOM)))
    passed = full > 0 and 5*gain >= 4*full and losses('ten') <= 5
    return dict(passed=passed, trace_advantage=trace, beats_int4=hits('ten') > hits('int4'),
                gain=gain, full_gain=full, side_losses=losses('ten'),
                accepted={k: sum(r['reviews'][k]['accept'] for r in rows) for k in REVIEW},
                totals=totals, rows=rows)


def run(x):
    report = {}
    sizes = None
    for start in bw.SEEDS:
        rows = []
        for i, old in enumerate(bw.lab.SPLITS):
            row, current = line(x, old, start+i)
            if sizes is not None and current != sizes:
                raise AssertionError('size drift')
            sizes = current
            rows.append(row)
        report[start] = summarize(rows, start)
    report['bytes'] = sizes
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--data', type=Path, default=Path('data'))
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    evidence = run(bw.lab.bn.material(args.data)[0])
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open('x') as out:
        json.dump(evidence, out, allow_nan=False, separators=(',', ':'))
        out.write('\n')
    print([{k: v for k, v in evidence[s].items() if k not in ('totals', 'rows')} for s in bw.SEEDS])
