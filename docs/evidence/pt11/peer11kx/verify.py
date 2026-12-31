"""Verify the frozen KX–LL inventory and cross-check aggregates without third-party imports."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import runpy
from statistics import median
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
RESULTS = 'kx ky kz la lb lc_fashion lc_kmnist le lf_fashion lf_kmnist lg lh lj lk ll'.split()


def require(ok, label):
    if not ok:
        raise ValueError('PT11KX–LL mismatch: '+label)


def read(path):
    return json.loads(path.read_bytes())


def inventory():
    index = read(HERE/'index.json')
    require(index['schema']=='vw-inventory-kx-1' and type(index['published']) is int
            and index['published']==0, 'index')
    paths = index['files']
    for name,pair in paths.items():
        path = (ROOT/name).resolve(strict=True)
        require(path.relative_to(ROOT).as_posix()==name and path!=HERE/'index.json',name)
        raw = path.read_bytes()
        require([len(raw),sha256(raw).hexdigest()]==pair, name)
    for name in RESULTS:
        require((HERE/(name+'.json')).relative_to(ROOT).as_posix() in paths, name)
    print('PT11KX–LL',len(paths),'files checked')


def tool(name):
    return runpy.run_path(str(HERE/(name+'.py')))


def image(quality, times, expected):
    require(quality['name']==times['name'] and len(quality['schools'])==8, 'image samples')
    work, results = Counter(), Counter()
    for row in quality['schools']:
        arms = row['arms']
        for k, (hits,g,b,*_) in arms.items():
            require(hits==arms['own'][0]+g-b and 0<=b<=arms['own'][0]
                    and 0<=g<=1000-arms['own'][0], 'image contrast')
            results[k] += hits
        require(sum(row['selective'].values())<row['dots'][1]<row['dots'][2]
                and row['sizes'][2]==times['packet_bytes'], 'image budget')
        work.update(row['selective'])
    require(dict(work)==times['selective'] and times['dense_dots']==240000
            and (sum(work.values()),results['own'],results['agree'])==expected, 'image totals')
    require(times['warmup']==1 and times['rounds']==8,'timing design')
    for test,batch in zip(times['measurements'],(1,32,1000),strict=True):
        methods = test['results']
        require(test['batch']==batch and test['calls']==8*((1000+batch-1)//batch)
                and set(methods)=={'dense','scalar','ke','grouped'},'image method')
        for trial in methods.values():
            values = trial['ns']
            require(len(values)==8 and min(values)>0 and median(values)==trial['median_ns']
                    and trial['grouped_faster']==sum(y<x for x,y in
                        zip(values,methods['grouped']['ns'],strict=True)), 'timing')


def verify():
    data = {n:read(HERE/(n+'.json')) for n in RESULTS}
    require(all(type(doc['published']) is int and doc['published']==0 for doc in data.values()),
            'publication')
    query = tool('check_kz')
    query['verify']((HERE/'kz.json').read_bytes(),query['expected']())
    peer = tool('report')['stats']
    for name,hits,score in (('kx',949,-2),('ky',1894,-16)):
        require(data[name]['kr']==data['lb']['kr']==query['KR'], 'KR reference')
        for price in (1,4):
            for after in (False,True):
                row = peer(data[name],price,after)['social']['total']
                if not after:
                    require((row['hits']==hits if price==1 else row['score']==score),name)
    rows = data['lb']['rows']
    require(len(rows)==len({(r['s'],r['mode'],r['c'],r['n']) for r in rows})==288,'LB cases')
    for r in rows:
        require(len(r['effects'])==(4 if r['mode']=='kn' else 8)
                and r['effects'][0]==[0,0] and all(0<=g<=10*r['c']-r['base']
                and 0<=b<=r['base'] for g,b in r['effects']), 'LB contrasts')
    for name,expected in [('fashion',(92048,6079,6101)),('kmnist',(87927,5494,5622))]:
        image(data['lc_'+name], data['lf_'+name], expected)
    tool('verify_learning')['verify'](HERE)
    summary = tool('retention')['stats'](data['lj'])
    require(not summary['conditions']['p1']['main'] and not summary['conditions']['p1']['foreign'],
            'LJ acceptance')
    modes = ('all','half','none')
    counts = [sum(i>=0 for r in data['lj']['rows'] if r['t']==0 and r['mode']==mode
                  for i in r['ids']) for mode in modes]
    require(counts==[29,20,22], 'LJ correspondences')
    switch = tool('switch_lk')
    require(data['ll']['lj']==switch['LJ'] and data['lk']==switch['run'](), 'LK replay')
    tool('transitions')['audit'](data['ll'],data['lj'])
    panel = [r for r in data['ll']['rows'] if r['mode']=='all' and r['t']==10]
    repairs = list(map(sum,zip(*(r['latest']['transition'][4:8] for r in panel),strict=True)))
    require(repairs==[3,1,1,14],'LL early repair outcomes')
    print('PT11KX–LL cross-checks OK, 15 result files, 19 early repairs',repairs)


if __name__ == '__main__':
    inventory()
    verify()
    if len(sys.argv)>1:
        archive = Path(sys.argv[1])
        require(sha256(archive.read_bytes()).hexdigest()==read(HERE/'index.json')['kit']['sha256'],
                'LI digest')
        tool('check_li')['check'](archive)
