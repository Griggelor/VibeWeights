"""PT10C: synthetic revoked evidence and exact clean-retrain comparison."""
from dataclasses import asdict, replace
from hashlib import sha256
import json
from pathlib import Path
import tempfile

from trial_rates07 import SUBJECTS, TAUGHT, examples, pretrain
from trial_school10 import COURSE, ROUNDS, SEEDS, learn, probability, proposal, verify
from vibeweights.repair10 import repair
from vibeweights.school10 import School, digest, require

CHANGES = {6: ('teach', 'new'), 13: ('probe', 'old_a')}


def token(seed, n, corrected):
    return digest([COURSE, seed, n, 'corrected' if corrected and n in CHANGES else
                   'previous' if n in CHANGES else 'unchanged'])


def flipped(p, n):
    if n not in CHANGES:
        return p
    split, subject = CHANGES[n]
    def change(block):
        if block.subject != subject:
            return block
        return replace(block, rows=tuple((x, 1-y) for x, y in block.rows))
    return replace(p, **({'menu': tuple(map(change, p.menu))} if split == 'teach' else
                         {'probes': tuple(map(change, p.probes))}))


def run():
    runs = []
    # Finish every training run before constructing any held-out examples.
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        for seed in SEEDS:
            start = pretrain(seed)
            settings = dict(course=COURSE, subjects=TAUGHT, initial=start, strategy='progress',
                            seed=seed, budget=120*ROUNDS, limit=ROUNDS)
            previous, fresh = root/f'old-{seed}.db', root/f'clean-{seed}.db'
            repaired = root/f'repair-{seed}.db'
            originals = []
            corrected = [proposal(seed, n, '', 'progress', token(seed, n, True))
                         for n in range(ROUNDS)]
            previous_labels = {}
            for n in CHANGES:
                sample = flipped(proposal(seed, n, '', 'progress', token(seed, n, False)), n)
                split, subject = CHANGES[n]
                for block in (sample.menu if split == 'teach' else sample.probes):
                    if block.subject == subject:
                        previous_labels.update({(subject, x): y for x, y in block.rows})
            def old_verify(subject, x):
                return previous_labels.get((subject, x), verify(subject, x))
            for path, is_clean, check in ((previous, False, old_verify),
                                           (fresh, True, verify)):
                with School(path, **settings) as school:
                    for n in range(ROUNDS):
                        source = token(seed, n, is_clean)
                        p = proposal(seed, n, school.snapshot()[1], 'progress', source)
                        if not is_clean:
                            p = flipped(p, n)
                            originals.append(p)
                        school.confirm(p, current_source=lambda: source, authorized=digest(asdict(p)),
                                       verify=check, step=learn, probability=probability)
                    snapshot, events = school.snapshot(), school.history()
                    if is_clean:
                        clean_snapshot, clean_events = snapshot, events
                    else:
                        stale_snapshot, stale_events = snapshot, events
            before = sha256(previous.read_bytes()).hexdigest()
            affected = {n: (originals[n].source, digest(asdict(originals[n]))) for n in CHANGES}
            result = repair(previous, repaired, settings=settings, originals=originals,
                            corrected=corrected, affected=affected, original_verify=old_verify,
                            verify=verify, current_source=lambda n: token(seed, n, True),
                            step=learn, probability=probability)
            require(result['snapshot'] == clean_snapshot and result['events'] == clean_events,
                    'repair differs from independent retrain')
            with School(repaired, **settings) as fork, School(fresh, **settings) as reference:
                for table in ("lessons10 ORDER BY n", "head10"):
                    sql = "SELECT * FROM " + table
                    require(fork.db.execute(sql).fetchall() == reference.db.execute(sql).fetchall(),
                            "persisted replay differs from full retrain")
            require(before == sha256(previous.read_bytes()).hexdigest(), 'original changed')
            runs.append(dict(seed=seed, stale=stale_snapshot[2], repaired=result['snapshot'][2],
                             saved_rounds=result['saved'], replayed_rounds=result['replayed'],
                             saved_units=sum(2*e['cost']['updates'] + e['cost']['forwards']
                                             for e in clean_events[:result['saved']]),
                             saved_updates=sum(e['cost']['updates']
                                               for e in clean_events[:result['saved']]),
                             changed_choices=[i for i, (a, b) in enumerate(zip(stale_events, clean_events))
                                              if a['selected'] != b['selected']],
                             exact_retrain=True, original_unchanged=True))
        for row in runs:
            row['scores'] = {}
            for subject in SUBJECTS:
                held = examples(subject, 'repair10-exam', 128, row['seed'])
                for x, y in held:
                    if subject == 'omitted':
                        a, b, c, bias = x
                        expected = int(10*a - 16*b + 20*c + 1 > 0)
                        require(bias == 1 and y == expected, 'unsupported exam label')
                    else:
                        require(verify(subject, tuple(x)) == y, 'unsupported exam label')
                row['scores'][subject] = [sum((probability(row[model], subject, x) >= .5) == bool(y)
                                              for x, y in held) for model in ('stale', 'repaired')]
            del row['stale'], row['repaired']
    return dict(protocol='PT10C', seeds=SEEDS, rounds=ROUNDS, exam_per_subject=128,
                score_order=['stale', 'repaired'], runs=runs)


if __name__ == '__main__':
    print(json.dumps(run(), sort_keys=True, separators=(',', ':'), allow_nan=False))
