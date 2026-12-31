"""Paired effects at equal teaching, separately for exams and new lessons."""
from collections import Counter
import json
from pathlib import Path
import sys


def contrast(d):
    return sum(d), sum(x > 0 for x in d), sum(x < 0 for x in d), sum(sorted(d)[:-2]), d


def compute(source, offer):
    stream, exam = Counter(), Counter()
    for entry in source['schools']:
        s = entry['seed'] - 28100
        for t, stage in enumerate(entry['stages']):
            methods = dict(own=stage['own'], joint=stage['joint'], **stage['cases'][offer]['scores'])
            for k, (_, answers) in methods.items():
                for j, (a, b) in enumerate(zip(stage['own'][1], answers, strict=True)):
                    if j >= 96:
                        break
                    if j < 80:
                        record, index, gold = exam, (k,t,s), j//10
                    else:
                        record, index, gold = stream, (k,s), (j-80)//2
                    record[index,'n'] += 1
                    record[index,'r'] += a != gold == b
                    record[index,'h'] += a == gold != b
                    record[index,'ok'] += b == gold
    return stream, exam


def report(source):
    for offer in ('all','half','none'):
        stream, exam = compute(source, offer)
        def totals(k, t=None, field='ok'):
            return [(stream[((k,s),field)] if t is None else exam[((k,t,s),field)]) for s in range(8)]
        def diff(k, other, t=None):
            return [x-y for x,y in zip(totals(k,t),totals(other,t),strict=True)]
        print(offer,'stream n correct R H R-4H | exam before / after and changes w.r.t. local')
        for k in ('own','joint','quarter','half','kd'):
            n,ok,r,h = (sum(totals(k,field=f)) for f in ('n','ok','r','h'))
            if (n != 3072 or ok != sum(totals('own'))+r-h or
                    any(sum(totals(k,t,'n')) != 1280 for t in range(13))):
                raise ValueError('incomplete KL record')
            print(k,n,ok,r,h,r-4*h,'|',sum(totals(k,0)),sum(totals(k,12)),
                  [sum(diff(k,'own',t)) for t in range(13)])
            for t in (0,12):
                print(k,'exam',t,'R H',sum(totals(k,t,'r')),sum(totals(k,t,'h')))
        print('contrast sum schools+ schools- rest differences')
        for k in ('own','quarter','half','joint'):
            print('kd vs',k,contrast(diff('kd',k)))
        early, late = (diff('kd','own',t) for t in (0,12))
        print('early advantage minus late',contrast([x-y for x,y in zip(early,late,strict=True)]))
        for s in range(8):
            trajectory = [diff('kd','own',t)[s] for t in range(13)]
            caught = next((t for t,x in enumerate(trajectory) if x <= 0),None)
            returned = caught is not None and max(trajectory[caught:]) > 0
            print(28100+s,'caught',caught,'returned',returned,trajectory)


if __name__ == '__main__':
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent
    report(json.loads((folder/'kl.json').read_bytes()))
