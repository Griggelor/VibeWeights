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


DEPTH_HELD_INSTRUCTIONS=[
 ['Decide if the opening passage conveys approval or displeasure.',
  'Rate the attitude of the author of the first passage.',
  'Tell whether the first writer is expressing a positive or negative experience.',
  'Interpret the emotional valence of the initial message.'],
 ['Does the latter message seek an answer or make a claim?',
  'Distinguish the second passage as an assertion or an interrogation.',
  'Identify if the last sentence requests information.',
  'Determine the question status of the latter text.'],
 ['Interpret the first author’s attitude and identify whether the latter text asks a question.',
  'Decide approval versus displeasure in the first passage and inquiry versus assertion in the second.',
  'Assess emotional valence and classify the other passage as a statement or question.',
  'Determine the first message’s opinion together with the second message’s sentence form.']]
DEPTH_HELD_SENT=[
 ('The new oven baked the bread perfectly.',1),('The oven ruined our entire meal.',0),
 ('The afternoon concert was a genuine pleasure.',1),('The endless delays were incredibly frustrating.',0),
 ('The hotel staff treated us with exceptional kindness.',1),('The hotel room was filthy and miserable.',0),
 ('The repair exceeded my expectations.',1),('The shoddy repair made everything worse.',0)]
DEPTH_HELD_FORM=[
 ('Who painted the fence green?',1),('The fence is painted green.',0),
 ('Can you locate the missing parcel?',1),('The parcel arrived this morning.',0),
 ('Where did the geese fly?',1),('The geese flew south.',0),
 ('Will the curtains fit the window?',1),('The curtains fit the window.',0)]


REPLAY_HELD_INSTRUCTIONS=[
 ['Work out if the opening message expresses delight or disappointment.',
  'Assess the emotional stance of the first writer.',
  'Classify the initial passage according to its favorable or unfavorable outlook.',
  'Read the opening text and judge the author’s opinion.'],
 ['Classify the latter sentence as a query or a declaration.',
  'Tell me whether the second text asks for information.',
  'Recognize a question versus an assertion in the closing passage.',
  'Decide the grammatical sentence category of the second text.'],
 ['Evaluate the opinion in the opening text and whether the closing text asks a question.',
  'Identify emotional stance and distinguish a query from a declaration.',
  'Classify the first passage’s outlook alongside the second passage’s sentence category.',
  'Judge the author’s approval or disapproval and the other sentence’s question status.']]
REPLAY_HELD_SENT=[
 ('The new coat kept me wonderfully warm.',1),('The coat tore apart on the first day.',0),
 ('The guide made the excursion unforgettable.',1),('The excursion was a tedious ordeal.',0),
 ('The fresh coffee tasted exceptionally good.',1),('The coffee was stale and bitter.',0),
 ('The staff handled the problem brilliantly.',1),('The staff made the situation intolerable.',0)]
REPLAY_HELD_FORM=[
 ('Who washed the red dishes?',1),('The red dishes are clean.',0),
 ('When will the bus return?',1),('The bus returns at noon.',0),
 ('Could you move the little table?',1),('The little table is by the window.',0),
 ('Where are the new magazines?',1),('The magazines are in the basket.',0)]


