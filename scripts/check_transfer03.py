"""Offline audit of the archived PT03 transfer results; no model is run."""
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import argparse
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from contextlib import redirect_stdout
from io import StringIO

from pt02_data import FAMILIES, check, encode
from pt03_score import HOME, verify
from review_scope03 import pins
from scope_pt02 import prepare
from transfer03 import validate_report, lessons
from pt02_score import PARENT
from trial_pt02 import parent_gate

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / 'docs/evidence/transfer03'
ARMS = ('parent', 'ce', 'contrast')
FILES = ('decision.json', 'training.json', *(f'practice-{a}{s}.json' for a in ARMS for s in ('', '-cold', '-score')))


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def audit(folder=ARCHIVE, incoming=None):
    folder = Path(folder)
    manifest = read(folder / 'manifest.json')
    check(set(manifest['files']) == set(FILES), 'archive file list')
    for name in FILES:
        check(digest(folder / name) == manifest['files'][name], 'archive hash ' + name)
    with redirect_stdout(StringIO()):
        check(pins(HOME) == read(HOME / 'checksums.json') and verify(), 'PT03 preflight')
    with TemporaryDirectory() as tmp:
        sets = Path(tmp) / 'inputs'
        prepare(sets)
        training = read(folder / 'training.json')
        check(training['source']['state_sha256'] == PARENT and
              training['lesson_hash'] == sha256(encode(lessons(sets))).hexdigest() ==
              '25749b11b87e1f2a6b2d80a778ce400a01613b58f58a1639eba73edaa987b6c0', 'source or lessons')
        check(set(training['arms']) == set(ARMS[1:]) and training['admission'] is False,
              'training contract')
        for arm, rec in training['arms'].items():
            check(rec['arm'] == arm and rec['steps'] == len(rec['trajectory']) == 16 and
                  0 < rec['relative_change'] <= rec['relative_cap'] == 0.03 and
                  rec['admission'] is False, 'training arm')
        scores = {}
        for arm in ARMS:
            scores[arm] = validate_report(sets, folder, 'practice', arm)
            check(scores[arm] == read(folder / f'practice-{arm}-score.json'), 'score ' + arm)
        check(parent_gate({f: scores['parent'][f]['blind'] for f in FAMILIES}), 'baseline')
        eligible = [a for a in ARMS[1:] if all(scores[a][f]['gate']['passed'] for f in FAMILIES)]
        check(not eligible, 'unexpected eligible arm')
        decision = {'status': 'STOP_PRACTICE', 'admission': False}
        check(read(folder / 'decision.json') == decision, 'decision')
    if incoming is not None:
        incoming = Path(incoming)
        for arm in ARMS:
            report = folder / f'practice-{arm}.json'
            for replica in ('a', 'b'):
                check((incoming / f'{arm}-{replica}' / report.name).read_bytes() == report.read_bytes(),
                      'replica mismatch ' + arm + '-' + replica)
        for name in ('training.json', 'practice-parent.json', 'practice-parent-score.json', 'practice-parent-cold.json'):
            check((incoming / 'transfer03-fit' / name).read_bytes() == (folder / name).read_bytes(), 'fit mismatch ' + name)
        check(read(incoming / 'transfer03-fit/decision.json') == {'status': 'FITTED', 'admission': False}, 'fit decision')
    return scores


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--incoming', type=Path, help='optional directory with original extracted replicas and fit')
    args = parser.parse_args()
    scores = audit(incoming=args.incoming)
    for arm in ARMS:
        for family in FAMILIES:
            s = scores[arm][family]
            print(f"{arm} {family}: singles={s['singles']} pairs={s['pairs']} controls={s['controls']}" +
                  (f" gate={s['gate']['passed']}" if arm != 'parent' else ''))
    print('STOP_PRACTICE; admission=false')


if __name__ == '__main__':
    main()
