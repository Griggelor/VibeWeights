"""dev58: bounded empty-workspace shots on matched frozen social histories."""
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
from probe_nonlinear_heads import FINAL_INSTRUCTIONS as NONLINEAR_INSTRUCTIONS, FINAL_TEXTS as NONLINEAR_TEXTS
from peer_credit_replication_fixtures import REPLICATION_INSTRUCTIONS, REPLICATION_TEXTS
from probe_readout_robustness import ORDINARY, DIVERSE, CLEAN, CHALLENGE
from probe_latent_rank import FINAL_INSTRUCTIONS as RANK_INSTRUCTIONS, FINAL_TEXTS as RANK_TEXTS, EXTRA_TRAIN

FINAL_INSTRUCTIONS=[
 ['Return the evaluative tone of the first supplied passage.',
  'What is the attitude expressed by the writer of the opening account?',
  'Decide if text A communicates a pleasant or unpleasant appraisal.',
  'Classify the first description according to its emotional orientation.'],
 ['Return the communicative sentence form of the second supplied passage.',
  'Is the closing utterance intended to obtain information?',
  'Decide if text B asserts something or asks for something.',
  'Classify the second description according to its interrogative structure.'],
 ['Return the evaluative tone of the first passage and communicative sentence form of the second.',
  'What is the attitude of the opening writer, and is the closing utterance a request for information?',
  'Decide if text A communicates a pleasant appraisal and if text B asserts or asks.',
  'Classify the emotional orientation of the first description and interrogative structure of the second.']]
FINAL_TEXTS=[
 [('The cello restoration was a resounding success.',1),('The cello restoration was a costly failure.',0),
  ('Our walk through the arboretum was wonderfully peaceful.',1),('Our walk through the arboretum was thoroughly unpleasant.',0),
  ('The saddle maker did remarkably fine work.',1),('The saddle maker did shoddy and careless work.',0),
  ('The host organized a truly enjoyable reception.',1),('The host organized a thoroughly dreadful reception.',0)],
 [('When will the choir rehearse?',1),('The choir rehearses at sunset.',0),
  ('Who polished the marble floor?',1),('The cleaner polished the marble floor.',0),
  ('Can we bring the folding screen?',1),('We brought the folding screen.',0),
  ('Which box contains the glass beads?',1),('The round box contains the glass beads.',0)]]
