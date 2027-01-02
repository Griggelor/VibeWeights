"""Replay a lesson without reading the saved heads or the examiner."""
from pathlib import Path
import json
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from vibeweights import growth12 as g
from vibeweights.inquiry12 import Inquiry


def replay(i):
    raw = json.loads((ROOT/'Schalterkurs.json').read_bytes())
    data = raw['data']
    if g.digest(data)!=raw['checksum']:
        raise ValueError('corrupt lesson')
    tr,extra,lines,labels = data['tasks'][i]
    model = Inquiry(tr,extra,lines,data['selector'],seed=63)
    log,checks = [],[]
    while (proposal:=model.preview()) is not None:
        ticket,x = model.issue()
        if x!=proposal[0]:
            raise ValueError('preview changed')
        y = labels.pop(x)
        if proposal[1] is None:
            checks.append((x,y))
        else:
            log.append(f'{len(log)+1:2}  {x} → {y} | erwarteter Nutzen {proposal[1]:.6f}')
        model.reply(ticket,y)
    if (len(log),len(checks))!=(20,4):
        raise ValueError('wrong budget')
    result = model.result()
    for x,y in checks:
        a,b = (g.infer(head,x) for head in result.frozen)
        log.append(f'Kontrolle {x} → {y} | vorher lokal {a} | mit Quellen {b}')
    a,b = result.losses
    j = int(b<a)
    log.append(f'Kontrollfehler lokal {a}/4 | mit Quellen {b}/4')
    log.append('Auswahl nach 24 Antworten: '+('mit Quellen' if j else 'lokal'))
    return dict(log=log,heads=[result.local,result.challenger,j])


if __name__=='__main__':
    print(json.dumps(replay(int(sys.argv[1]))))
