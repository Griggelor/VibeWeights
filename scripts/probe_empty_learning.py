"""dev59: retention of local experience acquired via empty-workspace shots."""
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
from probe_empty_workspace import FINAL_INSTRUCTIONS as ADAPT_INSTRUCTIONS, FINAL_TEXTS as EMPTY_TEXTS

FINAL_INSTRUCTIONS=[
 ['Evaluate the opinion expressed about the experience in the introductory account.',
  'Report the emotional valence of the first of the supplied excerpts.',
  'Distinguish a positive appraisal from a negative appraisal in message A.',
  'Determine whether the opening author approves of what happened.'],
 ['Determine the communicative purpose of the last utterance: asking or stating.',
  'Report whether the second excerpt constitutes a request for information.',
  'Distinguish an interrogative from a declaration in message B.',
  'Determine whether the closing speaker seeks an answer.'],
 ['Evaluate the introductory opinion and determine the communicative purpose of the last utterance.',
  'Report emotional valence for the first excerpt and request-for-information status for the second.',
  'Distinguish positive from negative appraisal in A and interrogative from declaration in B.',
  'Determine whether the opening author approves and whether the closing speaker seeks an answer.']]
FINAL_TEXTS=[
 [('The harp performance was an unforgettable pleasure.',1),('The harp performance was an intolerable ordeal.',0),
  ('The upholstery work was exceptionally skillful.',1),('The upholstery work was shockingly poor.',0),
  ('Our visit to the planetarium was truly delightful.',1),('Our visit to the planetarium was deeply disappointing.',0),
  ('The cobbled courtyard was beautifully restored.',1),('The cobbled courtyard was carelessly ruined.',0)],
 [('When does the pottery class end?',1),('The pottery class ends at noon.',0),
  ('Who refilled the bird feeder?',1),('The caretaker refilled the bird feeder.',0),
  ('Can we borrow the brass compass?',1),('We borrowed the brass compass.',0),
  ('Which cabinet contains the ink bottles?',1),('The lower cabinet contains the ink bottles.',0)]]
