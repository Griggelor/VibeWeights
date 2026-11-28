"""Real social heads perceive compressed natural-language instruction latents."""
import argparse
import gc
import json
import random
from pathlib import Path
from time import perf_counter
from vibeweights.coalition import Cooperation
from vibeweights.qwen3_fragments import MODEL_ID,REVISION,extract,FragmentStore,_write
from vibeweights.fragment_adapters import FrozenPrefix,FragmentCompetence,fit_experiment
from vibeweights.fragment_social_ports import FragmentPortCore,OfflineMemo
from vibeweights.social_learning import SocialPopulation,SocialFragmentCore
from vibeweights.latent_impulse import fit_impulse,LatentImpulse
from probe_real_fragment_social import ARMS,Distractor,task

# Text prompts are externally defined tasks, not ideal expert assignments.
# PCA receives only a flat unlabeled token sequence list.
INSTRUCTIONS=[
 ['Judge the emotional tone of the first text.','Determine whether the review is positive or negative.',
  'Assess the sentiment in the first passage.','Classify the opinion expressed in the review.',
  'Identify praise or criticism in the first sentence.','Decide whether the first message expresses satisfaction.',
  'Evaluate the favorable or unfavorable attitude.','Read the first text and infer its emotional polarity.'],
 ['Determine whether the second text is a question or a statement.','Classify the sentence form of the second passage.',
  'Identify the interrogative or declarative structure.','Does the second sentence ask something or state something?',
  'Assess the grammatical form of the second message.','Distinguish a question from a declaration.',
  'Decide whether the second text requests information.','Read the second text and identify its sentence type.'],
 ['Judge sentiment in the first text and sentence form in the second.',
  'Assess the opinion of the review and identify whether the next sentence is a question.',
  'Classify both emotional polarity and interrogative structure.',
  'Determine positive or negative tone and question or statement.',
  'Analyze the attitude of the first passage together with the form of the second.',
  'Identify praise or criticism and distinguish a question from a declaration.',
  'Evaluate satisfaction in the review and the grammatical type of the other message.',
  'Read both texts: infer sentiment and identify sentence type.']]
HELD_INSTRUCTIONS=[
 ['Is the first passage favorable or unfavorable?','Recognize the affective attitude expressed in the review.',
  'Evaluate whether the first writer approves or disapproves.','Categorize the feeling communicated by the first message.'],
 ['Is the latter passage interrogative or declarative?','Recognize whether the second writer is asking a question.',
  'Categorize the second message by grammatical sentence type.','Determine if the latter sentence is an assertion or inquiry.'],
 ['Recognize the first text’s sentiment and the latter text’s grammatical form.',
  'Is the review favorable and is the other message a question or assertion?',
  'Categorize the opinion and also the second writer’s sentence type.',
  'Infer emotional attitude in the first passage plus interrogative status of the latter.']]
HELD_SENT=[
 ('The new telescope worked beautifully.',1),('The hotel breakfast was disgusting.',0),
 ('The thoughtful gift made my day.',1),('The slow repair was a complete failure.',0),
 ('The garden party was absolutely delightful.',1),('The noisy machine was unbearable.',0),
 ('The dentist provided outstanding care.',1),('The broken equipment spoiled the entire event.',0)]
HELD_FORM=[
 ('Who left the bicycle beside the fence?',1),('The bicycle is beside the fence.',0),
 ('Did the messenger bring the envelope?',1),('The messenger brought the envelope.',0),
 ('Where will they display the sculpture?',1),('They will display the sculpture in the hall.',0),
 ('Can you reach the top cupboard?',1),('The cupboard is above the sink.',0)]


