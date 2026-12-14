"""Actual text participation of two complete independent Granite copies.

Small bounded technical transport test; not learned native competence or
semantic perception. Fixed generic unit impulse, prospective full-answer
grammar and independent native text, no topic-to-owner assignment.
"""
import argparse,json,hashlib,shutil,re
from pathlib import Path
from vibeweights.coalition import Cooperation
from vibeweights.social_learning import SocialPopulation
from vibeweights.social_native_text import POLICY
from vibeweights.owned_native_text_peer import OwnedNativeTextPeer
from vibeweights.native_full_material import stage,verify,state_sha
from vibeweights.dialogue_learning import pin
from vibeweights.qwen3_fragments import _hash
from probe_native_bootstrap_comparison import load_candidate,model_hash,require
from probe_conversational_fact_offspring import canonical,dump
CONTRACT='dev508-actual-owned-native-text-v1'
OWNERS=('granite-one','granite-two')
IMPULSE=pin(['constant-unit-text-transport-control-v1',1])
BUDGET=dict(max_members=2,max_native_calls=2,max_output_tokens=48,max_total_output_tokens=96)
CASES=(('practice-one','Denmark','Copenhagen'),('practice-two','Finland','Helsinki'),
       ('practice-three','Sweden','Stockholm'),('practice-four','Austria','Vienna'),
       ('natural','Portugal','Lisbon'),('removal','Poland','Warsaw'))
def setup():
    import torch
    torch.set_num_threads(2);torch.set_num_interop_threads(1);torch.manual_seed(508)
def cohort():
    return [dict(id=id,country=c,answer=a,question='What is the capital of '+c+'? Answer with the city name only.')
            for id,c,a in CASES]
def oracle(row):
    city=re.escape(row['answer'].casefold());country=re.escape(row['country'].casefold())
    pattern=r'(?:'+city+r'|the capital of '+country+r' is '+city+r'|'+city+r' is the capital of '+country+r')[.!]?'
    def assess(values):
        ok=bool(values) and all(re.fullmatch(pattern,' '.join(v.strip().casefold().split())) is not None for v in values)
        return ok,1. if ok else -1. if values else 0.
    return assess
def materialize(output,material):
    from huggingface_hub import snapshot_download
    setup();output.mkdir(parents=True,exist_ok=False);material.mkdir()
    m,t,info=load_candidate('granite',offline=True)
    state=model_hash(m);require(state==info['state_sha256'],'exact native source')
    payload=sum(x.numel()*x.element_size() for x in m.state_dict().values())
    require(shutil.disk_usage(material).free>=2*payload+512*1024**2,'two independent full material disk budget')
    root=Path(snapshot_download(repo_id=info['repo'],revision=info['revision'],local_files_only=True))
    manifests={}
    for owner in OWNERS:
        d=stage(m,info,root,material/owner,owner=owner,expected_state=state)
        manifests[owner]=d
        shutil.copyfile(material/owner/'manifest.json',output/(owner+'-manifest.json'))
    require(len(set(manifests.values()))==2 and model_hash(m)==state,'independent owner manifests, immutable source')
    # No hardlinks or shared weight storage.
    a,b=(verify(material/o,manifests[o]) for o in OWNERS)
    require(a['tensors']==b['tensors'],'exact clone tensor content')
    for e in a['tensors'].values():
        pa=material/OWNERS[0]/'weights'/e['file'];pb=material/OWNERS[1]/'weights'/e['file']
        require(not pa.samefile(pb),'independent owned weight files')
    dump(output/'report.json',dict(contract=CONTRACT,status='MATERIAL_STAGED',source=info,manifests=manifests,
           owned_payload_bytes=2*payload,source_unchanged=True,cohort=cohort(),impulse_sha256=IMPULSE,
           semantic_perception_tested=False,training_steps=0,admission=False,full_material_uploaded=False))
def run(output,material):
    setup();report=json.loads((output/'report.json').read_text(encoding='utf-8'))
    require(report['contract']==CONTRACT and report['status']=='MATERIAL_STAGED' and report['cohort']==cohort(),'exact staged source')
    a,b=[OwnedNativeTextPeer(o,material/o,report['manifests'][o]) for o in OWNERS]
    require(a.state_sha256==b.state_sha256==report['source']['state_sha256'] and a.artifact_sha256!=b.artifact_sha256,'independent native clone owners')
    def population(c,peers):return SocialPopulation(c,peers,width=1,credit_policy=POLICY,impulse_source_sha256=IMPULSE)
    c=Cooperation(output/'social.sqlite');session='native-text-508';receipts=[]
    def episode(p,row,*,all_active=False,learn=True,intervention=None):
        return p.run(session,row['id'],[1.],row['question'],oracle(row),oracle_id='capital-full-answer-v1',
                     all_active=all_active,learn=learn,text_budget=BUDGET,selection_intervention=intervention)
    try:
        p=population(c,[a]);rows=cohort()
        receipts.append(episode(p,rows[0],all_active=True))
        before=p._head(session,a.id,'')[1:]
        p=p.extend(session,[b],expected_sha=_hash(p.spec),allow_reference=True)
        require(p._head(session,a.id,'')[1:]==before and p._head(session,b.id,'')[1]==0,'neutral new clone and retained parent head')
        for row in rows[1:4]:
            receipts.append(episode(p,row,all_active=True))
        heads={o:dict(score=float(p._head(session,o,'')[0][0]),revision=p._head(session,o,'')[1]) for o in OWNERS}
        # Natural activation not forced, no weight fitting, no held head update.
        natural=episode(p,rows[4],learn=False);receipts.append(natural)
        require(not natural['updates'] and natural['released'] is None,'frozen native text natural episode')
        for r in receipts:
            if len(r['members'])==2:
                require(r['contributions'][a.id]==r['contributions'][b.id],'native duplicate text parity')
                if r['verified']:
                    require(all(v==0 for v in r['marginal'].values()),'verified duplicate has zero marginal utility')
        # Actual frozen comparison on disposable copies of the SAME source.
        comparison={}
        for arm,mode in [('included','include'),('excluded','exclude')]:
            cc=Cooperation()
            try:
                c.db.backup(cc.db);q=population(cc,[a,b])
                r=episode(q,rows[5],learn=False,intervention=(b.id,mode))
                require(not r['updates'] and not r['historical'] and r['released'] is None,'frozen matched removal')
                comparison[arm]=r
            finally:cc.close()
        require(c.db.execute('SELECT COUNT(*) FROM social_episodes_v1 WHERE session=?',(session,)).fetchone()==(5,),
                'disposable comparison did not affect original history')
        require(c.db.execute('PRAGMA quick_check').fetchall()==[('ok',)],'native social journal integrity')
        report.update(status='COMPLETED',receipts=receipts,heads_before_natural=heads,comparison=comparison,
                      natural_members=natural['members'],native_core_calls=sum(r['core_calls'] for r in receipts)+sum(r['core_calls'] for r in comparison.values()),
                      local_head_updates=sum(len(r['updates']) for r in receipts),text_transport_verified=True,
                      independent_native_competence_claim=False,cooperative_gain_proven=False,
                      production_selection=False,semantic_disposition='EXACT_REFERENCE_GRAMMAR_ONLY')
        dump(output/'report.json',report)
    finally:c.close()
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--phase',choices=('prepare','stage','run'),required=True)
    p.add_argument('--output',type=Path);p.add_argument('--material',type=Path);a=p.parse_args()
    if a.phase=='prepare':
        setup();load_candidate('granite')
    elif a.phase=='stage':materialize(a.output,a.material)
    else:run(a.output,a.material)
