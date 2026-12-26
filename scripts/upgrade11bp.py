"""BP paired upgrade trial. End-of-line targets are constructed after all decisions."""
import argparse
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from time import process_time_ns

import numpy as np

from siblings11bo import bn, founder, samples
from vibeweights import crossmodal11bm as cm
from vibeweights.capsule11bo import export_head, import_head
from vibeweights.expert11bn import Specialist, boundary
from vibeweights.hearing11bo import shifted, reserve_threshold
from vibeweights.population11bn import Population
from vibeweights.reserve11bp import select_reserve
from vibeweights.sensor11bm import Sensor
from vibeweights.upgrade11bp import Journal, preview, assess

PARTS = ('old', 'A', 'C', 'B')
MARKERS = dict(core=b'fixed-values-fixture', profile=b'personal-choice-fixture')


def learn(start, audio, votes):
    # This lab measures the proposed readout even if it is weak. Admission is separate.
    return cm._fit(start, audio, votes.argmax(1), votes.max(1) >= .95, False)[0]


def specialize(base, audio, votes, reserve, count=200):
    model = learn(base, audio[:count], votes[:count])
    member = Specialist(base, model, boundary(audio[:200], reserve[:200]))
    return shifted(member, reserve_threshold(audio[:200], reserve))


def encode(root, head):
    solo = Population.decode(root)
    return export_head(solo, solo.add(head))


def plus(group, capsule):
    return import_head(group, capsule)[0]


def restart_and_revert(db, token, active):
    # No training data, test labels or sender are made available to this worker.
    code = """
import sys
sys.path.insert(0,sys.argv[1])
from vibeweights.upgrade11bp import Journal
db=Journal(sys.argv[2])
state=db.read()
if state.token!=sys.argv[3]:
    raise ValueError('concurrent change')
if sys.argv[4]=='1':
    state=db.revert('A',2,state.token)
sys.stdout.buffer.write(state.model)
"""
    proc = subprocess.run([sys.executable, '-IB', '-c', code,
                           str(Path(__file__).resolve().parents[1]/'src'), str(db.path),
                           token, str(int(active))], capture_output=True, check=True, timeout=30)
    return proc.stdout


def evaluate(arms, key, exam, gold, order):
    results, owners = {}, {}
    for name, group in arms.items():
        scores, selected = group.predict(exam)
        results[name] = scores.argmax(1)
        owners[name] = np.asarray(selected, object)
    base = results['keep'] == gold
    masks = dict(zip(PARTS, (order < 300, (300 <= order) & (order < 500),
                             (500 <= order) & (order < 700), 700 <= order), strict=True))
    stats = {}
    for name, answers in results.items():
        hits = answers == gold
        stats[name] = {part: [int((hits & mask).sum()), int((hits & ~base & mask).sum()),
                              int((~hits & base & mask).sum())] for part, mask in masks.items()}
        stats[name]['gates'] = len(gold)*len(arms[name].keys)
        stats[name]['bytes'] = len(arms[name].encode())
        stats[name]['A2_calls'] = int((owners[name] == key).sum())
    used = owners['replace'] == key
    paired = {}
    for ref in ('keep', 'off'):
        candidate, other = results['replace'] == gold, results[ref] == gold
        if not np.array_equal(results['replace'][~used], results[ref][~used]):
            raise AssertionError('effect outside selected head')
        paired[ref] = [int(used.sum()), int((candidate & used & ~other).sum()),
                       int((~candidate & used & other).sum())]
    return stats, paired


