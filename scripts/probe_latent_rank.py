"""Matched label-free perception rank/coverage experiment, with offline failure attribution."""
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

EXTRA_TRAIN=[
 ['Find the positive or negative assessment in the opening text.',
  'How does the writer of passage one feel about the experience?',
  'Decide whether the first account praises or condemns its subject.',
  'Infer the speaker’s attitude from the initial passage.',
  'For the first excerpt, return its affective polarity.',
  'Focus on the opening message: is its evaluation approving or critical?',
  'Read only the first entry and assess whether its author is pleased.',
  'Classify the initial account by favorable versus adverse evaluation.'],
 ['Does passage two contain a request for information?',
  'Focus on the closing message and identify whether it asks or asserts.',
  'For the latter excerpt, return its interrogative status.',
  'Read only the second entry and classify its utterance type.',
  'Decide whether the final message is a statement of fact or a question.',
  'Analyze the syntax of passage two for interrogative force.',
  'Is the second speaker requesting an answer?',
  'Classify the closing account by inquiry versus declaration.'],
 ['Return both the initial evaluation polarity and the closing utterance type.',
  'Read the first entry for approval and the second for a request for information.',
  'Determine how speaker one feels and whether speaker two expects an answer.',
  'Classify the opening attitude as favorable or adverse; also classify the closing syntax.',
  'Evaluate the sentiment of passage one, then the interrogative status of passage two.',
  'Does the first account praise its subject, and is the second account an inquiry?',
  'Find the first excerpt’s affective polarity alongside the latter excerpt’s utterance category.',
  'Assess whether the first author is pleased and whether the second makes a declaration.']]
FINAL_INSTRUCTIONS=[
 ['Inspect the initial excerpt for an expression of contentment or regret.',
  'Characterize the appraisal communicated in message number one.',
  'Determine whether the opening writer regards the experience favorably.',
  'Assign an emotional polarity to the introductory passage.'],
 ['Identify whether message number two is phrased to elicit an answer.',
  'Does the concluding excerpt inquire about something or report it?',
  'Classify the communicative function of the closing sentence as a question or assertion.',
  'Determine the interrogative character of the final utterance.'],
 ['Characterize the appraisal in message number one and the interrogative character of message number two.',
  'Inspect the initial excerpt for contentment or regret and the concluding excerpt for an inquiry.',
  'Determine whether the opening experience is regarded favorably and the closing utterance elicits an answer.',
  'Assign emotional polarity to the introduction and question status to the conclusion.']]
FINAL_TEXTS=[
 [('The pottery workshop was a thoroughly enjoyable experience.',1),
  ('The pottery workshop was an utter disappointment.',0),
  ('The rowing coach gave us superb guidance.',1),
  ('The rowing coach made the entire lesson unbearable.',0),
  ('The restored mantel clock looks absolutely splendid.',1),
  ('The restored mantel clock is an ugly disaster.',0),
  ('The courier went out of her way to be helpful.',1),
  ('The courier treated everyone with contempt.',0)],
 [('Where are the brass candlesticks stored?',1),('The brass candlesticks are stored in the cabinet.',0),
  ('Did the gardener prune the apricot tree?',1),('The gardener pruned the apricot tree.',0),
  ('Can we move the woven basket upstairs?',1),('The woven basket is upstairs.',0),
  ('Which key opens the tool shed?',1),('The small key opens the tool shed.',0)]]
SETTINGS={'old24-r16':(24,16),'wide48-r16':(48,16),'wide48-r32':(48,32)}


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
    oldheld={tokens(t) for g in HELD_INSTRUCTIONS+DEPTH_HELD_INSTRUCTIONS+REPLAY_HELD_INSTRUCTIONS+GROWTH_INSTRUCTIONS for t in g}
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
        'status':'PARENT_ADMISSION_FAILED','scope':'fixed two-port same-source reference; no routing labels in PCA or heads'}
    if len(cores)==2:
        vectors={};digests={};widths={'one-hot':3,'constant17':17,'constant33':33}
        for name,(coverage,rank) in SETTINGS.items():
            source=FrozenPrefix(store,16,pooling='token-l2-mean-v1')
            train=flat if coverage==48 else [x for g in original for x in g]
            t0=perf_counter()
            m=fit_impulse(source,train,output=root/name,rank=rank)
            impulse=LatentImpulse(source,root/name)
            fit_seconds=perf_counter()-t0;t0=perf_counter()
            vectors[name]=[[impulse.encode(x) for x in g] for g in combined]
            report['projection'][name]={'manifest':m,'fit_load_seconds':fit_seconds,
                'encode_train_seconds':perf_counter()-t0}
            if m['rank']!=rank:raise RuntimeError('requested rank not realized')
            digests[name]=impulse.sha256;widths[name]=impulse.width
            del source,impulse;gc.collect()
        modes=('one-hot',*SETTINGS,'constant17','constant33')
        def pop(db,mode):
            return SocialPopulation(db,[*[OfflineMemo(c) for c in cores],Distractor()],width=widths[mode],
                credit_policy='isolated-activation-v2',impulse_source_sha256=digests.get(mode))
        def signal(mode,goal,index,table):
            if mode=='one-hot':return tuple(float(i==goal) for i in range(3))
            if mode.startswith('constant'):return (1.,)+(0.,)*(widths[mode]-1)
            g=table[mode][goal];return g[index%len(g)]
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
        final_vectors={}
        for name in SETTINGS:
            impulse=LatentImpulse(FrozenPrefix(store,16,pooling='token-l2-mean-v1'),root/name)
            t0=perf_counter()
            final_vectors[name]=[[impulse.encode(x) for x in g] for g in final_tokens]
            report['projection'][name]['encode_final_seconds']=perf_counter()-t0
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
        'projection':{k:{'rank':v['manifest']['rank'],'training_cases':v['manifest']['training_cases'],
                          'variance':v['manifest']['retained_variance'],'fit_load_seconds':v['fit_load_seconds'],
                          'encode_train_seconds':v['encode_train_seconds'],'encode_final_seconds':v.get('encode_final_seconds')}
                      for k,v in report['projection'].items()},'arms':report['arms']}
    print(json.dumps(summary,indent=2));return 0


if __name__=='__main__':raise SystemExit(main())
