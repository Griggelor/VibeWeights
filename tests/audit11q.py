"""Cross-host verification. Exact discrete decisions, small float tolerance."""
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]/'docs/evidence/pt11'


def match(a, b, path=''):
    good = type(a) is type(b)
    if good and isinstance(a, dict) and a.keys() == b.keys():
        for k in a:
            match(a[k], b[k], f'{path}/{k}')
        return
    if good and isinstance(a, list) and len(a) == len(b):
        for i, (x, y) in enumerate(zip(a, b)):
            match(x, y, f'{path}/{i}')
        return
    if good and (a == b or (isinstance(a, float) and abs(a-b) <= .00001)):
        return
    raise ValueError(f'{path} mismatch: {str(a)[:80]} vs {str(b)[:80]}')


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def audit(folder):
    parents = read(ROOT/'lineage11q.json')
    proofs = {}
    lessons = {}
    for trial in ('heads', 'neural', 'translation', 'inquiry'):
        result = read(folder/f'{trial}.json')
        match(read(ROOT/f'{trial}11q.json'), result, trial)
        for parent, r in zip(parents, result['rows'], strict=True):
            seed, p = r['seed'], r['proof']
            if seed != parent['seed'] or p['parent'] != parent['parent']:
                raise ValueError('parent mismatch')
            core = (p['core'], p['private'], p['core_checked'], p['private_checked'])
            if proofs.setdefault(seed, core) != core or core[2:] != (1024, 256):
                raise ValueError('missing or inconsistent proof')
            if trial in ('heads', 'neural') and lessons.setdefault(seed, r['lessons']) != r['lessons']:
                raise ValueError('different lessons')
            if trial in ('neural', 'inquiry') and not (p['restart'] and p['withdrawal']):
                raise ValueError('unsafe replay')
            if trial == 'neural':
                for arm, record in r['arms'].items():
                    for phase in record['phases'].values():
                        if arm != 'external' and phase['withdrawn'] != phase['near']:
                            raise ValueError('auxiliary leak')
            if trial == 'inquiry':
                for arm, record in r['arms'].items():
                    if record['costs'].get('paid', 0) != (0 if arm == 'skip' else 60):
                        raise ValueError('unmatched answer budget')
    if len(proofs) != 32:
        raise ValueError('missing lines')
    print('All four trials matched across 32 protected lines.')


if __name__ == '__main__':
    audit(Path(sys.argv[1]))
