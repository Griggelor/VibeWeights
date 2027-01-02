"""Fresh cold reconstruction, real correction and a second process restart."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'docs'/'evidence'/'pt12'/'sleep'))
from study64 import World,c,g,worlds64,save

RUN = """
import sys,json
sys.path.insert(0,'.')
from vibeweights.dream_cycle import World
from vibeweights import growth12 as g
w=World.load(sys.stdin.buffer.read())
if set(sys.modules).intersection({'worlds64','study64','controls64','transfer64'}):
    raise ValueError('external helper')
sys.stdout.buffer.write(w.dump())
"""


def run():
    data = worlds64.cases('learn')
    initial = c.memories()
    w = World(initial)
    questions = []
    first = None
    for i,(name,_,_,pool,_,target) in enumerate(data):
        def answer(x):
            if i==3:
                questions.append((x,target(x)))
            return target(x)
        w.study(name,pool,answer)
        if i==2:
            first = w.programs
    with tempfile.TemporaryDirectory() as work:
        dest = Path(work)/'vibeweights'
        dest.mkdir()
        (dest/'__init__.py').write_text('')
        for name in ('growth12','head12','choice12','paths12','sprout12','dream_ops',
                     'dream_search','dream_read','dream_cycle'):
            shutil.copyfile(ROOT/'src'/'vibeweights'/(name+'.py'),dest/(name+'.py'))
        def restart(model):
            raw = model.dump()
            result = subprocess.run([sys.executable,'-I','-B','-W','error','-c',RUN],
                input=raw,cwd=work,capture_output=True,check=True,timeout=120)
            if result.stdout!=raw or result.stderr:
                raise ValueError('different reconstruction')
            return World.load(result.stdout)
        restored = restart(w)
        x,y = questions[0]
        suffix = restored.correct(data[3][0],x,1-y,revision=2)
        revised = restart(restored)
        if (len(suffix)!=21 or revised.programs!=first or revised.memories!=restored.memories
                or any(revised.concept(k)!=w.concept(k) for k,*_ in data[:3])
                or any(not revised.concept(k).revised for k in suffix)
                or any(revised.memories[k]!=v for k,v in initial.items())):
            raise ValueError('revision leaked across dependency boundary')
        return dict(lessons=len(data),retracted=len(suffix),unchanged_sources=len(initial),
                    before=g.digest(w.memories),after=g.digest(revised.memories),
                    bytes=[len(obj.dump()) for obj in (w,revised)])


if __name__=='__main__':
    report = run()
    print(report)
    save(ROOT/'docs'/'PT12N64_RESTART.json',report)
