"""Learn from four sets of source measurements, without loading a teacher."""
from pathlib import Path
import json
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from vibeweights import growth12 as g
import fragen


def replay(i):
    raw = json.loads((ROOT/'Obstkurs.json').read_bytes())
    data = raw['data']
    if g.digest(data)!=raw['checksum']:
        raise ValueError('corrupt lesson')
    tr,extra,lines,labels = data['tasks'][i]
    params = data['selector']
    rows = [fragen.run(tr,extra,lines,params,labels.__getitem__,m) for m in ('pooled','leader')]
    log = []
    for t,(a,b) in enumerate(zip(rows[0][1],rows[1][1],strict=True),1):
        x,options,j,_ = b
        count = len(set(options))
        chosen = 'gemeinsame Frage' if j==options[0] else 'abweichende Frage'
        log.append(f'{t:2}  {a[0]} | {x} → {labels[x]} | {count} Vorschläge | {chosen}')
    log.append(f'Prognosefehler der sechs Wege im gewichteten Lauf ab Frage fünf {rows[1][2]}')
    return dict(log=log,heads=[r[0] for r in rows])


if __name__=='__main__':
    print(json.dumps(replay(int(sys.argv[1]))))
