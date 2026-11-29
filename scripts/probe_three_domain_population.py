"""dev67: three real competencies, seven mixtures, shared native impulse."""
import argparse
import gc
import json
import random
from pathlib import Path
from time import perf_counter
from vibeweights.coalition import Cooperation
from vibeweights.qwen3_fragments import MODEL_ID,REVISION,extract,FragmentStore,_hash,_write
from vibeweights.fragment_adapters import FrozenPrefix,FragmentCompetence,fit_experiment
from vibeweights.fragment_multiport import pack_ports,MultiPortFragmentCore,MultiPortMemo
from vibeweights.social_learning import SocialFragmentCore,SocialPopulation
from vibeweights.latent_impulse import LatentImpulse,fit_impulse
from probe_real_fragment_social import ARMS
from probe_broader_competence import datasets,relation_cases
from probe_native_readout import fresh
from probe_readout_robustness import assess

# The evaluator authors task requests; only native instruction features
# enter the experimental latent heads. Mask bits are not routing features.
GOALS=((0,),(1,),(2,),(0,1),(0,2),(1,2),(0,1,2))
PHRASES=[
 ('sentiment of text one','whether text two is a question','whether the relation in text three follows'),
 ('the first writer’s attitude','inquiry status of the second passage','validity of the third spatial claim'),
 ('positive or negative appraisal in A','question versus assertion in B','entailment of the spatial statement in C'),
 ('emotional polarity of the opening excerpt','interrogative form of the middle excerpt','consistency of the final relation'),
 ('approval in the initial message','whether the middle message seeks an answer','whether the last claim is implied by its premise'),
 ('the favorable or unfavorable evaluation in passage one','whether passage two asks or states','the correctness of the inverse relation in passage three')]
HELD_PHRASES=[
 ('how approving the first account is','whether the second utterance requests information','whether the closing spatial assertion is supported'),
 ('affective assessment in the opening passage','communicative function of the next passage','logical agreement of the final spatial pair'),
 ('the polarity of the appraisal in the initial text','whether the middle statement is interrogative','truth of the relation given in the final text'),
 ('satisfaction or discontent in the earliest message','inquiry or declaration in the intervening message','whether the last spatial conclusion is warranted')]
TRAIN_INSTRUCTIONS=[['Report '+ ' and '.join(row[i] for i in g)+'.' for row in PHRASES] for g in GOALS]
HELD_INSTRUCTIONS=[['Determine '+ ' together with '.join(row[i] for i in g)+'.' for row in HELD_PHRASES] for g in GOALS]
HELD_TEXTS=[
 [('The luthier repaired the cello with astonishing skill.',1),('The luthier left the cello in dreadful condition.',0),
  ('The sunrise excursion was extraordinarily rewarding.',1),('The sunrise excursion was an absolute ordeal.',0),
  ('The renovated reading room is wonderfully welcoming.',1),('The renovated reading room is cold and unwelcoming.',0),
  ('The embroidered curtains look magnificent.',1),('The embroidered curtains look dreadful.',0)],
 [('When will the engraver finish the plaque?',1),('The engraver will finish the plaque next week.',0),
  ('Who collected the empty seed trays?',1),('The gardener collected the empty seed trays.',0),
  ('Can we take the smaller rowing boat?',1),('We took the smaller rowing boat.',0),
  ('Which cabinet contains the glass jars?',1),('The upper cabinet contains the glass jars.',0)],
 relation_cases([
 ('The ivory figurine is above the blue cushion.','The blue cushion is below the ivory figurine.','The blue cushion is above the ivory figurine.'),
 ('The silver spoon is left of the clay pitcher.','The clay pitcher is right of the silver spoon.','The clay pitcher is left of the silver spoon.'),
 ('The wooden stool is below the copper lantern.','The copper lantern is above the wooden stool.','The copper lantern is below the wooden stool.'),
 ('The green toolbox is right of the white bucket.','The white bucket is left of the green toolbox.','The white bucket is right of the green toolbox.')])]
class Distractor:
    id='e3';output_width=3;artifact_sha256=_hash({'contract':'constant-reference-v1','value':[0.,0.,3.]})
    def logical_workload(self,payload):return {'source':None,'segments':[],'blocks':0,'readout_macs':0}
    def contribute(self,payload):return (0.,0.,3.)

def task(goal,examples):
    target=tuple(float(2*y-1) if i in GOALS[goal] else 0. for i,(_,y) in enumerate(examples))
    def oracle(value):
        error=sum(abs(a-b) for a,b in zip(value,target))
        return value==target,max(-1.,1.-error/2.)
    return pack_ports([x for x,_ in examples]),oracle