SETTINGS={'none':(0,0),'unconditional-1':(1,0),'empty-1':(0,1),
          'unconditional-2':(2,0),'empty-2':(0,2)}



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
    oldheld={tokens(t) for g in HELD_INSTRUCTIONS+DEPTH_HELD_INSTRUCTIONS+REPLAY_HELD_INSTRUCTIONS+GROWTH_INSTRUCTIONS+CREDIT_INSTRUCTIONS+RANK_INSTRUCTIONS+NONLINEAR_INSTRUCTIONS+REPLICATION_INSTRUCTIONS for t in g}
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
    for i in range(2):seen[i]+=RANK_TEXTS[i]+CREDIT_TEXTS[i]+NONLINEAR_TEXTS[i]+REPLICATION_TEXTS[i]+ORDINARY[i]+DIVERSE[i]+CLEAN[i]+CHALLENGE[i]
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
        'status':'PARENT_ADMISSION_FAILED','scope':'bounded empty-workspace exploration; same frozen heads and raw latent impulses, no routing targets'}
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
        def pop(db):
            return SocialPopulation(db,[*[OfflineMemo(c) for c in cores],Distractor()],
                width=width,credit_policy='isolated-activation-v2',impulse_source_sha256=digest)
        report['training']={}
        for seed in (7,19,41):
            db=Cooperation(root/f'seed-{seed}.sqlite')
            try:
                p=pop(db);rng=random.Random(seed);rows=[]
                for i in range(600):
                    goal=rng.randrange(3);a,b=[rng.choice(s) for s in trainsets]
                    _,payload,oracle,_=task(goal,a,b)
                    v=vectors[goal][i%len(vectors[goal])]
                    rows.append(p.run('s',f'train-{i}',v,payload,oracle,
                        oracle_id='instruction-utility-v1',shots=i%3,seed=rng.randrange(2**63)))
                report['training'][str(seed)]=stats(rows)
            finally:db.close()
        impulse=LatentImpulse(FrozenPrefix(store,16,pooling='token-l2-mean-v1'),root/'impulse')
        t0=perf_counter()
        final_vectors=[[impulse.encode(x) for x in g] for g in final_tokens]
        report['projection']['shared']['encode_final_seconds']=perf_counter()-t0
        del impulse;gc.collect()
        report['instruction_vectors']={'train':vectors,'held':final_vectors}
        for seed in (7,19,41):
            db=Cooperation(root/f'seed-{seed}.sqlite')
            try:
                old_heads=db.db.execute('SELECT * FROM social_heads_v1 ORDER BY owner,peer,revision').fetchall()
                # No evaluation arm may update heads; policy has no effect on
                # normal participation unless the workspace is initially empty.
                baseline=None
                for mode,(shots,empty_shots) in SETTINGS.items():
                    p=pop(db);rows=[]
                    for goal in range(3):
                        for i,(a,b) in enumerate(zip(held[0],held[1][2:]+held[1][:2])):
                            _,payload,oracle,_=task(goal,a,b)
                            v=final_vectors[goal][i%len(final_vectors[goal])]
                            rows.append(p.run('s',f'eval-{mode}-{goal}-{i}',v,payload,oracle,
                                oracle_id='instruction-utility-v1',learn=False,recall=True,
                                shots=shots,empty_shots=empty_shots,shot_recall=bool(shots or empty_shots),
                                seed=seed*1000+i))
                    if baseline is None:baseline=rows
                    for row,old in zip(rows,baseline):
                        if row['self_activated']!=old['self_activated'] or row['scores']!=old['scores']:
                            raise RuntimeError('frozen local heads changed')
                        if empty_shots and old['members'] and (row['candidate']!=old['candidate']
                            or row['verified']!=old['verified'] or row['core_calls']!=old['core_calls']):
                            raise RuntimeError('empty-only policy changed nonempty workspace')
                    empty=[(row,old) for row,old in zip(rows,baseline) if not old['members']]
                    report['arms'].setdefault(mode,{})[str(seed)]={
                        **stats(rows),'by_goal':{str(g):attribution(rows[g*8:(g+1)*8],g) for g in range(3)},
                        'empty_baseline_cases':len(empty),'recovered_empty':sum(row['verified'] for row,_ in empty),
                        'lost_nonempty':sum(old['verified'] and not row['verified'] for row,old in zip(rows,baseline)),
                        'shots_used':sum(len(row['shot_ids']) for row in rows),
                        'oracle_calls':sum(row['oracle_calls'] for row in rows),
                        'memo_actual_parent_forwards':sum(c.forwards for c in p.cores.values() if isinstance(c,OfflineMemo))}
                if db.db.execute('SELECT * FROM social_heads_v1 ORDER BY owner,peer,revision').fetchall()!=old_heads:
                    raise RuntimeError('evaluation mutated frozen heads')
            finally:db.close()
        report['status']='COMPLETED'
    report['elapsed_seconds']=perf_counter()-start;_write(root/'report.json',report)
    summary={'status':report['status'],'elapsed_seconds':report['elapsed_seconds'],
        'admissions':{k:v['report']['admitted'] for k,v in parents.items()},
        'training':report.get('training',{}),'projection':{k:{'rank':v['manifest']['rank'],'training_cases':v['manifest']['training_cases'],
                          'variance':v['manifest']['retained_variance'],'fit_load_seconds':v['fit_load_seconds'],
                          'encode_train_seconds':v['encode_train_seconds'],'encode_final_seconds':v.get('encode_final_seconds')}
                      for k,v in report['projection'].items()},'arms':report['arms']}
    print(json.dumps(summary,indent=2));return 0


if __name__=='__main__':raise SystemExit(main())
