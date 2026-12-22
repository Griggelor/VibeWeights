"""Audit all objective outcomes, shared teaching and preservation proofs."""
from pathlib import Path
import sys

from audit11q import ROOT, match, read


def audit(folder):
    parents = read(ROOT/'lineage11r.json')
    match(parents, read(folder/'lineage.json'))
    runs = [read(folder/f'{key}.json') for key in ('course', 'source')]
    for key, result in zip(('course', 'source'), runs):
        match(read(ROOT/f'{key}11r.json'), result, key)
    if len(parents) != 32 or len({p['base'] for p in parents}) != 32:
        raise ValueError('missing or duplicate lines')
    for parent, course, source in zip(parents, runs[0]['rows'], runs[1]['rows'], strict=True):
        if len(course['lessons']) != 20 or source['lessons'] != course['lessons']:
            raise ValueError('inconsistent stream')
        c, s = course['proof'], source['proof']
        for field in ('parent', 'core', 'private'):
            match(c[field], s[field])
        for row in (course, source):
            proof = row['proof']
            if (row['seed'] != parent['trial'] or proof['parent'] != parent['parent']
                    or proof['private_checked'] != 256 or proof['core_checked'] != 1024
                    or not proof['restart'] or not proof['withdrawal']):
                raise ValueError('missing proof')
        if not (c['removed'] > c['initial'] > 0 and c['phases'] == 19):
            raise ValueError('missing replay withdrawal')
        if len(course['arms']) != 7 or any(len(a['phases']) != 20 for a in course['arms'].values()):
            raise ValueError('incomplete course')
        for mode, a in source['arms'].items():
            if a['audits'] != 256 or a['net'] != 100*a['hits']-4*a['paid']:
                raise ValueError('incorrect accounting')
            if a['wrong'] != a['missed']+a['paid']-a['unnecessary']:
                raise ValueError('lost source report')
            if mode in ('never', 'always') and a['paid'] != (1024 if mode == 'always' else 0):
                raise ValueError('wrong control')
    print('PT11R matched all 32 lines, 20 phases, seven arms and four source policies.')


if __name__ == '__main__':
    audit(Path(sys.argv[1]))
