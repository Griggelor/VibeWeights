"""One fixed transfer protocol. The score sheets and teachers stay in this process."""
from pathlib import Path
import tempfile,subprocess,sys,shutil,json,hashlib,base64,zlib
import numpy as np
from documents11bb import D
from study11ba import D as BA, ROOT,load,write,digest
from evaluate11ba import examination
from networks11bb import run,NeuronReader,matrices,rmse
from motion11bb import movie
from notes11bb import experiment,reference,states
from studio11ay import Studio
from vibeweights.child11ba import Child
from vibeweights.compiler11bb import decision,calibrate,note,measurement,series

SEEDS=range(18100,18104)


def isolated(request):
    with tempfile.TemporaryDirectory() as name:
        work=Path(name)
        for f in (BA/'protected.json',D/'extension.json',ROOT/'scripts/lab11bb.py',
                  ROOT/'src/vibeweights/child11ba.py',ROOT/'src/vibeweights/compiler11bb.py'):
            shutil.copyfile(f,work/f.name)
        assert len(list(work.iterdir()))==5
        p=subprocess.run([sys.executable,'-I','-S','-B','-X','utf8','lab11bb.py','--worker'],
             cwd=work,input=json.dumps(request),text=True,capture_output=True,timeout=90,env={})
        if p.returncode:
            raise RuntimeError(p.stderr[:650])
        return json.loads(p.stdout)


def calibrate_ask(child,questions,offset):
    events=[decision(child,t,0) for t in questions['calibration']+questions['reject_cal']]
    truth=[j<len(questions['calibration']) and i==offset+j for j,(_,i,v) in enumerate(events)]
    return calibrate([v for _,_,v in events],truth)


def extra_notes(rule):
    templates=['Die {}-Messung liefert {}. Die symmetrische Verwechslung liegt bei {} %.',
               '{} Prozent symmetrische Anzeigefehler wirken auf den Ausgang {} der Achse {}.']
    rows=[]
    for a in 'XYZ':
        for s in ('Plus','Minus'):
            for r in (7,17,27,37):
                for t in (templates[0].format(a,s,r),templates[1].format(r,s,a)):
                    rows.append(dict(text=t,axis=a,sign=s,rate=r))
    c=[note(row['text'],rule) for row in rows]
    x=states(np.random.default_rng(12883),256)
    value=np.array([[measurement(w,v) for v in x] for w in c])
    rejected=[]
    for t in ['W Messung Plus 5 %','X oder Y Plus 5 %','X nicht Plus 10 %','X Plus 7',
              'X Plus Minus 7 %','X Plus','Y Minus 73 %']:
        try:
            note(t,rule)
        except ValueError:
            rejected.append(t)
    return dict(n=len(c),rmse=rmse(value-reference(rows,x)),refused=rejected)


def main():
    old=Child.load(BA/'protected.json')
    offset=len(old.names)-len(load(BA/'quantum.json'))
    start=digest(BA/'protected.json')
    known=[int(i)-offset for i in old.skills]
    questions=load(D/'language.json')
    threshold=calibrate_ask(old,questions,offset)
    reader=NeuronReader()
    runs=[]
    for seed in SEEDS:
        own,trace=run(seed,reader,known)
        runs.append(trace)
        if seed==SEEDS[0]:
            extra={str(i+offset):c.tolist() for i,c in own.items()}
    content=zlib.decompress(base64.b64decode((D/'layers.z64').read_bytes()))
    if hashlib.sha256(content).hexdigest()!='37ab3a7554add1359d44918688f0b9ca09bd30ede45e9382c927f92e75e5f3a0':
        raise ValueError('encoder cache')
    documents,rule,notes,xyz,targets=experiment(json.loads(content))
    documents['new']=extra_notes(rule)
    studio=Studio(ROOT)
    assert studio.row['token']==old.parent
    info,memory,future,positions=movie(studio.model)
    extension=dict(format='PT11BB-1',anchor=start,threshold=threshold,additional=extra,
                   conventions={str(i+offset):('angles' if i in (0,1,2,4,5,9,11) else 'strength')
                                for i in range(len(old.names)-offset)},reader=rule,notes=notes.tolist(),motion=memory,
                   caution={str(i):info['times'][i] for i in info['feedback']['asked']})
    write(D/'extension.json',extension)
    # From here on no training occurs. Checks never supply labels to the worker.
    texts,labels=examination()
    more=load(BA/'followup.json')
    texts+=more['old']+more['quantum']
    expected=load(BA/'followup-results.json')['runs'][0]['predictions']['restart']
    challenge=questions['exam']+questions['reject']
    rng=np.random.default_rng(33987)
    points=np.vstack([np.random.default_rng(69232).uniform(-1,1,(48,2)),rng.uniform(-1,1,(1024,2)),
                      np.stack(np.meshgrid(*[np.linspace(-1,1,9)]*2),-1).reshape(-1,2)])
    restored=isolated(dict(texts=texts,points=points.tolist(),states=xyz.tolist(),future=future.tolist(),challenge=challenge))
    assert restored['labels']==expected and digest(BA/'protected.json')==start
    exact=matrices(points)
    values=np.stack([restored['nums'][str(i+offset)] for i in range(exact.shape[1])],1)
    err=values-exact
    for i in old.skills:
        assert np.allclose(values[:,int(i)-offset],[old.calculate(int(i),*p) for p in points],rtol=0,atol=1.e-12)
    def joint(pred,rows,begin,prior):
        return sum(int(i==j and (not prior or str(i) in old.skills)
                    and abs(err[k+begin,j-offset])<.03) for k,(i,j) in enumerate(zip(pred,rows,strict=True)))
    def decisions(events):
        right=wrong=asks=unknown=0
        for j,(action,slot,_) in enumerate(events):
            if action!='answer':
                asks+=1
                continue
            if j>=len(questions['exam']):
                unknown+=1
            elif slot==offset+j%12 and abs(err[48+j,slot-offset])<.03:
                right+=1
            else:
                wrong+=1
        return dict(ok=right,wrong=wrong,false_accept=unknown,abstain=asks)
    legacy_choices=[decision(old,t,threshold) for t in texts[288:336]]
    guarded=[(i,j,m) for i,(act,j,m) in enumerate(legacy_choices) if act=='answer']
    results=dict(guarded_legacy=dict(answered=len(guarded),
                 correct=sum(int(j==labels[288+i] and abs(err[i,j-offset])<.03) for i,j,m in guarded)),
                 parent=start,checkpoint=digest(D/'extension.json'),bytes=(D/'extension.json').stat().st_size,
      threshold=threshold,old_routes=len(expected),unchanged=sum(a==b for a,b in zip(restored['labels'],expected)),
      previous_joint=joint(expected[288:336],labels[288:],0,True),joint=joint(expected[288:336],labels[288:],0,False),
      per_head=np.sqrt((err[48:]**2).mean(0)).tolist(),worst=float(np.max(abs(err[48:]))),
      forced=decisions([('answer',i,m) for _,i,m in restored['actions']]),guard=decisions(restored['actions']),
      decisions=restored['actions'],motion_ok=int((abs(np.array(restored['sensor'])-positions)<=.001).sum()),
      note_rmse=rmse(restored['notes']-targets))
    for name,obj in [('networks',runs),('notes',documents),('trip',info),('restart',results)]:
        write(D/(name+'.json'),obj)
    print({k:v for k,v in results.items() if k not in ('decisions','per_head')},flush=True)
    print('Extra',documents['new'])


if __name__=='__main__':
    main()
