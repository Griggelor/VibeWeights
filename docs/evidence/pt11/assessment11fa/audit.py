"""Where do incorrect answers survive? Post-test only, no policy updates."""
from argparse import ArgumentParser
from collections import Counter
import json
from pathlib import Path

import assess11fa as fa
from vibeweights.assess11fa import Case, encode, pin
from vibeweights.experts11el import Council


def audit(root):
    trained = json.loads((root/'trained.json').read_bytes())
    original = json.loads((Path(__file__).parent/'assess11fa.json').read_bytes())
    report = {}
    for p in fa.PROFILES:
        by_arm = {}
        for name in ('learned','frequent','hold'):
            totals = Counter()
            for row, expected in zip(trained['rows'], original['groups'][p][name], strict=True):
                seed = row['seed']
                sheet = row['conditions'][p]
                arm = sheet['arms'][name]
                if (pin(encode(arm)) != expected['receipt'] or row['binding'] != expected['history']
                        or (seed, row['group']) != (expected['seed'], expected['group'])):
                    raise ValueError('different history')
                key = arm['model']
                council = Council.unpack((root/key).read_bytes(), key)
                paths = {}
                for fields, action in zip(sheet['cases'], arm['actions'], strict=True):
                    c = Case(*fields)
                    paths[c.key] = 'withdrawn' if c.status=='withdrawn' else action
                errors = Counter()
                for turn, counts in enumerate(fa.exam(seed, p)):
                    for (w, cue), n in counts.items():
                        answer = council.ask(fa.ep.SCOPE, 'wiederholung '+fa.ep.ROOTS[w],
                                             cue, *fa.ep.TERMS).answer
                        if answer is not None and answer != fa.current(seed, p, turn, (w,cue)):
                            errors[paths.get((w, cue), 'unreported')] += n
                if sum(errors.values()) != expected['wrong'] or errors['hold']:
                    raise ValueError('unaccounted outcome')
                totals.update(errors)
            by_arm[name] = dict(totals)
        for label in ('unreported','withdrawn'):
            if len({r.get(label,0) for r in by_arm.values()})!=1:
                raise ArithmeticError('different unchanged exposures')
        report[p] = by_arm
    return report


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, required=True, help='FA working directory after train')
    print(encode(audit(parser.parse_args().out)).decode())
