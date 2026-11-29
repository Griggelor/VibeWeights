"""dev55: matched local linear/quadratic heads on fresh native latent inputs."""
import argparse
import gc
import json
import random
from pathlib import Path
from time import perf_counter

from vibeweights.coalition import Cooperation
from vibeweights.qwen3_fragments import MODEL_ID, REVISION, extract, FragmentStore, _write
from vibeweights.fragment_adapters import FrozenPrefix, FragmentCompetence, fit_experiment
from vibeweights.fragment_social_ports import FragmentPortCore, OfflineMemo
from vibeweights.social_learning import SocialPopulation, SocialFragmentCore
from vibeweights.latent_impulse import LatentImpulse, fit_impulse
from probe_real_fragment_social import ARMS, Distractor, task, SENT_USAGE, FORM_USAGE
from probe_latent_global_impulse import (INSTRUCTIONS, HELD_INSTRUCTIONS, DEPTH_HELD_INSTRUCTIONS,
    REPLAY_HELD_INSTRUCTIONS, HELD_SENT, HELD_FORM, DEPTH_HELD_SENT, DEPTH_HELD_FORM,
    REPLAY_HELD_SENT, REPLAY_HELD_FORM, stats)
from probe_inner_learning import (LATENT_USAGE_INSTRUCTIONS, FINAL_TASK_SENT, FINAL_TASK_FORM,
    LATENT_FINAL_SENT, LATENT_FINAL_FORM)
from latent_growth_trial import GROWTH_INSTRUCTIONS, GROWTH_TEXTS
from latent_peer_credit_trial import CREDIT_INSTRUCTIONS, CREDIT_TEXTS
from vibeweights.social_quadratic import POLICY, feature_width
from probe_latent_rank import FINAL_INSTRUCTIONS as RANK_INSTRUCTIONS, FINAL_TEXTS as RANK_TEXTS, EXTRA_TRAIN

FINAL_INSTRUCTIONS=[
 ['Decide if the opening narrative conveys a welcoming or hostile assessment.',
  'Infer the writer’s favorable or unfavorable appraisal in the first excerpt.',
  'Read passage one and classify the feeling underlying its evaluation.',
  'Is the introductory description an expression of approval or dissatisfaction?'],
 ['Inspect the concluding utterance for a request for an answer.',
  'Is the latter speaker posing an inquiry rather than reporting a fact?',
  'Distinguish interrogative wording from assertive wording in passage two.',
  'Identify the second message’s function as a question or a declarative sentence.'],
 ['Classify the opening appraisal and identify whether the concluding utterance solicits an answer.',
  'Read passage one for an expression of approval and passage two for interrogative wording.',
  'Identify the favorable or unfavorable evaluation in the first excerpt and the assertion or inquiry in the second.',
  'Determine the first writer’s feeling and the grammatical function of the latter message.']]
FINAL_TEXTS=[
 [('The shoemaker produced a flawless pair of sandals.',1),('The shoemaker produced an unusable pair of sandals.',0),
  ('The morning at the aquarium was utterly delightful.',1),('The morning at the aquarium was a miserable ordeal.',0),
  ('The translator provided outstanding assistance.',1),('The translator was rude and completely unhelpful.',0),
  ('The newly painted staircase looks magnificent.',1),('The newly painted staircase looks horrendous.',0)],
 [('Where did you hang the velvet curtains?',1),('The velvet curtains hang by the balcony.',0),
  ('Has the jeweler polished the silver brooch?',1),('The jeweler polished the silver brooch.',0),
  ('Can we carry the heavy easel into the studio?',1),('We carried the heavy easel into the studio.',0),
  ('Which cupboard contains the ceramic bowls?',1),('The tall cupboard contains the ceramic bowls.',0)]]
SETTINGS={'latent-linear':'online-sgd-v1','latent-quadratic':POLICY,
          'constant-linear':'online-sgd-v1','constant-quadratic':POLICY,
          'one-hot':'online-sgd-v1'}



