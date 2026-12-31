"""Cross-study audit of exact feature collisions. No inquiry text is emitted."""
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import runpy
import sys

HERE = Path(__file__).resolve().parent
jx = runpy.run_path(str(HERE/'verify_jx.py'))
jo, js, ju = (jx[k] for k in ('jo','js','ju'))


def keys(batch):
    return {sha256(row.astype('<i4').tobytes()).digest() for row in batch}


def audit(path):
    corpus = jo['corpus'](path)
    test = [block for topic in corpus['test'].values() for block in topic]
    train = keys(row for topic in corpus['train'].values() for block in topic for row in block)
    local, bank = js['corpus'](path)
    foreign = keys(row for block in local for row in block)
    panels = {'jo':keys(jo['distinct'](corpus)[1]),
              'jp':keys(row for b in test for row in b[8:16]),
              'jq':keys(row for b in test for row in b[16:24]) | keys(jo['outsiders'](path)['test'][:500]),
              'js':keys(row for b in bank for row in b[:16]),
              'jt':keys(row for b in bank for row in b[16:32])}
    del corpus, test, local, bank
    for name, (_, exam, _) in ju['prepared'](path).items():
        panels['ju_'+name] = keys(exam)
    panels['jx'] = keys(jx['prepared'](path)[2])
    overlap = {(a,b):len(panels[a] & panels[b]) for a,b in combinations(panels, 2)
               if panels[a] & panels[b]}
    if overlap != {('jo','jp'):1, ('jp','jq'):1, ('jp','js'):1}:
        raise ValueError(f'unexpected cross-study overlap {overlap}')
    if [len(panels[k] & train) for k in ('js','jt','jx')] != [1,3,0]:
        raise ValueError('different overlap with earlier CLINC training')
    if any(panels[k] & foreign for k in ('js','jt','jx')):
        raise ValueError('Banking training overlap')
    print('Distinct vectors', {k:len(v) for k,v in panels.items()})
    print('Repeated across exams', overlap)


if __name__ == '__main__':
    if len(sys.argv)!=2:
        raise SystemExit('usage: verify_overlap.py INPUT_DIRECTORY')
    audit(sys.argv[1])
