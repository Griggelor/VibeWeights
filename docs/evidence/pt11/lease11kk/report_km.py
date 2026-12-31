"""Count paired differences by school, not by repeated use of each lesson."""
from collections import Counter
import json
from hashlib import sha256
from pathlib import Path
import sys


def report(folder):
    source = json.loads((folder/'km.json').read_bytes())
    if source['kl'] != sha256((folder/'kl.json').read_bytes()).hexdigest():
        raise ValueError('incompatible KL archive')
    for rule in ('kd','quarter','half'):
        for delay in (0,2,None):
            for offer in (None,'all','half','none','fall','rise'):
                if offer and (rule != 'kd' or delay is not None):
                    continue
                totals = Counter()
                for s in source['schools']:
                    for e in s['episodes']:
                        if (e['rule'] != rule or delay is not None and delay != e['delay']
                                or offer and e['offer'] != offer):
                            continue
                        for k, (values, reasons) in e['arms'].items():
                            n, ok, r, h, missed, saved, checks, probes, uses = values
                            if (checks != probes+uses or n != 192 or reasons[-1] != 'withdrawn'
                                    or ok-r+h != e['arms']['local'][0][1]
                                    or ok+missed-saved != e['arms']['always'][0][1]):
                                raise ValueError('inconsistent KM accounting')
                            for i,x in enumerate(values):
                                totals[k,i] += x
                            totals[k,s['seed'],'paid64'] += 64*(r-h)-checks
                def delta(k, seed):
                    return (totals['learned',seed,'paid64'] - totals[k,seed,'paid64'])/64
                print(rule,delay,offer,'n ok R H missed saved checks probes uses paid paid4 | learned vs arm, wins losses rest')
                for k in ('learned','always','doubling','local','fixed_1','fixed_2','fixed_4'):
                    data = [totals[k,i] for i in range(9)]
                    n, ok, r, h, missed, saved, checks, probes, uses = data
                    if n != 3072*(1 if offer else 5)*(2 if delay is None else 1):
                        raise ValueError('incomplete KM exposures')
                    d = [delta(k,s) for s in range(28100,28108)]
                    print(k,*data,r-h-checks/64,r-4*h-checks/64,'|',
                          sum(d),sum(x>0 for x in d),sum(x<0 for x in d),sum(sorted(d)[:-2]))
                    if not offer and rule == 'kd' and k != 'learned':
                        print('school',d)


if __name__ == '__main__':
    report(Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).parent)