SETTINGS={'frozen-empty':(False,0,1),'natural-learn':(True,0,0),
          'empty-learn':(True,0,1),'unconditional-learn':(True,1,0)}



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
    oldheld={tokens(t) for g in HELD_INSTRUCTIONS+DEPTH_HELD_INSTRUCTIONS+REPLAY_HELD_INSTRUCTIONS+GROWTH_INSTRUCTIONS+CREDIT_INSTRUCTIONS+RANK_INSTRUCTIONS+NONLINEAR_INSTRUCTIONS+REPLICATION_INSTRUCTIONS+ADAPT_INSTRUCTIONS for t in g}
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
    for i in range(2):seen[i]+=RANK_TEXTS[i]+CREDIT_TEXTS[i]+NONLINEAR_TEXTS[i]+REPLICATION_TEXTS[i]+ORDINARY[i]+DIVERSE[i]+CLEAN[i]+CHALLENGE[i]+EMPTY_TEXTS[i]
    adapt=[cases(SENT_USAGE+prior.NEW_SENT),cases(FORM_USAGE+prior.NEW_FORM)]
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
        'status':'PARENT_ADMISSION_FAILED','scope':'matched post-exploration learning retention; no routing targets'}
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
        adapt_vectors=[[impulse.encode(tokens(t)) for t in g] for g in ADAPT_INSTRUCTIONS]
        # Prior dev58 instruction probes are now explicitly adaptation data.
        # Neither new final instructions nor their payloads enter adaptation.
        del impulse;gc.collect()
        report['adaptation_instructions']=ADAPT_INSTRUCTIONS
        report['adaptation']={}
        for seed in (7,19,41):
            source_db=Cooperation(root/f'seed-{seed}.sqlite')
            try:
                genesis=source_db.db.execute('SELECT * FROM social_heads_v1 ORDER BY owner,peer,revision').fetchall()
                draws=[(goal,i) for i in range(len(adapt[0])) for goal in range(3)]
                if len(adapt[0])!=len(adapt[1]):raise RuntimeError('adaptation pair mismatch')
                random.Random(seed).shuffle(draws)
                report['adaptation'][str(seed)]={}
                for mode,(learn,shots,empty_shots) in SETTINGS.items():
                    db=Cooperation(root/f'{seed}-{mode}.sqlite')
                    try:
                        source_db.db.backup(db.db)
                        if db.db.execute('SELECT * FROM social_heads_v1 ORDER BY owner,peer,revision').fetchall()!=genesis:
                            raise RuntimeError('matched genesis mismatch')
                        p=pop(db);rows=[]
                        for n,(goal,i) in enumerate(draws):
                            _,payload,oracle,_=task(goal,adapt[0][i],adapt[1][(i+5)%len(adapt[1])])
                            r=p.run('s',f'adapt-{n}',adapt_vectors[goal][i%4],payload,oracle,
                                oracle_id='instruction-utility-v1',learn=learn,shots=shots,empty_shots=empty_shots,
                                shot_recall=bool(shots or empty_shots),seed=seed*1000+n,
                                peer_credit_policy='counterfactual-shot-v1')
                            rows.append(r)
                        after=db.db.execute('SELECT * FROM social_heads_v1 ORDER BY owner,peer,revision').fetchall()
                        if not learn and after!=genesis:raise RuntimeError('frozen control changed')
                        report['adaptation'][str(seed)][mode]={**stats(rows),
                            'empty_shots':sum(bool(r.get('empty_shots',{}).get('triggered')) for r in rows),
                            'verified_empty_shots':sum(r['verified'] and bool(r.get('empty_shots',{}).get('triggered')) for r in rows),
                            'updates':sum(len(r['updates']) for r in rows),
                            'negative_peer_updates':sum(u['peer']!='' and u['reward']<0 for r in rows for u in r['updates']),
                            'new_head_rows':len(after)-len(genesis)}
                    finally:db.close()
            finally:source_db.close()
        # Encode entirely new instructions only after ALL adaptation arms finish.
        impulse=LatentImpulse(FrozenPrefix(store,16,pooling='token-l2-mean-v1'),root/'impulse')
        t0=perf_counter()
        final_vectors=[[impulse.encode(x) for x in g] for g in final_tokens]
        report['projection']['shared']['encode_final_seconds']=perf_counter()-t0
        del impulse;gc.collect()
        report['instruction_vectors']={'train':vectors,'adapt':adapt_vectors,'held':final_vectors}
        permutation=(0,2,3,1,4,6,7,5)
        for seed in (7,19,41):
            for mode in SETTINGS:
                db=Cooperation(root/f'{seed}-{mode}.sqlite')
                try:
                    old_heads=db.db.execute('SELECT * FROM social_heads_v1 ORDER BY owner,peer,revision').fetchall()
                    out={}
                    for empty_shots in (0,1):
                        p=pop(db);rows=[]
                        for goal in range(3):
                            for i,a in enumerate(held[0]):
                                b=held[1][permutation[i]]
                                _,payload,oracle,_=task(goal,a,b)
                                rows.append(p.run('s',f'eval-{empty_shots}-{goal}-{i}',final_vectors[goal][i//2],payload,oracle,
                                    oracle_id='instruction-utility-v1',learn=False,empty_shots=empty_shots,
                                    shot_recall=bool(empty_shots),seed=seed*1000+i))
                        out['natural' if not empty_shots else 'with_empty_shot']={
                            **stats(rows),'by_goal':{str(g):attribution(rows[g*8:(g+1)*8],g) for g in range(3)},
                            'shots_used':sum(len(row['shot_ids']) for row in rows),
                            'oracle_calls':sum(row['oracle_calls'] for row in rows)}
                    report['arms'].setdefault(mode,{})[str(seed)]=out
                    if db.db.execute('SELECT * FROM social_heads_v1 ORDER BY owner,peer,revision').fetchall()!=old_heads:
                        raise RuntimeError('evaluation mutated heads')
                finally:db.close()
        report['status']='COMPLETED'
    report['elapsed_seconds']=perf_counter()-start;_write(root/'report.json',report)
    summary={'status':report['status'],'elapsed_seconds':report['elapsed_seconds'],
        'admissions':{k:v['report']['admitted'] for k,v in parents.items()},
        'training':report.get('training',{}),'adaptation':report.get('adaptation',{}),'projection':{k:{'rank':v['manifest']['rank'],'training_cases':v['manifest']['training_cases'],
                          'variance':v['manifest']['retained_variance'],'fit_load_seconds':v['fit_load_seconds'],
                          'encode_train_seconds':v['encode_train_seconds'],'encode_final_seconds':v.get('encode_final_seconds')}
                      for k,v in report['projection'].items()},'arms':report['arms']}
    print(json.dumps(summary,indent=2));return 0


if __name__=='__main__':raise SystemExit(main())
