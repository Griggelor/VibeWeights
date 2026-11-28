"""Real frozen Qwen3 form readout vs an intentionally fallible reference peer.

All-active isolates post-forward conflict negotiation from routing. The two
arms use the exact same admitted fragment object in the same process, separate
SQLite sessions, and identical oracle and inputs. No pretrained-specific
form competency claim. No result-based tuning.
"""
import argparse
import json
from pathlib import Path
from time import perf_counter
from vibeweights.coalition import Cooperation
from vibeweights.qwen3_fragments import MODEL_ID,REVISION,extract,FragmentStore,_hash,_write
from vibeweights.fragment_adapters import FrozenPrefix,FragmentCompetence,fit_experiment
from vibeweights.fragment_social_ports import FragmentPortCore,pack_tokens
from vibeweights.social_learning import SocialPopulation,SocialFragmentCore
from vibeweights.social_conflicts import POLICY
from probe_real_fragment_social import FORM_TRAIN,FORM_ADMISSION,FORM_USAGE
from probe_social_credit import NEW_FORM
from probe_local_learning import FINAL_FORM,GROWTH_FORM,COORD_FORM,DEFERENCE_FORM

HELD=[
 ('Who painted the fence?',1),('The fence was painted blue.',0),
 ('Where should I park the bicycle?',1),('The bicycle is behind the shed.',0),
 ('Did the committee approve the proposal?',1),('The committee approved the proposal.',0),
 ('Can you reach the upper shelf?',1),('I reached the upper shelf.',0),
 ('Which path crosses the meadow?',1),('The path crosses the meadow.',0),
 ('Have you packed the suitcase?',1),('The suitcase is already packed.',0),
 ('Why is the fountain empty?',1),('The fountain is empty today.',0),
 ('Will the orchestra rehearse again?',1),('The orchestra rehearses on Monday.',0)]


class ConstantPeer:
    id='peer'
    output_width=2
    artifact_sha256=_hash({'constant-conflict-reference':[0.,.25]})
    def contribute(self,payload):return (0.,.25)


def run(pop,session,ep,case,policy,learn):
    tokens,label=case;target=(0.,.25*(2*label-1))
    def oracle(v):return v==target,max(-1.,1.-2*sum(abs(a-b) for a,b in zip(v,target)))
    return pop.run(session,ep,[0.,1.,0.],pack_tokens(tokens,tokens),oracle,
        oracle_id='form-conflict-v1',all_active=True,learn=learn,proposal_policy=policy)


def stats(rows):
    return {'cases':len(rows),'passed':sum(v['verified'] for v in rows),
            'core_calls':sum(v['core_calls'] for v in rows),
            'unresolved':sum(bool(v['proposal_coordination']['conflicts']) for v in rows),
            'yielded':sum(len(v.get('conflict_negotiation',{}).get('yielded',[])) for v in rows),
            'rows':rows}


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
    def cases(rows):return [(tuple(tokenizer.encode(t,add_special_tokens=False)),y) for t,y in rows]
    root=args.output.resolve();root.mkdir(parents=True,exist_ok=False)
    extract(snapshot,root/'fragments',model_id=MODEL_ID,revision=REVISION,origin='PRETRAINED',scales=[6,8,16])
    store=FragmentStore(root/'fragments',device='cpu',max_tokens=63)
    enc=FrozenPrefix(store,6,pooling='last-l2-v1')
    training,admit,usage,held=map(cases,(FORM_TRAIN,FORM_ADMISSION,FORM_USAGE,HELD))
    prior=training+admit+usage+cases(NEW_FORM+FINAL_FORM+GROWTH_FORM+COORD_FORM+DEFERENCE_FORM)
    if {x for x,_ in held}&{x for x,_ in prior}:raise RuntimeError('conflict holdout overlap')
    spec=fit_experiment(enc,training,admit,topic='form',training_oracle='readout-train-v1',
        holdout_oracle='readout-admission-v1',output=root/'form',conditioning='train-centered-radius-v1')
    report={'source':store.manifest['source'],'readout':spec,'usage_texts':FORM_USAGE,
            'holdout_texts':HELD,'arms':{},'status':'READOUT_ADMISSION_FAILED',
            'scope':'real form readout vs constant positive analytic peer; forced evaluation; not general conflict reasoning'}
    if spec['report']['admitted']:
        core=FragmentPortCore(SocialFragmentCore('real',FragmentCompetence(enc,root/'form')),port=1,scale=.25)
        peer=ConstantPeer()
        for name,policy,learn in [('exact','exact-alternatives-v1',True),
                                  ('historical',POLICY,True),('frozen',POLICY,False)]:
            path=root/f'{name}.sqlite';db=Cooperation(path)
            try:
                pop=SocialPopulation(db,[core,peer],width=3,credit_policy='isolated-activation-v2')
                train=stats([run(pop,name,f'usage-{i}',v,policy,learn) for i,v in enumerate(usage)])
            finally:db.close()
            db=Cooperation(path)
            try:
                pop=SocialPopulation(db,[core,peer],width=3,credit_policy='isolated-activation-v2')
                test=stats([run(pop,name,f'held-{i}',v,policy,False) for i,v in enumerate(held)])
            finally:db.close()
            report['arms'][name]={'policy':policy,'learn':learn,'core_sha256':core.artifact_sha256,
                                  'training':train,'holdout':test}
        report['status']='COMPLETED'
    report['elapsed_seconds']=perf_counter()-start
    _write(root/'report.json',report)
    summary={'status':report['status'],'elapsed_seconds':report['elapsed_seconds'],
        'admitted':spec['report']['admitted'],
        'arms':{name:{'core_sha256':v['core_sha256'],**{stage:{k:val for k,val in v[stage].items() if k!='rows'}
                    for stage in ('training','holdout')}} for name,v in report['arms'].items()}}
    print(json.dumps(summary,indent=2))
    return 0


if __name__=='__main__':raise SystemExit(main())
