"""Measured cold-process formal DL1 slice. Host annotations, no LLM inference."""
import argparse
import itertools
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from vibeweights.abi import ContractError
from vibeweights.knowledge import KnowledgeLedger, Access
from vibeweights.dialogue_learning import DialogueLearning, pin, verbalize_recall


def write(path,value):
    Path(path).write_text(json.dumps(value,ensure_ascii=False,sort_keys=True,indent=2,allow_nan=False)+'\n')


def load(path):
    return json.loads(Path(path).read_text())


def plan():
    # Fixed independent test queries. Neither transitive answer is stated in the input turns.
    return [{'session':f'case-{i}', 'nodes':list(range(4*i+1,4*i+5))} for i in range(4)]


def dlg(k,case):
    return DialogueLearning(k,Access('research-user'),scope='private:research-user',session=case['session'])


def oracle(nodes,edges,q):
    # Independent exhaustive enumeration of all consistent orders (not either graph algorithm).
    valid=[]
    for order in itertools.permutations(nodes):
        rank={x:i for i,x in enumerate(order)}
        if all(rank[a]<rank[b] for a,b in edges):valid.append(rank)
    return bool(valid) and all(rank[q[0]]<rank[q[1]] for rank in valid)


def add(d,slot,a,b,text,expected=None):
    t=d.turn('turn-'+slot+'-'+str(a)+'-'+str(b),'user',text)
    return d.annotate(slot,a,b,turns=(t.id,),category='assumption',expected=expected)


def cold(d,q):
    result=d.recall(*q)
    if result['record'] is not None:
        assert result['status']=='VERIFIED_CONDITIONAL'
        assert [x[1] for x in result['environment']['memory_trace']]==[1,2]
        assert result['environment']['memory_trace'][-1][2]==result['record']
    return {'query':q, 'answer':result, 'text':verbalize_recall(result)}


def no_recompute(*args):
    raise AssertionError('cold recall must not recompute the relation')


def learn(w):
    cases=load(w/'plan.json'); metadata=[]; transcript=[]
    with KnowledgeLedger(w/'frozen.sqlite') as k:
        for c in cases:dlg(k,c)
    with KnowledgeLedger(w/'dialogue.sqlite') as k:
        for c in cases:
            a,b,z,t=c['nodes']; d=dlg(k,c)
            texts=[f'Für dieses Beispiel nehmen wir an: {a} kommt vor {b}.',
                   f'Ergänzung: {b} kommt vor {z}.',f'Und {z} kommt vor {t}.']
            ax=[add(d,str(i),*edge,text) for i,(edge,text) in enumerate(zip([(a,b),(b,z),(z,t)],texts))]
            guess=f'Ich vermute: {t} kommt vor {a}.'
            turn=d.turn('guess','assistant',guess); h=d.annotate('guess',t,a,turns=(turn.id,))
            pref=f'Mir wäre {t} vor {b} lieber.'
            turn=d.turn('preference','user',pref); p=d.annotate('preference',t,b,turns=(turn.id,),category='preference')
            assert h.status=='HYPOTHESIS' and p.status=='OBSERVED'
            metadata.append({'session':c['session'],'axioms':[r.id for r in ax],'hypothesis':h.id,'preference':p.id})
            transcript.append({'session':c['session'],'texts':texts+[guess,pref]})
        # Matched ablation: same raw turns and formal premises, no persisted derivations.
        with KnowledgeLedger(w/'premise-only.sqlite') as target:k.db.backup(target.db)
        for c,m in zip(cases,metadata):
            a,b,z,t=c['nodes']; d=dlg(k,c); edges=[(a,b),(b,z),(z,t)]; m['initial']=[]
            for i,q in enumerate(((a,z),(a,t))):
                assert oracle(c['nodes'],edges,q) and q not in edges
                r=d.derive(c['session']+'-initial-'+str(i),*q); assert r['record'] is not None
                m['initial'].append(r)
            assert d.derive(c['session']+'-unsupported',t,a)['record'] is None
    write(w/'transcript-only.json',transcript);write(w/'learn.json',metadata)


def recall_before(w):
    cases=load(w/'plan.json'); meta=load(w/'learn.json'); raw=load(w/'transcript-only.json'); rows=[]
    original=DialogueLearning._verify;DialogueLearning._verify=staticmethod(no_recompute)
    try:
        with KnowledgeLedger(w/'dialogue.sqlite') as k, KnowledgeLedger(w/'frozen.sqlite') as f, KnowledgeLedger(w/'premise-only.sqlite') as p:
            for c,m,texts in zip(cases,meta,raw):
                a,b,z,t=c['nodes'];d=dlg(k,c)
                for q,r in zip(((a,z),(a,t)),m['initial']):
                    answer=cold(d,q);assert answer['answer']['record']==r['record']
                    # Text-only direct retrieval control; not a reasoning-model baseline.
                    literal=any(f'{q[0]} kommt vor {q[1]}' in s for s in texts['texts'])
                    frozen=cold(dlg(f,c),q);ablation=cold(dlg(p,c),q)
                    assert not literal and frozen['answer']['record'] is None and ablation['answer']['record'] is None
                    rows.append({'session':c['session'],'answer':answer,'frozen':frozen,'premise_only':ablation,'literal_chatlog_match':literal})
    finally:DialogueLearning._verify=staticmethod(original)
    write(w/'before.json',rows)


