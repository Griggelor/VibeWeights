"""Portable integrity check and rehearsal of 32 follow-up decisions per available snapshot."""
from pathlib import Path
import json,sys
from hashlib import sha256
from vibeweights.life11ay import Life,Materials
from vibeweights.campus11au import read,seal


def verify(root):
    data=Materials(root/'data')
    manifest=root/'manifest.json'
    if manifest.exists():
        for name,digest in json.loads(manifest.read_text(encoding='utf-8')).items():
            f=root/name
            if not f.resolve().is_relative_to(root.resolve()) or sha256(f.read_bytes()).hexdigest()!=digest:
                raise ValueError('Datei weicht ab '+name)
    rows=json.loads((root/'data/catalog.json').read_text(encoding='utf-8'))
    for key,r in rows.items():
        name=f"{r['seed']}-{r['mode']}"
        if key!=name+'-'+str(r['step']):
            raise ValueError('Ungültiger Eintrag')
        m,a=read(root/'data/states'/(key+'.npz'),r['token'])
        model=Life.restore(data,m,a)
        if seal(*model.export())!=r['token'] or model.plan.t!=r['step'] or model.seed!=r['seed']:
            raise ValueError('Ladefehler '+key)
        evidence=root/'reports'/(name+'.json')
        if not evidence.exists():
            evidence=root/'docs/evidence/pt11/studio11ay'/(name+'.json')
        entry=next(v for v in json.loads(evidence.read_text(encoding='utf-8'))['stages'] if v['step']==model.plan.t)
        if entry['token']!=r['token']:
            raise ValueError('Falscher Ausgangspunkt')
        if '--steps' in sys.argv:
            for _ in range(32):
                model.step()
            if seal(*model.export())!=entry['next']:
                raise ValueError('Abweichende Fortsetzung '+key)
        print(key,'OK',flush=True)


if __name__=='__main__':
    verify(Path(__file__).resolve().parents[1])