def stats(rows):
    return {'cases':len(rows),'passed':sum(v['verified'] for v in rows),
            'core_calls':sum(v['core_calls'] for v in rows),
            'invitations':sum(sum(e['kind']=='INVITE' for e in v['events']) for v in rows)}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--download-pinned-qwen3',action='store_true',required=True)
    p.add_argument('--output',type=Path,required=True)
    args=p.parse_args()
    from huggingface_hub import snapshot_download
    from transformers import AutoTokenizer
    start=perf_counter()
    snapshot=Path(snapshot_download(repo_id=MODEL_ID,revision=REVISION,
        allow_patterns=['config.json','model.safetensors','LICENSE','tokenizer.json',
                        'tokenizer_config.json','vocab.json','merges.txt','special_tokens_map.json']))
    tokenizer=AutoTokenizer.from_pretrained(str(snapshot),local_files_only=True,trust_remote_code=False)
    def tokens(t):return tuple(tokenizer.encode(t,add_special_tokens=False))
    def cases(rows):return [(tokens(t),y) for t,y in rows]
    root=args.output.resolve();root.mkdir(parents=True,exist_ok=False)
    extract(snapshot,root/'fragments',model_id=MODEL_ID,revision=REVISION,origin='PRETRAINED',scales=[6,8,16])
    store=FragmentStore(root/'fragments',device='cpu',max_tokens=63)
    cores=[];parents={};trainsets=[];held=[cases(HELD_SENT),cases(HELD_FORM)]
    for i,(name,depth,pooling,train_text,admission_text) in enumerate(ARMS):
        t,a=cases(train_text),cases(admission_text);trainsets.append(t)
        if {x for x,_ in held[i]}&{x for x,_ in t+a}:raise RuntimeError('social holdout overlap')
        enc=FrozenPrefix(store,depth,pooling=pooling)
        spec=fit_experiment(enc,t,a,topic=name,training_oracle='readout-train-v1',
            holdout_oracle='readout-admission-v1',output=root/name,conditioning='train-centered-radius-v1')
        parents[name]=spec
        if spec['report']['admitted']:
            cores.append(FragmentPortCore(SocialFragmentCore(f'e{i}',FragmentCompetence(enc,root/name)),
                port=i,scale=(1.,.25)[i]))
    report={'source':store.manifest['source'],'parents':parents,'training_instructions':INSTRUCTIONS,
        'held_instructions':HELD_INSTRUCTIONS,'held_tasks':[HELD_SENT,HELD_FORM],
        'arms':{},'status':'PARENT_ADMISSION_FAILED',
        'scope':'shared label-free native instruction representation; structured host oracle and payload remain'}
    if len(cores)==2:
        it=[[tokens(t) for t in group] for group in INSTRUCTIONS]
        ih=[[tokens(t) for t in group] for group in HELD_INSTRUCTIONS]
        flat=[x for group in it for x in group]
        if set(flat)&{x for group in ih for x in group}:raise RuntimeError('instruction holdout overlap')
        source=FrozenPrefix(store,4,pooling='token-l2-mean-v1')
        report['impulse']=fit_impulse(source,flat,output=root/'impulse',rank=16)
        impulse=LatentImpulse(source,root/'impulse')
        ztrain=[[impulse.encode(x) for x in group] for group in it]
        modes=('one-hot','latent','constant')
        def pop(db,mode):
            return SocialPopulation(db,[*[OfflineMemo(c) for c in cores],Distractor()],
                width=3 if mode=='one-hot' else impulse.width,credit_policy='isolated-activation-v2',
                impulse_source_sha256=impulse.sha256 if mode=='latent' else None)
        def z(mode,goal,vector):
            if mode=='one-hot':return tuple(float(i==goal) for i in range(3))
            if mode=='constant':return (1.,)+(0.,)*(impulse.width-1)
            return vector
        # Identical task draws and shot seeds in all arms; labels only reach
        # the trusted task oracle, not encoder, projection or head features.
        for mode in modes:
            report['arms'][mode]={}
            for seed in (7,19,41):
                db=Cooperation(root/f'{mode}-{seed}.sqlite')
                try:
                    p=pop(db,mode);rng=random.Random(seed);rows=[]
                    for i in range(600):
                        goal=rng.randrange(3);a,b=[rng.choice(s) for s in trainsets]
                        _,payload,oracle,_=task(goal,a,b)
                        v=z(mode,goal,ztrain[goal][i%len(ztrain[goal])])
                        rows.append(p.run('s',f'train-{i}',v,payload,oracle,
                            oracle_id='instruction-utility-v1',shots=i%3,seed=rng.randrange(2**63)))
                    report['arms'][mode][str(seed)]={'training':stats(rows)}
                finally:db.close()
        # Freeze learning, reopen both adapter and social histories. Only now
        # encode new instructions; they were not used to fit PCA or heads.
        impulse=LatentImpulse(FrozenPrefix(store,4,pooling='token-l2-mean-v1'),root/'impulse')
        zheld=[[impulse.encode(x) for x in group] for group in ih]
        report['instruction_vectors']={'train':ztrain,'held':zheld}
        for mode in modes:
            for seed in (7,19,41):
                db=Cooperation(root/f'{mode}-{seed}.sqlite')
                try:
                    p=pop(db,mode)
                    for recall in (True,False):
                        rows=[]
                        for goal in range(3):
                            for i,(a,b) in enumerate(zip(held[0],held[1][2:]+held[1][:2])):
                                _,payload,oracle,_=task(goal,a,b)
                                v=z(mode,goal,zheld[goal][i%len(zheld[goal])])
                                rows.append(p.run('s',f'eval-{recall}-{goal}-{i}',v,payload,oracle,
                                    oracle_id='instruction-utility-v1',learn=False,recall=recall,seed=i))
                        report['arms'][mode][str(seed)]['learned' if recall else 'no_recall']={
                            **stats(rows),'by_goal':{str(g):stats(rows[g*8:(g+1)*8]) for g in range(3)}}
                finally:db.close()
        report['status']='COMPLETED'
    report['elapsed_seconds']=perf_counter()-start;_write(root/'report.json',report)
    summary={'status':report['status'],'elapsed_seconds':report['elapsed_seconds'],
        'admissions':{k:v['report']['admitted'] for k,v in parents.items()},
        'impulse_width':report.get('impulse',{}).get('width'),
        'retained_variance':report.get('impulse',{}).get('retained_variance'),
        'arms':report['arms']}
    print(json.dumps(summary,indent=2));return 0


if __name__=='__main__':raise SystemExit(main())