def summaries(rows):
    return {'cases':len(rows),'passed':sum(r['verified'] for r in rows),
            'core_calls':sum(r['core_calls'] for r in rows),'oracle_calls':sum(r['oracle_calls'] for r in rows),
            'relation_positive_contributions':sum(r['verified'] and r['marginal'].get('e2',0)>0 for r in rows),
            'no_initial':sum(not r['self_activated'] for r in rows)}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--download-pinned-qwen3',action='store_true',required=True)
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--usage-acquisition',action='store_true');args=p.parse_args()
    from huggingface_hub import snapshot_download
    from transformers import AutoTokenizer
    start=perf_counter()
    snapshot=Path(snapshot_download(repo_id=MODEL_ID,revision=REVISION,
        allow_patterns=['config.json','model.safetensors','LICENSE','tokenizer.json',
                        'tokenizer_config.json','vocab.json','merges.txt','special_tokens_map.json']))
    tok=AutoTokenizer.from_pretrained(str(snapshot),local_files_only=True,trust_remote_code=False)
    def tokens(t):return tuple(tok.encode(t,add_special_tokens=False))
    def cases(g):return [(tokens(t),y) for t,y in g]
    root=args.output.resolve();root.mkdir(parents=True,exist_ok=False)
    extract(snapshot,root/'fragments',model_id=MODEL_ID,revision=REVISION,origin='PRETRAINED',scales=[6,8,16])
    store=FragmentStore(root/'fragments',device='cpu',max_tokens=63)
    old=datasets()['relation'];clean,shift=fresh()
    specs=[*ARMS,('relation',16,'last-l2-v1',old[0],old[1])]
    report={'source':store.manifest['source'],'status':'PARENT_ADMISSION_FAILED',
        'parents':{},'arms':{},'train_instructions':TRAIN_INSTRUCTIONS,'held_instructions':HELD_INSTRUCTIONS,
        'held_tasks':HELD_TEXTS,'scope':'host-defined three-port numeric reference, no autonomous competence mapping'}
    cores=[];train=[];held=[cases(v) for v in HELD_TEXTS]
    for i,(name,depth,pooling,t,a) in enumerate(specs):
        t,a=cases(t),cases(a);train.append(t)
        prior=t+a
        if name=='relation':prior+=cases(old[2])+cases(clean[name])+cases(shift[name])
        if {x for x,_ in held[i]}&{x for x,_ in prior}:raise RuntimeError('task overlap')
        enc=FrozenPrefix(store,depth,pooling=pooling)
        spec=fit_experiment(enc,t,a,topic=name,training_oracle='three-port-train-v1',
            holdout_oracle='three-port-admission-v1',output=root/name,conditioning='train-centered-radius-v1')
        row={'manifest':spec};report['parents'][name]=row
        allowed=spec['report']['admitted']
        if name=='relation':
            row['clean']=assess(enc,root/name,cases(clean[name]),spec)
            row['shift']=assess(enc,root/name,cases(shift[name]),spec)
            allowed=allowed and all(row[k]['passed']==16 and row[k]['reload_verified'] for k in ('clean','shift'))
        if allowed:
            expert=FragmentCompetence(enc,root/name)
            cores.append(MultiPortFragmentCore(SocialFragmentCore(f'e{i}',expert),port=i,count=3))
    if len(cores)==3:
        t=[[tokens(v) for v in g] for g in TRAIN_INSTRUCTIONS];h=[[tokens(v) for v in g] for g in HELD_INSTRUCTIONS]
        flat=[x for g in t for x in g];held_flat=[x for g in h for x in g]
        if len(set(flat))!=42 or len(set(held_flat))!=28 or set(flat)&set(held_flat):raise RuntimeError('impulse split')
        source=FrozenPrefix(store,16,pooling='token-l2-mean-v1')
        report['projection']=fit_impulse(source,flat,output=root/'impulse',rank=16)
        impulse=LatentImpulse(source,root/'impulse');source_sha=impulse.sha256
        tv=[[impulse.encode(v) for v in g] for g in t];hv=[[impulse.encode(v) for v in g] for g in h]
        del impulse,source;gc.collect()
        # The eight label triples occur exactly once for each held goal.
        # Each input appears once per goal, independently of other port labels.
        perm=(0,2,3,1,4,6,7,5)
        perm3=(0,2,4,6,1,3,5,7)
        # all eight triples, select indexes by parity within the independent lists
        per_label=[[[x for x in group if x[1]==y] for y in (0,1)] for group in held]
        final=[]
        for i in range(8):
            final.append([per_label[j][(i>>j)&1][sum(((k>>j)&1)==((i>>j)&1) for k in range(i))] for j in range(3)])
        if len({tuple(v[1] for v in row) for row in final})!=8:raise RuntimeError('held pairing')
        if args.usage_acquisition:
            from multiport_acquisition_fixtures import ADMISSION
            from probe_real_fragment_social import SENT_USAGE,FORM_USAGE
            from probe_social_credit import NEW_SENT,NEW_FORM
            from multiport_acquisition_trial import trial
            experience=[cases(SENT_USAGE+NEW_SENT),cases(FORM_USAGE+NEW_FORM),cases(old[2]+clean['relation']+shift['relation'])]
            admission=[cases(g) for g in ADMISSION]
            for i in range(3):
                seen={x for x,_ in train[i]+held[i]+experience[i]+cases(specs[i][4])}
                if len({x for x,_ in admission[i]})!=16 or seen&{x for x,_ in admission[i]} or {x for x,_ in experience[i]}&{x for x,_ in held[i]}:
                    raise RuntimeError('acquisition fixture overlap')
            report['acquisition']={}
        for seed in (7,19,41):
            rng=random.Random(seed)
            schedule=[(rng.randrange(7),[rng.choice(v) for v in train],rng.randrange(2**63)) for _ in range(900)]
            for mode in (('latent',) if args.usage_acquisition else ('onehot','latent','constant')):
                width=7 if mode=='onehot' else 17
                def vector(g,i,final=False):
                    if mode=='onehot':return tuple(float(j==g) for j in range(7))
                    if mode=='constant':return (1.,)+(0.,)*16
                    vectors=hv if final else tv
                    return vectors[g][i%len(vectors[g])]
                def population(db,memos):
                    return SocialPopulation(db,[*memos,Distractor()],width=width,
                        credit_policy='isolated-activation-v2',impulse_source_sha256=source_sha if mode=='latent' else None,
                        reference_abi='signed-binary-multiport-v1' if mode=='latent' else None)
                path=root/f'{seed}-{mode}.sqlite';db=Cooperation(path)
                memos=[MultiPortMemo(c) for c in cores]
                try:
                    pop=population(db,memos);rows=[]
                    for i,(g,examples,shotseed) in enumerate(schedule):
                        payload,oracle=task(g,examples)
                        r=pop.run('s',f'train-{i}',vector(g,i),payload,oracle,oracle_id='three-port-utility-v1',
                            shots=int(i%4==0),empty_shots=int(i%4!=0),shot_recall=True,seed=shotseed,
                            proposal_policy='learned-deference-v2',peer_credit_policy='counterfactual-shot-v1')
                        rows.append(r)
                    learned=summaries(rows);learned['actual_forwards']=sum(m.forwards for m in memos)
                finally:db.close()
                db=Cooperation(path);memos=[MultiPortMemo(c) for c in cores]
                try:
                    pop=population(db,memos);results={}
                    if args.usage_acquisition:
                        report['acquisition'][str(seed)]=trial(root,db,store,cores,source_sha,seed,experience,admission,final,tv,hv,task,summaries,Distractor)
                    frozen=db.db.execute('SELECT * FROM social_heads_v1 ORDER BY owner,peer,revision').fetchall()
                    for name,recall,empty in [('natural',True,0),('no-recall',False,0),('empty-rescue',True,1)]:
                        rows=[]
                        for g in range(7):
                            for i,examples in enumerate(final):
                                payload,oracle=task(g,examples)
                                r=pop.run('s',f'{name}-{g}-{i}',vector(g,i//2,True),payload,oracle,
                                    oracle_id='three-port-utility-v1',learn=False,recall=recall,empty_shots=empty,
                                    shot_recall=bool(empty),seed=seed*1000+i,proposal_policy='learned-deference-v2')
                                rows.append(r)
                        results[name]={**summaries(rows),'by_goal':{str(g):summaries(rows[g*8:(g+1)*8]) for g in range(7)}}
                    if db.db.execute('SELECT * FROM social_heads_v1 ORDER BY owner,peer,revision').fetchall()!=frozen:
                        raise RuntimeError('frozen assessment changed heads')
                    report['arms'].setdefault(mode,{})[str(seed)]={'training':learned,'held':results,'restart_verified':True,
                        'evaluation_actual_forwards':sum(m.forwards for m in memos)}
                finally:db.close()
        report['status']='COMPLETED'
    report['elapsed_seconds']=perf_counter()-start;_write(root/'report.json',report)
    summary={**report,'parents':{k:{'admitted':r['manifest']['report']['admitted'],
        'admission':r['manifest']['report']['holdout']['passed'],
        **{v:r[v]['passed'] for v in ('clean','shift') if v in r}} for k,r in report['parents'].items()}}
    for k in ('source','train_instructions','held_instructions','held_tasks','projection'):summary.pop(k,None)
    if args.usage_acquisition:
        summary['acquisition']={seed:{**{k:v for k,v in row.items() if k not in ('requests','candidates')},
            'requests':{k:[{'port':q['port'],'status':q['status'],'coverage':q['coverage'],
                'calibration':q.get('probe',{}).get('calibration',{}).get('passed')} for q in v] for k,v in row['requests'].items()},
            'candidates':{k:{'training':v['manifest']['report']['training']['passed'],'admission':v['manifest']['report']['holdout']['passed'],
                'admitted':v['manifest']['report']['admitted'],'reloaded_passed':v['reloaded_passed']} for k,v in row['candidates'].items()}}
            for seed,row in report.get('acquisition',{}).items()}
    print(json.dumps(summary,indent=2));return 0
if __name__=='__main__':raise SystemExit(main())