def attribution(rows,goal):
    """Evaluator-only diagnostic; expert identities never enter head fitting."""
    required=({'e0'},{'e1'},{'e0','e1'})[goal]
    counts={'missing_initial':0,'missing_final':0,'recovered_all_by_recall':0,
        'extra_final':0,'no_initial':0,'exact_members_wrong':0,'exact_members':0}
    for r in rows:
        first=set(r['self_activated']);final=set(r['members'])
        counts['missing_initial']+=bool(required-first)
        counts['missing_final']+=bool(required-final)
        counts['recovered_all_by_recall']+=bool(required-first) and not bool(required-final)
        counts['extra_final']+=bool(final-required)
        counts['no_initial']+=not first
        counts['exact_members']+=final==required
        counts['exact_members_wrong']+=final==required and not r['verified']
    return {**stats(rows),**counts}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--download-pinned-qwen3',action='store_true',required=True)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    from huggingface_hub import snapshot_download
    from transformers import AutoTokenizer
    start=perf_counter()
    snapshot=Path(snapshot_download(repo_id=MODEL_ID,revision=REVISION,
        allow_patterns=['config.json','model.safetensors','LICENSE','tokenizer.json',
                        'tokenizer_config.json','vocab.json','merges.txt','special_tokens_map.json']))
    tokenizer=AutoTokenizer.from_pretrained(str(snapshot),local_files_only=True,trust_remote_code=False)
    def tokens(text):return tuple(tokenizer.encode(text,add_special_tokens=False))
    def cases(rows):return [(tokens(t),y) for t,y in rows]
    original=[[tokens(t) for t in group] for group in INSTRUCTIONS]
    combined=[[tokens(t) for t in a+b] for a,b in zip(INSTRUCTIONS,EXTRA_TRAIN)]
    flat=[x for g in combined for x in g]
    oldheld={tokens(t) for g in HELD_INSTRUCTIONS+DEPTH_HELD_INSTRUCTIONS+REPLAY_HELD_INSTRUCTIONS+GROWTH_INSTRUCTIONS+CREDIT_INSTRUCTIONS+RANK_INSTRUCTIONS for t in g}
    oldheld.update(tokens(t) for t in LATENT_USAGE_INSTRUCTIONS)
    final_tokens=[[tokens(t) for t in g] for g in FINAL_INSTRUCTIONS]
    final_flat=[x for g in final_tokens for x in g]
    if len(flat)!=48 or len(set(flat))!=48 or set(flat)&oldheld or len(set(final_flat))!=12 or set(final_flat)&(set(flat)|oldheld):
        raise RuntimeError('instruction data overlap')
    if sum(map(len,flat))>1024:raise RuntimeError('projection token budget')
    # Also reject every prior held/usage input explicitly known to this
    # lineage; final tasks remain separate from parent fit/admission.
    import probe_inner_learning as prior
    seen=[
        SENT_USAGE+prior.NEW_SENT+prior.USAGE_HOLDOUT+prior.FINAL_SENT+prior.GROWTH_SENT+prior.COORD_SENT+prior.DEFERENCE_SENT+prior.SHOT_SENT+prior.HELD+prior.BROAD_HELD+prior.CROSS_HELD+prior.GROWTH_INNER_SENT+prior.ALL_GROWTH_SENT+HELD_SENT+DEPTH_HELD_SENT+REPLAY_HELD_SENT+FINAL_TASK_SENT+LATENT_FINAL_SENT+GROWTH_TEXTS[0],
        FORM_USAGE+prior.NEW_FORM+prior.FINAL_FORM+prior.GROWTH_FORM+prior.COORD_FORM+prior.DEFERENCE_FORM+prior.SHOT_FORM+prior.CONFLICT_FORM+prior.GROWTH_INNER_FORM+prior.ALL_GROWTH_FORM+HELD_FORM+DEPTH_HELD_FORM+REPLAY_HELD_FORM+FINAL_TASK_FORM+LATENT_FINAL_FORM+GROWTH_TEXTS[1]]
    for i in range(2):seen[i]+=RANK_TEXTS[i]+CREDIT_TEXTS[i]
    root=args.output.resolve();root.mkdir(parents=True,exist_ok=False)
    extract(snapshot,root/'fragments',model_id=MODEL_ID,revision=REVISION,origin='PRETRAINED',scales=[6,8,16])
    store=FragmentStore(root/'fragments',device='cpu',max_tokens=63)
    cores=[];parents={};trainsets=[];held=[cases(v) for v in FINAL_TEXTS]
    for i,(name,depth,pooling,train_text,admission_text) in enumerate(ARMS):
        t,a=cases(train_text),cases(admission_text);trainsets.append(t)
        if {x for x,_ in held[i]}&{x for x,_ in t+a+cases(seen[i])}:raise RuntimeError('task overlap')
        enc=FrozenPrefix(store,depth,pooling=pooling)
        spec=fit_experiment(enc,t,a,topic=name,training_oracle='readout-train-v1',
            holdout_oracle='readout-admission-v1',output=root/name,conditioning='train-centered-radius-v1')
        parents[name]=spec
        if spec['report']['admitted']:
            cores.append(FragmentPortCore(SocialFragmentCore(f'e{i}',FragmentCompetence(enc,root/name)),
                port=i,scale=(1.,.25)[i]))
    report={'source':store.manifest['source'],'parents':parents,'training_instructions':[a+b for a,b in zip(INSTRUCTIONS,EXTRA_TRAIN)],
        'final_instructions':FINAL_INSTRUCTIONS,'held_tasks':FINAL_TEXTS,'projection':{},'arms':{},
        'status':'PARENT_ADMISSION_FAILED','scope':'fixed two-port same-source reference; matched nonlinear local utility heads, no routing labels'}
    if len(cores)==2:
        source=FrozenPrefix(store,16,pooling='token-l2-mean-v1')
        t0=perf_counter()
        m=fit_impulse(source,flat,output=root/'impulse',rank=16)
        impulse=LatentImpulse(source,root/'impulse')
        fit_seconds=perf_counter()-t0;t0=perf_counter()
        vectors=[[impulse.encode(x) for x in g] for g in combined]
        report['projection']['shared']={'manifest':m,'fit_load_seconds':fit_seconds,
            'encode_train_seconds':perf_counter()-t0}
        if m['rank']!=16:raise RuntimeError('requested rank not realized')
        digest=impulse.sha256;width=impulse.width
        del source,impulse;gc.collect()
        modes=tuple(SETTINGS)
        report['heads']={mode:{'policy':policy,'weights_per_head':feature_width(width) if policy==POLICY else 3 if mode=='one-hot' else width}
                         for mode,policy in SETTINGS.items()}
        def pop(db,mode):
            return SocialPopulation(db,[*[OfflineMemo(c) for c in cores],Distractor()],
                width=3 if mode=='one-hot' else width,credit_policy='isolated-activation-v2',
                impulse_source_sha256=digest if mode.startswith('latent') else None,head_policy=SETTINGS[mode])
        def signal(mode,goal,index,table):
            if mode=='one-hot':return tuple(float(i==goal) for i in range(3))
            if mode.startswith('constant'):return (1.,)+(0.,)*(width-1)
            g=table[goal];return g[index%len(g)]
        for mode in modes:
            report['arms'][mode]={}
            for seed in (7,19,41):
                db=Cooperation(root/f'{mode}-{seed}.sqlite')
                try:
                    p=pop(db,mode);rng=random.Random(seed);rows=[]
                    for i in range(600):
                        goal=rng.randrange(3);a,b=[rng.choice(s) for s in trainsets]
                        _,payload,oracle,_=task(goal,a,b)
                        rows.append(p.run('s',f'train-{i}',signal(mode,goal,i,vectors),payload,oracle,
                            oracle_id='instruction-utility-v1',shots=i%3,seed=rng.randrange(2**63)))
                    report['arms'][mode][str(seed)]={'training':stats(rows)}
                finally:db.close()
        # The independent final instructions are encoded only after all heads
        # and all projections are frozen; no threshold or rank tuning.
        impulse=LatentImpulse(FrozenPrefix(store,16,pooling='token-l2-mean-v1'),root/'impulse')
        t0=perf_counter()
        final_vectors=[[impulse.encode(x) for x in g] for g in final_tokens]
        report['projection']['shared']['encode_final_seconds']=perf_counter()-t0
        del impulse;gc.collect()
        report['instruction_vectors']={'train':vectors,'held':final_vectors}
        for mode in modes:
            for seed in (7,19,41):
                db=Cooperation(root/f'{mode}-{seed}.sqlite')
                try:
                    for recall in (True,False):
                        p=pop(db,mode);rows=[]
                        for goal in range(3):
                            for i,(a,b) in enumerate(zip(held[0],held[1][2:]+held[1][:2])):
                                _,payload,oracle,_=task(goal,a,b)
                                rows.append(p.run('s',f'eval-{recall}-{goal}-{i}',signal(mode,goal,i,final_vectors),
                                    payload,oracle,oracle_id='instruction-utility-v1',learn=False,recall=recall,seed=i))
                        by_goal={str(g):attribution(rows[g*8:(g+1)*8],g) for g in range(3)}
                        report['arms'][mode][str(seed)]['learned' if recall else 'no_recall']={
                            **stats(rows),'by_goal':by_goal,
                            'memo_actual_parent_forwards':sum(c.forwards for c in p.cores.values() if isinstance(c,OfflineMemo))}
                finally:db.close()
        report['status']='COMPLETED'
    report['elapsed_seconds']=perf_counter()-start;_write(root/'report.json',report)
    summary={'status':report['status'],'elapsed_seconds':report['elapsed_seconds'],
        'admissions':{k:v['report']['admitted'] for k,v in parents.items()},
        'heads':report.get('heads',{}),'projection':{k:{'rank':v['manifest']['rank'],'training_cases':v['manifest']['training_cases'],
                          'variance':v['manifest']['retained_variance'],'fit_load_seconds':v['fit_load_seconds'],
                          'encode_train_seconds':v['encode_train_seconds'],'encode_final_seconds':v.get('encode_final_seconds')}
                      for k,v in report['projection'].items()},'arms':report['arms']}
    print(json.dumps(summary,indent=2));return 0


if __name__=='__main__':raise SystemExit(main())
