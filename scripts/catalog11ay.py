"""Build the portable, self-contained data folder. No files are read from the network."""
import argparse,shutil,json
from pathlib import Path
from vibeweights.campus11au import read


def build(data,states,sounds,out):
    saved=out/'states'
    saved.mkdir(parents=True,exist_ok=True)
    (out/'clips').mkdir(exist_ok=True)
    for name in ['digits.npz','speech.npz']:
        shutil.copyfile(data/name,out/name)
    for i in range(1,10):
        shutil.copyfile(sounds/f'{i}_yweweler_1.wav',out/f'clips/{i}.wav')
    rows={}
    for path in sorted(states.glob('*.json')):
        if path.stem.split('-')[-1] not in ('free','cycle'):
            continue
        r=json.loads(path.read_text(encoding='utf-8'))
        for stage in r['stages']:
            file=stage['file']
            key=f"{r['seed']}-{r['mode']}-{stage['step']}"
            if file!=key+'.npz':
                raise ValueError('state name')
            read(states/file,stage['token'])
            shutil.copyfile(states/file,saved/file)
            rows[key]=dict(seed=r['seed'],mode=r['mode'],step=stage['step'],token=stage['token'],
                label=('Frei' if r['mode']=='free' else 'Zyklisch')+' · '+str(stage['step']),
                parent=r['parent'],date='23.12.2026')
    (out/'catalog.json').write_text(json.dumps(rows,ensure_ascii=False,indent=1),encoding='utf-8')


if __name__=='__main__':
    a=argparse.ArgumentParser()
    for arg in ('data','states','sounds','out'):
        a.add_argument(arg,type=Path)
    p=a.parse_args()
    build(p.data,p.states,p.sounds,p.out)