def stats(rows):
    return {'cases':len(rows),'passed':sum(v['verified'] for v in rows),
            'core_calls':sum(v['core_calls'] for v in rows),
            'invitations':sum(sum(e['kind']=='INVITE' for e in v['events']) for v in rows)}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--download-pinned-qwen3',action='store_true',required=True)
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--compare-depth',action='store_true')
    p.add_argument('--compare-heads',action='store_true')
    args=p.parse_args()
    if args.compare_heads and args.compare_depth:p.error('separate experiments')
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
    held_text=[REPLAY_HELD_SENT,REPLAY_HELD_FORM] if args.compare_heads else [DEPTH_HELD_SENT,DEPTH_HELD_FORM] if args.compare_depth else [HELD_SENT,HELD_FORM]
    held_instructions=REPLAY_HELD_INSTRUCTIONS if args.compare_heads else DEPTH_HELD_INSTRUCTIONS if args.compare_depth else HELD_INSTRUCTIONS
    cores=[];parents={};trainsets=[];held=[cases(rows) for rows in held_text]
    for i,(name,depth,pooling,train_text,admission_text) in enumerate(ARMS):
        t,a=cases(train_text),cases(admission_text);trainsets.append(t)
        earlier=cases([HELD_SENT,HELD_FORM][i]) if args.compare_depth or args.compare_heads else []
        if args.compare_heads:earlier+=cases([DEPTH_HELD_SENT,DEPTH_HELD_FORM][i])
        if {x for x,_ in held[i]}&{x for x,_ in t+a+earlier}:raise RuntimeError('social holdout overlap')
        enc=FrozenPrefix(store,depth,pooling=pooling)
        spec=fit_experiment(enc,t,a,topic=name,training_oracle='readout-train-v1',
            holdout_oracle='readout-admission-v1',output=root/name,conditioning='train-centered-radius-v1')
        parents[name]=spec
        if spec['report']['admitted']:
            cores.append(FragmentPortCore(SocialFragmentCore(f'e{i}',FragmentCompetence(enc,root/name)),
                port=i,scale=(1.,.25)[i]))
    report={'source':store.manifest['source'],'parents':parents,'training_instructions':INSTRUCTIONS,
        'held_instructions':held_instructions,'held_tasks':held_text,
        'arms':{},'status':'PARENT_ADMISSION_FAILED',
        'scope':'shared label-free native instruction representation; structured host oracle and payload remain'}
    if len(cores)==2:
        it=[[tokens(t) for t in group] for group in INSTRUCTIONS]
        ih=[[tokens(t) for t in group] for group in held_instructions]
        flat=[x for group in it for x in group]
        if set(flat)&{x for group in ih for x in group}:raise RuntimeError('instruction holdout overlap')
        if args.compare_depth and {x for g in ih for x in g}&{tokens(t) for g in HELD_INSTRUCTIONS for t in g}:
            raise RuntimeError('previous instruction holdout overlap')
        if args.compare_heads and {x for g in ih for x in g}&{tokens(t) for g in HELD_INSTRUCTIONS+DEPTH_HELD_INSTRUCTIONS for t in g}:
            raise RuntimeError('previous instruction holdout overlap')
        settings={'latent':(4,'token-l2-mean-v1')}
        if args.compare_depth:settings.update({'deep-mean':(16,'token-l2-mean-v1'),'deep-last':(16,'last-l2-v1')})
        manifests={};ztrain={};zheld={};impulse_ids={}
        for name,(depth,pooling) in settings.items():
            source=FrozenPrefix(store,depth,pooling=pooling)
            out=root/('impulse' if name=='latent' else name)
            manifests[name]=fit_impulse(source,flat,output=out,rank=16)
            impulse=LatentImpulse(source,out)
            ztrain[name]=[[impulse.encode(x) for x in group] for group in it]
            impulse_ids[name]=impulse.sha256
            del source,impulse;gc.collect()
        report['impulse']=manifests['latent']
        report['perception_manifests']=manifests
        width=manifests['latent']['width']
        modes=('one-hot',*settings,'constant')
        if args.compare_heads:
            modes=('one-hot','latent','latent-replay','constant','constant-replay')
            impulse_ids['latent-replay']=impulse_ids['latent']
        def pop(db,mode):
            return SocialPopulation(db,[*[OfflineMemo(c) for c in cores],Distractor()],
                width=3 if mode=='one-hot' else width,credit_policy='isolated-activation-v2',
                impulse_source_sha256=impulse_ids.get(mode),
                head_policy='local-ridge-replay-v2' if mode.endswith('-replay') else 'online-sgd-v1')
        def z(mode,goal,vector):
            if mode=='one-hot':return tuple(float(i==goal) for i in range(3))
            if mode.startswith('constant'):return (1.,)+(0.,)*(width-1)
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
                        vectors=ztrain.get(mode,ztrain['latent'])[goal]
                        v=z(mode,goal,vectors[i%len(vectors)])
                        rows.append(p.run('s',f'train-{i}',v,payload,oracle,
                            oracle_id='instruction-utility-v1',shots=i%3,seed=rng.randrange(2**63)))
                    report['arms'][mode][str(seed)]={'training':stats(rows)}
                finally:db.close()
        # Freeze learning, reopen both adapter and social histories. Only now
        # encode new instructions; they were not used to fit PCA or heads.
        for name,(depth,pooling) in settings.items():
            impulse=LatentImpulse(FrozenPrefix(store,depth,pooling=pooling),root/('impulse' if name=='latent' else name))
            zheld[name]=[[impulse.encode(x) for x in group] for group in ih]
            del impulse;gc.collect()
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
                                vectors=zheld.get(mode,zheld['latent'])[goal]
                                v=z(mode,goal,vectors[i%len(vectors)])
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
        'perception_variance':{k:v['retained_variance'] for k,v in report.get('perception_manifests',{}).items()},
        'arms':report['arms']}
    print(json.dumps(summary,indent=2));return 0


if __name__=='__main__':raise SystemExit(main())
