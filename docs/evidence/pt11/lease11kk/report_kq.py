"""Paired KQ comparisons with unchanged KL controls, held exams kept separate."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys


def report(folder):
    raw = (folder/'kl.json').read_bytes()
    baseline = json.loads(raw)
    candidate = json.loads((folder/'kq.json').read_bytes())
    if sha256(raw).hexdigest() != candidate['kl']:
        raise ValueError('incompatible KL archive')
    for mode in ('all','half','none'):
        counts, widths, switches = Counter(), Counter(), Counter()
        for school, reference in zip(candidate['schools'],baseline['schools'],strict=True):
            seed = school['seed']
            previous = None
            for t, (cases,stage) in enumerate(zip(school['stages'],reference['stages'],strict=True)):
                methods = cases[mode]
                old = dict(own=stage['own'],joint=stage['joint'],**stage['cases'][mode]['scores'])
                groups = []
                if t in (0,12):
                    groups.append(('early' if not t else 'late',10,0,0))
                if t != 12:
                    groups.append(('stream',2,80 if not t else 0,80))
                for phase, perclass, offset, prior in groups:
                    n = 8*perclass
                    answers = {k:a[1][offset:offset+n] for k,a in methods.items()}
                    answers.update({k:a[1][prior:prior+n] for k,a in old.items()})
                    for k, a in answers.items():
                        for j,(own,p) in enumerate(zip(answers['own'],a,strict=True)):
                            hit = p == j//perclass
                            local = own == j//perclass
                            counts[k,phase,seed] += hit
                            counts[k,phase,'n'] += 1
                            counts[k,phase,'r'] += hit and not local
                            counts[k,phase,'h'] += local and not hit
                degrees = methods['project'][2]
                for deg in degrees:
                    widths[t,min(2,deg)] += 1
                if previous is not None:
                    for before,after in zip(previous,degrees,strict=True):
                        switches['off'] += before > 0 == after
                        switches['on'] += before == 0 < after
                        switches['width'] += after != before and min(after,before)>0
                previous = degrees
        print(mode,'n correct R H net4 early late | project minus arm, W L rest, school deltas')
        def scores(k,phase='stream'):
            return [counts[k,phase,i] for i in range(28100,28108)]
        for k in ('own','quarter','half','kd','full','mutual','single','weaker','raw','project','joint'):
            diff = [x-y for x,y in zip(scores('project'),scores(k),strict=True)]
            n,r,h = (counts[k,'stream',x] for x in ('n','r','h'))
            if (n != 3072 or sum(scores(k)) != sum(scores('own'))+r-h or
                    any(counts[k,x,'n'] != 1280 for x in ('early','late'))):
                raise ValueError('incomplete data')
            print(k,n,sum(scores(k)),r,h,r-4*h,sum(scores(k,'early')),sum(scores(k,'late')),
                  '|',sum(diff),sum(x>0 for x in diff),sum(x<0 for x in diff),sum(sorted(diff)[:-2]),diff)
        print('0,1,many by stage',[[widths[t,x] for x in range(3)] for t in range(13)],dict(switches))


if __name__ == '__main__':
    report(Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).parent)
