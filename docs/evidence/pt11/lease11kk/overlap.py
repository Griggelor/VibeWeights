"""Count distinct KW effects and reconcile every school against original KS totals."""
from hashlib import sha256
import json
from pathlib import Path
import runpy
import sys

KS = runpy.run_path(str(Path(__file__).with_name('report_ks.py')))


def report(folder):
    table = KS['read'](folder)
    source = json.loads((folder/'kw.json').read_bytes())
    if (source['schema'] != 'vw-unique-1' or type(source['published']) is not int
            or source['published']!=0 or source['ks']!=sha256((folder/'ks.json').read_bytes()).hexdigest()):
        raise ValueError('incompatible KW record')
    totals = [[0]*16 for _ in range(6)]
    for seed,school in zip(KS['SCHOOLS'],source['schools'],strict=True):
        if school['seed']!=seed:
            raise ValueError('unexpected school')
        for i,(counts,total) in enumerate(zip(school['counts'],totals,strict=True)):
            if (len(counts)!=16 or any(type(x) is not int or x<0 for x in counts)
                    or sum(counts)!=192
                    or sum(counts[8:])!=sum(table[seed,t,'all']['own'] for t in range(12))):
                raise ValueError('invalid KW counts')
            for j,mode in enumerate(KS['MODES'][:3]):
                assigned = [x['effects'][x['picks'][i]] for x in KS['stream'](table,seed,mode)]
                for b in (0,1):
                    derived = sum(counts[8*b+k] for k in range(8) if k & (1<<j))
                    if derived!=sum(pair[b] for pair in assigned):
                        raise ValueError('unequal marginal')
            for k,n in enumerate(counts):
                total[k] += n
    for i,counts in enumerate(totals):
        for label,group in [('repairs',counts[:8]),('harms',counts[8:])]:
            numbers = [sum(n for k,n in enumerate(group) if k.bit_count()==b) for b in (1,2,3)]
            events = sum(k.bit_count()*n for k,n in enumerate(group))
            print((1,4)[i//3],KS['SELECTORS'][i%3],label,events,sum(numbers),numbers,group)


if __name__ == '__main__':
    report(Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).parent)