def line(x, bank, eyes, old, seed, folder):
    rng = np.random.default_rng(seed)
    voices = rng.permutation(sorted(set(range(6))-set(old))).tolist()
    reserve = rng.permutation(samples(x, old, 30, 40)[0])[:250]
    root = founder(samples(x, old, 0, 30), seed, rng)
    base = Population.decode(root).base

    def lesson(i):
        audio, _, images = bn.observations(samples(x, [voices[i]], 0, 30), bank, seed*10+i)
        return audio, eyes.scores(images)

    a, votes = lesson(0)
    first = specialize(base, a, votes, reserve, 40)
    db = Journal.create(folder/f'{seed}.sqlite', root, **MARKERS)
    initial = db.enroll('A', encode(root, first), 'local-A1', db.read().token)
    c, cv = lesson(1)
    prior = db.enroll('C', encode(root, specialize(base, c, cv, reserve)),
                      'local-C', initial.token)
    before = Population.decode(prior.model)
    history = np.vstack((reserve, c[200:]))
    checks = {mode: select_reserve(before, history, mode=mode, seed=seed, sizes=(250, 100))
              for mode in ('full', 'random', 'targeted')}

    def continue_training(model, start, gate):
        trained = learn(start, a[40:200], votes[40:200])
        return encode(root, Specialist(model, trained, gate))

    t0 = process_time_ns()
    capsule = continue_training(base, first.expert, first.gate)
    t1 = process_time_ns()
    offer = prior.offer('A', capsule, 'sibling-A2')
    replaced, key = preview(prior, offer)
    new = replaced._heads[key]
    w, d = new.expert.weights[2:]
    broken = Sensor((*new.base.weights[:2], np.roll(w, 1, axis=1), np.roll(d, 1)))
    bad = prior.offer('A', encode(root, Specialist(new.base, broken, new.gate)), 'shifted')
    bad_trial, _ = preview(prior, bad)
    poor, veto = db.consider(bad, a[200:], votes[200:], checks['full'])
    if poor != prior or veto['accept']:
        raise AssertionError('negative control admitted')
    decisions = {}
    t2 = process_time_ns()
    state, decisions['full'] = db.consider(offer, a[200:], votes[200:], checks['full'])
    t3 = process_time_ns()
    for mode in ('random', 'targeted'):
        decisions[mode] = assess(before, replaced, offer.incumbent, a[200:], votes[200:], checks[mode])
    published = Population.decode(state.model)
    if state.model != (replaced if decisions['full']['accept'] else before).encode():
        raise AssertionError('activation drift')
    # No initial examples or sender parameters are read in this local replay.
    old_head = before._heads[offer.incumbent]
    t4 = process_time_ns()
    local = continue_training(before.base, old_head.expert, old_head.gate)
    t5 = process_time_ns()
    replay, _ = preview(prior, prior.offer('A', local, 'local-A2'))
    if replay.encode() != replaced.encode():
        raise AssertionError('sender and local replay differ')
    fresh = continue_training(before.base, before.base, old_head.gate)
    scratch, _ = preview(prior, prior.offer('A', fresh, 'local-fresh'))
    off = Population.decode(prior.model)
    off.forget(offer.incumbent)
    variants = dict(keep=before, parallel=plus(before, capsule), replace=replaced,
                    local=replay, scratch=scratch, off=off, harmful=bad_trial, full=published,
                    **{m: replaced if decisions[m]['accept'] else before for m in ('random', 'targeted')})

    b, bv = lesson(2)
    later = encode(root, specialize(base, b, bv, reserve))
    end = db.enroll('B', later, 'local-B', state.token)
    arms = {name: plus(group, later) for name, group in variants.items()}
    active = decisions['full']['accept']
    if arms['full'].encode() != end.model:
        raise AssertionError('later independent membership drift')
    db_bytes = db.path.stat().st_size
    restored = restart_and_revert(db, end.token, active)
    if restored != arms['keep'].encode() or db.markers() != tuple(MARKERS.values()):
        raise AssertionError('reversion lost independent state')
    # Even rejected alternatives must be structurally reversible on private copies.
    forced = Population.decode(arms['replace'].encode())
    forced.forget(key)
    if plus(forced, export_head(before, offer.incumbent)).encode() != restored:
        raise AssertionError('forced rollback drift')

    left, right = samples(x, old, 40, 50), samples(x, voices, 30, 50)
    order = rng.permutation(900)
    exam = np.vstack((left[0], right[0]))[order]
    gold = np.r_[left[1], right[1]][order]
    if not np.array_equal(bn.restart(end.model, exam), arms['full'].predict(exam)[0]):
        raise AssertionError('clean inference drift')
    t6 = process_time_ns()
    stats, paired = evaluate(arms, key, exam, gold, order)
    t7 = process_time_ns()
    return dict(seed=seed, old=old, voices=voices, origin=sha256(root).hexdigest(),
                membership=end.members, A1=offer.incumbent, A2=key, bad=veto, reviews=decisions,
                reverted=active, final=db.read().members, stats=stats, paired=paired,
                journal_bytes=db_bytes, capsule_bytes=len(capsule),
                reserve_bytes={m: data.nbytes for m, data in checks.items()},
                ns=dict(sender=t1-t0, review=t3-t2, local=t5-t4, evaluation=t7-t6))


def summarize(rows, offset):
    if (len(rows) != 20 or [tuple(r['old']) for r in rows] != list(combinations(range(6), 3))
            or [r['seed'] for r in rows] != list(range(27180+offset, 27200+offset))):
        raise ValueError('incomplete or mispaired series')
    def aggregate(arm, part, subset):
        return [sum(r['stats'][arm][part][i] for r in subset) for i in range(3)]
    def total(subset):
        return {arm: {part: aggregate(arm, part, subset) for part in PARTS}
                for arm in rows[0]['stats']}
    useful = [r for r in rows if r['reviews']['full']['useful']]
    taken = [r for r in rows if r['reverted']]
    counts = total(rows)
    def delta(arm, subset):
        return aggregate(arm, 'A', subset)[0] - aggregate('keep', 'A', subset)[0]
    gain, possible = delta('full', rows), delta('replace', useful)
    benefit = -delta('off', taken)
    losses = [counts['full'][p][2] for p in ('old', 'C', 'B')]
    ok = (bool(taken) and benefit > 0 and gain >= 40 and possible > 0 and 5*gain >= 4*possible
          and all(n <= lim for n, lim in zip(losses, (30, 20, 20), strict=True))
          and not any(r['bad']['accept'] for r in rows))
    return dict(passed=ok, no_side_losses=not any(losses), useful=len(useful), accepted=len(taken),
                A1_net_accepted=benefit, gain=gain, possible=possible, totals=counts,
                eligible=total(useful), selected=total(taken), rows=rows)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--data', type=Path, default=Path('data'))
    parser.add_argument('--model', type=Path, default=Path('tmp/bm/pocket/model.vwp'))
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    x, bank = bn.material(args.data)
    eyes = bn.Pocket.load(args.model)._sensors['digits']
    report = {}
    with tempfile.TemporaryDirectory() as tmp:
        for offset in (600, 700):
            rows = [line(x, bank, eyes, old, 27180+offset+i, Path(tmp))
                    for i, old in enumerate(combinations(range(6), 3))]
            report[offset] = summarize(rows, offset)
            print(offset, {k: v for k, v in report[offset].items() if type(v) in (bool, int)}, flush=True)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open('x') as out:
        json.dump(report, out, allow_nan=False, separators=(',', ':'))
        out.write('\n')


if __name__ == '__main__':
    main()
