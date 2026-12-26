"""Production profile, process restart, controlled removal of learned regions."""
from copy import deepcopy
import json
import os
from pathlib import Path
import random
import subprocess
import sys
import tempfile
import time

from studio11ay import Studio,ROOT
from study11bc import OUT,parent
from vibeweights.adaptive11bm import Adaptive,RATES
from vibeweights.durable11bm import Durable
from vibeweights.questions11bc import read_policy


def ask(studio,text):
    return studio.handle(dict(op='chat',reader='adaptive',text=text,revision=studio.revision))


def study(folder,seed,phase):
    stream=random.Random(71190+seed)
    x=list(range(1,21,2))
    boundary=(7,13)[seed//2%2]
    studio=Studio(ROOT,folder,questions_only=True)
    _,lesson,anchor=parent()
    studio.adaptive=Durable(anchor,lesson['reader'],read_policy(OUT/'policy.json',anchor),
                            path=folder/'fragen11bm.sqlite3',seed=71015+seed)
    total=0
    for i in range(96):
        t=stream.choice(x)
        halt=bool((t>boundary)^(seed%2)^phase^(stream.random()>=.9))
        positive=i%4==0
        facts={'halt':'0 s' if halt and not positive else 'nie',
               'tempo':'2 m/s' if halt or positive else '0 m/s'}
        result=ask(studio,f'Fahrt zeit {t} s')
        while result['kind']=='missing':
            key=result['field']
            total+=1
            result=ask(studio,f'Angabe {key} {facts.pop(key)}')
        if (result['kind']!='result' or type(result.get('value')) is not int
                or result['value']!=(2*t if positive else 0) or result['updates']!=phase*96+i+1):
            raise AssertionError('training')
    return total,studio


def challenge(folder,mode):
    """No target order, threshold or gold values supplied to this part."""
    app=Studio(ROOT,folder,questions_only=True)
    _,lesson,anchor=parent()
    session=Durable(anchor,lesson['reader'],read_policy(OUT/'policy.json',anchor),
                    path=folder/'fragen11bm.sqlite3')
    if mode=='empty':
        session.policy=Adaptive()
        session.updates=0
    elif mode=='global':
        for b in session.policy.banks.values():
            del b.experts[len(RATES):]
    app.adaptive=session
    fields=[]
    for t in range(2,21,2):
        result=ask(app,f'Fahrt zeit {t} s')
        if result['kind']!='missing' or result['selection']!='adaptive':
            raise AssertionError('question')
        fields.append(result['field'])
    return fields


def trials(folder):
    base=folder/'fragen11bm.sqlite3'
    before=base.read_bytes()
    proc=subprocess.run([sys.executable,'-B',__file__,'--worker',str(folder)],
                        capture_output=True,text=True,check=True,timeout=45,
                        env=dict(os.environ,PYTHONPATH=os.pathsep.join(map(str,[ROOT/'src',ROOT/'scripts']))))
    fields=json.loads(proc.stdout)
    if fields['intact']!=challenge(folder,'restored') or base.read_bytes()!=before:
        raise AssertionError('restart or measurement leakage')
    return fields


def score(folder,fields,seed,phase):
    # Independent reference for the price of every field, including the follow-up.
    results={}
    for mode,requests in fields.items():
        _,lesson,anchor=parent()
        learner=Durable(anchor,lesson['reader'],read_policy(OUT/'policy.json',anchor),
                        path=folder/'fragen11bm.sqlite3')
        if mode=='empty':
            learner.policy=Adaptive()
            learner.updates=0
        if mode=='global':
            for bank in learner.policy.banks.values():
                del bank.experts[len(RATES):]
        answers=0
        for t,key in zip(range(2,21,2),requests,strict=True):
            target='halt' if ((t>((7,13)[seed//2%2]))^(seed%2)^phase) else 'tempo'
            if key not in ('halt','tempo'):
                raise AssertionError('question')
            answer=learner.execute(f'Fahrt zeit {t} s')
            if answer['field']!=key:
                raise AssertionError('restart choice')
            with tempfile.TemporaryDirectory() as td:
                branch=deepcopy(learner)
                branch.profile.path=Path(td)/'trial.sqlite3'
                branch.profile.path.touch(mode=0o600)
                branch.profile.path.write_bytes(learner.profile.path.read_bytes())
                data={'tempo':'0 m/s' if target=='tempo' else '2 m/s',
                      'halt':'0 s' if target=='halt' else 'nie'}
                cost=0
                while answer['kind']=='missing':
                    field=answer['field']
                    answer=branch.execute(f'Angabe {field} {data.pop(field)}')
                    cost+=1
                if (answer['kind']!='result' or type(answer['value']) is not int
                        or answer['value']!=0 or cost!=1+int(key!=target)):
                    raise AssertionError('cost or answer')
                answers+=cost
        results[mode]=dict(answers=answers,first=20-answers)
    return results


def run():
    start=time.monotonic()
    report=[]
    for seed in range(8):
        with tempfile.TemporaryDirectory() as td:
            folder=Path(td)
            for phase in (0,1):
                cost,studio=study(folder,seed,phase)
                fields=trials(folder)
                counts=score(folder,fields,seed,phase)
                b=next(iter(studio.adaptive.policy.banks.values()))
                report.append(dict(seed=seed,phase=phase,training_answers=cost,
                                   regions=len(b.experts)//len(RATES)-1,counts=counts,
                                   questions=fields,profile_bytes=(folder/'fragen11bm.sqlite3').stat().st_size))
            ask(studio,'Widerruf')
            fresh=Studio(ROOT,folder,questions_only=True)
            result=ask(fresh,'Fahrt zeit 6 s')
            if result['updates'] or result['regions']:
                raise AssertionError('revoked')
    summary=[{mode:sum(r['counts'][mode]['first'] for r in report if r['phase']==phase)
              for mode in ('empty','global','intact')} for phase in (0,1)]
    return dict(correct_first=summary,per_phase=80,
                meets=[s['intact']>=max(s['empty'],s['global'])+10 for s in summary],
                profile_resets=8,isolated_restarts=16,series=report,wall_s=round(time.monotonic()-start,3))


if __name__=='__main__':
    if sys.argv[1:2]==['--worker']:
        print(json.dumps({arm:challenge(Path(sys.argv[2]),arm) for arm in ('intact','global','empty')}))
    else:
        print(json.dumps(run(),allow_nan=False))
