"""Export the explicitly selected Gemma-to-Qwen case. Task IDs only for QA."""
from hashlib import sha256
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile

import judge
import package
import retry

NAME = 'VibeWeights-PT12N18.zip'
ORDER = (0,1,8,9,13,12,7,3,2,10,5,6,4)


def cases(i):
    if i<8:
        values = ['0','1','10','12345','999999999999']
    else:
        values = ['a','b','AbC','Hello','Z'*100]
    return judge.exam(i)+[(a,b) for a in values for b in values]


def verify():
    bank,used,added = retry.replay(('gemma','qwen',0))['next','gemma','qwen',0]
    if len(bank)!=13 or used!=28 or [i for i,_ in added]!=[6,4]:
        raise ValueError('different student')
    package.write(bank,NAME,'PT12N18','Anleitung18.txt')
    with tempfile.TemporaryDirectory() as work:
        root = Path(work)/'Schüler ohne Wirt'
        with zipfile.ZipFile(NAME) as z:
            z.extractall(root)
        def run(lines):
            proc = subprocess.run([sys.executable,'-I','-S','-B','-X','utf8','labor.py'],cwd=root,
                input='\n'.join(lines+['ende'])+'\n',encoding='utf8',capture_output=True,timeout=30,check=True)
            return proc.stdout
        def check(tasks,load):
            queries = [(f"{i} {x[0]} {x[1]}",judge.answer(k,x)) for i,k in enumerate(tasks,1)
                       for x in cases(k)]
            out = run((['laden','laden'] if load else [])+[q for q,_ in queries])
            actual = [v.split('Ergebnis ')[1] for v in out.splitlines() if v.startswith('> Ergebnis ')]
            if len(queries)!=61*len(tasks) or actual!=[y for _,y in queries]:
                raise ValueError('wrong exported capability')
        check(ORDER,False)
        lesson = ['lernen wort','apne','sond','haen']
        path = root/'MeineModelle.json'
        out = run([*lesson,'ja','nein','speichern','14 winter sommer'])
        if path.exists() or 'Unbekannter Kopf' not in out:
            raise ValueError('veto bypassed')
        out = run([*lesson,'ja','ja','speichern','14 winter sommer'])
        if not path.exists() or not all(v in out for v in ['feke','iner','Ergebnis wier']):
            raise ValueError('lesson failed')
        check(ORDER+(11,),True)
        check(ORDER,False)
        if 'Unbekannter Kopf' not in run(['14 winter sommer']):
            raise ValueError('unexpected auto-load')
    print(NAME,Path(NAME).stat().st_size,sha256(Path(NAME).read_bytes()).hexdigest())


if __name__=='__main__':
    verify()
