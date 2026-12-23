"""Reproduce the observed choices, with tolerance for differing video decoders."""
from documents11bb import D
from study11ba import load,digest
n=load(D/'notes.json')
assert n['layer']=='avg12' and n['chosen']=='local'
assert n['new']['rmse']<1.e-10 and len(n['new']['refused'])==7
r=load(D/'restart.json')
assert r['checkpoint']==digest(D/'extension.json')
assert r['unchanged']==378 and r['previous_joint']==25 and r['joint']==38
assert r['worst']<.03 and r['note_rmse']<1.e-10
assert r['motion_ok']==28 and r['guard']['ok']==18 and r['guard']['false_accept']==2
v=load(D/'networks.json')
assert len(v)==4
for run in v:
    assert len(run['decisions'])==4 and all(s['test']['actual']<.03 for s in run['decisions'])
    assert all(s['equivalent']<1.e-10 for s in run['pairs'])
print('PT11BB isolated restart and outcomes reproduced')
