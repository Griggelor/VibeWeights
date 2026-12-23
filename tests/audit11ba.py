"""Reproduction tolerates harmless floating differences, never changed decisions."""
import json,subprocess
from study11ba import D,ROOT,load,digest
for name in ['decisions','results','followup-results']:
    file=D/(name+'.json')
    before=json.loads(subprocess.check_output(['git','show','HEAD:'+file.relative_to(ROOT).as_posix()]))
    after=load(file)
    if name=='decisions':
        for a,b in zip(before,after,strict=True):
            for field in ('questions','random_questions'):
                assert [(x['index'],x['teacher']) for x in a[field]]==[(x['index'],x['teacher']) for x in b[field]]
            assert [(x['slot'],x['chosen']) for x in a['physics']]==[(x['slot'],x['chosen']) for x in b['physics']]
    else:
        for a,b in zip(before['runs'],after['runs'],strict=True):
            for k in (['language','joint','restored'] if name=='results' else ['metrics','predictions']):
                assert a[k]==b[k],(name,k)
            if name=='results':
                assert b['physics']['success']==8
                for item in b['physics']['per_skill'].values():
                    assert abs(item['original']-item['comparable'])<1.e-9
                    assert item['worst']<.0001
assert digest(D/'protected.json')==load(D/'followup-results.json')['sha256']
print('PT11BA reproduced all choices and scored classifications')
