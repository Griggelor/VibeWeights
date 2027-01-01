"""Audit the local PT11LM–LX archive without external datasets or packages."""
import hashlib
import json
from pathlib import Path
import runpy
import statistics

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]


def read(name):
    return json.loads((HERE/(name+'.json')).read_bytes())


def check_files(index):
    for path,entry in index.items():
        p = (ROOT/path).resolve()
        if not p.is_relative_to(ROOT):
            raise ValueError('outside project')
        raw = p.read_bytes()
        if [len(raw),hashlib.sha256(raw).hexdigest()]!=entry:
            raise ValueError('different local file '+path)


def verify():
    index = read('index')
    check_files(index)
    audit = runpy.run_path(str(HERE/'report.py'))['audit']
    counts = [len(audit(read(name),name)) for name in ('lm','lq','lt','lv')]
    for case in read('lp')['cases'].values():
        rows = case['rows']
        for k,r in case['summary'].items():
            times = [v for x in rows[:-1] for v in x['update_us'][k]]
            if (len(times)!=30 or r['max_packet']!=max(x['bytes'][k] for x in rows)
                    or r['max_peak']!=max(x['peak_bytes'][k] for x in rows[:-1])
                    or r['min_median_max_us']!=[min(times),statistics.median(times),max(times)]):
                raise ValueError('LP summary')
    print('PT11LM-LX OK',len(index),'files, panel rows',counts)


if __name__ == '__main__':
    verify()
