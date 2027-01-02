"""Optional live private learning from saved contrasts and teaching feedback."""
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from vibeweights import sprout12 as z, growth12 as g


def lesson(i,mode):
    raw = json.loads((ROOT/'Kurs.json').read_bytes())
    if g.digest(raw['data'])!=raw['checksum']:
        raise ValueError('corrupt lesson')
    data = raw['data']
    tr,extra,signals,labels = data['tasks'][i]
    params = data['selector']
    obj = z.Growth(tr,extra,signals,params)
    trace,models = [],[]
    for t in range(1,25):
        key,x = obj.issue()
        y = labels[x]
        if mode=='korrektur' and t==5:
            error = key,y
            y = 1-y
            trace.append('Ein falsches Urteil wird eingespeist.')
        obj.reply(key,y)
        if t==7:
            obj = z.Growth.load(obj.dump(),tr,extra,params)
            trace.append('Neustart ohne Wirtswerte.')
            if mode=='korrektur':
                obj.reply(*error,revision=2)
                trace.append('Urteil 5 berichtigt. Die gestellten Fragen bleiben erhalten.')
        state = obj.contest()
        if t in (8,24):
            models.append(state.head)
        if state.winner==0 and obj.decision().head:
            route = ('eigener Weg','gemeinsamer Weg','Quelle 1','Quelle 2','Quelle 3','Quelle 4')[obj.decision().winner]
        else:
            route = ('fester Vorrat','Mutation','linear','Paarmerkmale')[state.winner]
        trace.append(f'{t:2}  {x} → {y} | {route} | bisherige Prognosefehler {state.mistakes}')
    return dict(log=trace,heads=models)


if __name__=='__main__':
    print(json.dumps(lesson(int(sys.argv[1]),sys.argv[2])))
