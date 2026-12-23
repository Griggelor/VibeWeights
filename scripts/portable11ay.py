"""Bundle the runtime, trained states, licensed sources and local application."""
from pathlib import Path
import argparse,zipfile,json,hashlib
ROOT=Path(__file__).resolve().parents[1]
MODULES=['__init__','campus11au','ground11av','workshop11ax','review11ax','transfer11ax',
         'search11ax','page11ax','life11ay','motion11ay','ear11ay','dialog11ay','language11az','qwen11az','child11ba','compiler11bb','dialog11bb']


def assemble(runtime,credit,dest):
    members={'LICENSE':ROOT/'LICENSE','FSDD-README.md':credit}
    for filename in ['Start.cmd','4B-einrichten.cmd','QWEN-LICENSE.txt','start.sh','ANLEITUNG.txt']:
        members[filename]=ROOT/'studio'/filename
    for filename in ['index.html','ui.js','style.css']:
        members['studio/'+filename]=ROOT/'studio'/filename
    for filename in ['studio11ay.py','verify11ay.py','install11az.py']:
        members['scripts/'+filename]=ROOT/'scripts'/filename
    for name in MODULES:
        path='src/vibeweights/'+name+'.py'
        members[path]=ROOT/path
    for prefix,folder in [('runtime',runtime),('reports',ROOT/'docs/evidence/pt11/studio11ay')]:
        for f in folder.rglob('*'):
            if f.is_file() and '__pycache__' not in f.parts:
                members[prefix+'/'+f.relative_to(folder).as_posix()]=f
    for name in ('digits.npz','speech.npz','Fahrstrecke.mp4','catalog.json'):
        members['data/'+name]=ROOT/'data'/name
    for file in ('tokenizer.json','routes.npz'):
        members['data/language/'+file]=ROOT/'data/language'/file
    members['data/protected.json']=ROOT/'docs/evidence/pt11/assimilation11ba/protected.json'
    members['data/extension.json']=ROOT/'docs/evidence/pt11/compiler11bb/extension.json'
    rows=json.loads(members['data/catalog.json'].read_text(encoding='utf-8'))
    if len(rows)!=32 or not (runtime/'python.exe').is_file():
        raise ValueError('incomplete package')
    for key in rows:
        path='data/states/'+key+'.npz'
        members[path]=ROOT/path
    for i in range(1,10):
        path=f'data/clips/{i}.wav'
        members[path]=ROOT/path
    manifest={}
    with zipfile.ZipFile(dest,'x',zipfile.ZIP_DEFLATED,compresslevel=5) as z:
        for name,f in sorted(members.items()):
            b=f.read_bytes()
            if name.endswith('.cmd'):
                b=b.replace(b'\r\n',b'\n').replace(b'\n',b'\r\n')
            if name=='start.sh':
                b=b.replace(b'\r\n',b'\n')
            manifest[name]=hashlib.sha256(b).hexdigest()
            z.writestr(name,b)
        z.writestr('manifest.json',json.dumps(manifest,indent=1))
    with zipfile.ZipFile(dest) as z:
        if z.testzip() is not None:
            raise ValueError('archive verification failed')
    print(len(manifest),dest.stat().st_size,hashlib.sha256(dest.read_bytes()).hexdigest())


if __name__=='__main__':
    a=argparse.ArgumentParser()
    for arg in ('runtime','credit','dest'):
        a.add_argument(arg,type=Path)
    p=a.parse_args()
    assemble(p.runtime,p.credit,p.dest)