def correct(w):
    cases=load(w/'plan.json');meta=load(w/'learn.json');rows=[]
    with KnowledgeLedger(w/'dialogue.sqlite') as k:
        for c,m in zip(cases,meta):
            a,b,z,t=c['nodes'];d=dlg(k,c)
            correction=add(d,'0',t,a,f'Korrektur der ersten Annahme: Stattdessen kommt {t} vor {a}.',expected=m['axioms'][0])
            edges=[(t,a),(b,z),(z,t)];old=[];new=[]
            for q,r in zip(((a,z),(a,t)),m['initial']):
                assert not oracle(c['nodes'],edges,q)
                try:k.current_verified(r['record'],d.access)
                except ContractError:pass
                else:raise AssertionError('legacy ledger did not invalidate old proof')
                assert k.read(r['record'],d.access).values==q
                old.append(r['record'])
            for i,q in enumerate(((b,a),(z,a))):
                assert oracle(c['nodes'],edges,q) and q not in edges
                r=d.derive(c['session']+'-corrected-'+str(i),*q);assert r['record'] is not None;new.append(r)
            rows.append({'session':c['session'],'correction':correction.id,'invalidated':old,'new':new})
    write(w/'corrections.json',rows)


def recall_after(w):
    cases=load(w/'plan.json');meta=load(w/'corrections.json');rows=[]
    DialogueLearning._verify=staticmethod(no_recompute)
    with KnowledgeLedger(w/'dialogue.sqlite') as k:
        for c,m in zip(cases,meta):
            a,b,z,t=c['nodes'];d=dlg(k,c)
            old=[cold(d,q) for q in ((a,z),(a,t))];new=[cold(d,q) for q in ((b,a),(z,a))]
            assert all(x['answer']['record'] is None for x in old)
            assert [x['answer']['record'] for x in new]==[r['record'] for r in m['new']]
            rows.append({'session':c['session'],'invalidated':old,'current':new})
        assert k.db.execute('PRAGMA quick_check').fetchall()==[('ok',)]
    write(w/'after.json',rows)


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',type=Path,required=True);p.add_argument('--phase',choices=('learn','recall_before','correct','recall_after'));a=p.parse_args();w=a.output.resolve()
    if a.phase:
        globals()[a.phase](w);return
    w.mkdir(parents=True,exist_ok=False);write(w/'plan.json',plan())
    for phase in ('learn','recall_before','correct','recall_after'):
        subprocess.run([sys.executable,str(Path(__file__).resolve()),'--output',str(w),'--phase',phase],check=True)
    before=load(w/'before.json');after=load(w/'after.json');learned=load(w/'learn.json');corrections=load(w/'corrections.json')
    report={'contract':'dev243-formal-dialogue-component-v1','status':'COMPLETED','formal_component_pass':True,'full_dl1_pass':False,
            'plan_sha256':pin(plan()),'dialogue_sessions':len(plan()),'initial_derived_insights':sum(len(m['initial']) for m in learned),
            'cold_initial_recall_correct':sum(x['answer']['answer']['record'] is not None for x in before),
            'frozen_recall_correct':sum(x['frozen']['answer']['record'] is not None for x in before),
            'premise_only_recall_correct':sum(x['premise_only']['answer']['record'] is not None for x in before),
            'literal_chatlog_direct_matches':sum(x['literal_chatlog_match'] for x in before),
            'corrections':len(corrections),'invalidated_old_recall_correct':sum(x['answer']['record'] is None for c in after for x in c['invalidated']),
            'new_derived_insights':sum(len(c['new']) for c in corrections),'cold_corrected_recall_correct':sum(x['answer']['record'] is not None for c in after for x in c['current']),
            'cold_recall_processes':2,'reasoning_recomputation_in_cold_recall':False,'original_text_in_recall_prompt':False,
            'teacher_calls':0,'weight_updates':0,'annotation_source':'explicit host annotations of constructed dialogue turns',
            'control_scope':'direct recall without fresh reasoning; literal chatlog only is not a reasoning model comparison',
            'evidence_sha256':pin([learned,before,corrections,after])}
    write(w/'report.json',report);print(json.dumps(report,indent=2))


if __name__=='__main__':main()
