"""Cross-check logged GitHub results, independent replay and parent seals."""
import json
from pathlib import Path
import re
import sys
import numpy as np
from life11as import require, SEEDS, DEST, AR, digest
from study11at import DATA
from apply11as import Application
from video11ah import SPLITS
from withdraw11at import check


def collect(paths):
    rows = {}
    for path in paths:
        for line in Path(path).read_text().splitlines():
            match = re.search(r'PT11AT (EXTRA|SEAL|MATERIAL|FORECAST|CORE|COURSE) (.+)$', line)
            if match:
                rows.setdefault(match[1].lower(), []).append(json.loads(match[2]))
    for key in ('core','course'):
        rows[key].sort(key=lambda row:row['seed'])
    rows['withdraw'] = [check(s) for s in SEEDS]
    return rows


def score(state, n):
    cues = [(k,i,x) for k in range(4) for i in range(n) for x in range(4)]
    return digest(Application(state).scores(cues))


def audit(data):
    require(data['core']==json.loads((DEST/'core.json').read_text()),'core mismatch')
    require(data['withdraw']==[check(s) for s in SEEDS],'withdrawal mismatch')
    parents = json.loads((AR/'dream.json').read_text())
    require(sorted(data['seal'])==sorted([[r['seed'], r['arms']['choice']['seal']] for r in parents]),
            'video weights changed')
    require(len(data['forecast'])==100 and len(data['material'])==20 and len(data['extra'])==3,
            'missing video evidence')
    for s, row in zip(SEEDS,data['course'],strict=True):
        d = json.loads((DATA/f'line{s}.json').read_text())
        parent = json.loads((DEST/f'line{s}.json').read_text())['state']
        current = dict(methods=parent['methods'],heads=[m['head'] for m in d['stream']['duplicates']['state']['memory']])
        require(row==dict(seed=s, stream=digest(d['stream']), repair=digest(d['repair']),
                          scores=score(current,4), previous=score(parent,48)), 'protected job mismatch')
        for split in ('test','vtest.avi','clip0','clip1','clip2'):
            item, = (r for r in data['material'] if r['split']==split and r['seed']==s)
            if split=='test':
                require([item[k] for k in ('count','marks','files')]==[17662,647,216],'KTH mismatch')
            else:
                h = (json.loads((DEST/'material.json').read_text())[-1]['external'] if split=='vtest.avi'
                     else next(h for name,_,h in data['extra'] if name==split))
                require(item['signature']==digest([h]),'external footage mismatch')
            for arm in ('last','fixed','motion','learned','joint'):
                r, = (r for r in data['forecast'] if r['split']==split and r['seed']==s and r['arm']==arm)
                require(0<=sum(r['leads'])<=min(r['calls'],item['marks']) and
                        r['calls']<=item['count']//4 and np.isfinite(r['loss']), 'budget drift')
                if split=='test':
                    require(set(map(int,r['by_person']))==SPLITS['test'] and np.isfinite(r['onset']),
                            'bad panel')
                if arm in ('last','learned'):
                    require(r['calls']==0,'unexpected network cost')
    print('PT11AT protected states, withdrawals and motion evidence verified')


if __name__ == '__main__':
    data = json.loads((DATA/'checks.json').read_text())
    if sys.argv[1:]:
        require(data==collect(sys.argv[1:]),'runner evidence mismatch')
    audit(data)
