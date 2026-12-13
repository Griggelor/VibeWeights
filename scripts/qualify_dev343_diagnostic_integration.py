"""Scoped dev343 integration: immutable diagnostic code, never admission."""
import argparse,hashlib,json,zipfile,subprocess,re
from pathlib import Path
CANDIDATE='487a7d36ef477b8d6afe921cbcad52f92c9cc814'
PREDECESSOR='c8e6b29867635cd48fa8f400902ad11a9c441094'
MAIN='418e71c21a4c43473b50097a4e27590114e530af'
HISTORICAL='4f365fa1833499040082a25b6e59f2155b8eb533'
FILES={'.github/workflows/phi-local-rule-acquisition.yml':'cd4dec1456ee81d6632a6ca5fa5d3fc22ebfede1','docs/DEVELOPMENT_CONTINUATION_DEV343.md':'b255ec028f211742c4dd17f693b389a25da27c42','scripts/probe_phi_local_rule_acquisition.py':'c8f6775c02e1545eb146b409f69bd0f4222ff939','tests/test_phi_local_rule_acquisition.py':'d93da738a0ad0900b8d74e73ebedcd38b06973ae'}
CONTRACT='dev343-diagnostic-integration-qualification-v1'
ROOT=Path(__file__).resolve().parents[1]
PLAN=ROOT/'evidence/v08-dev343-diagnostic-integration-pins.json'
ARMS=('a','b','a-control','b-control')
SHARED={'a-control.safetensors':'76af628b13ee5e2129fb1de25a681f035b727171073111261b1b9616bfc9bdca','a.safetensors':'38a4765f39a023f50bad85b5dfa5b99dd15cb8ed9699d0d29d1ab98e1a15abb2','b-control.safetensors':'b6759752549a6511540f72299496f4c31327c909c95a80f48814b6b6ec5a8655','b.safetensors':'0f254107958e331e19f61fd674ab0c982a1289825e73b4d38961e394ab8eac8b','preheld.json':'c57ea3ab2441df82c9d966c9eb7cd3f4ec0b1f450800597f184c7f561d3c8258','pretraining.json':'5db2c02c1558f7bc25a518c6ecd34be64c67d27b02cefdfbeb16ae40b836ba72','report.json':'4710e2698aee8eced011ebdfedb41ba6c5c57af0e3e042c0f9263b700b053ea0'}
PINS={
'historical-pre':dict(run=48553117763,head=HISTORICAL,id=16412101727,name='phi-local-rule-acquisition-pre-cold',bytes=11798946,sha256='d8dc10d1cc8658e8216465850ff5776a8d82083460bacb5006d7b4e75a8ecf27',members=SHARED),
'historical-final':dict(run=48553117763,head=HISTORICAL,id=16413831995,name='phi-local-rule-acquisition',bytes=11807823,sha256='562406cc83d6b81b71bb38bd3848bb1f495e70a9287a2f5833f9054d9d64bfdf',members={**SHARED,'cold.json':'42ed647374572a1009660e2834343f018fba669e0a3e82e826d8f1f7d6c46454'}),
'canceled':dict(run=49030866560,head=CANDIDATE,id=16652921839,name='phi-local-rule-acquisition',bytes=5878554,sha256='19a1f298a9e3b15d92a7ea38d3125abb0db75ae5381ebc31ec00ede6f6408290',members={'a.safetensors':'857608fc66f0cca96aba6689e75ba688ead94ec038bde0a07a15ab20f4ba4a39','b.safetensors':'1db20f3ec8a076792c5fa9458c0e78185108341df562c38a5bb0067542d71455','pretraining.json':SHARED['pretraining.json']})}
def require(ok,msg):
    if not ok:raise RuntimeError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],text=True).strip()
def tree_check():
    require(git('rev-parse',MAIN+'^{tree}')==git('rev-parse',PREDECESSOR+'^{tree}'),'exact predecessor tree')
    require(set(git('diff','--name-only',PREDECESSOR,CANDIDATE).splitlines())==set(FILES),'exact four-file candidate')
    for p,s in FILES.items():
        require(git('rev-parse',CANDIDATE+':'+p)==git('rev-parse',HISTORICAL+':'+p)==s,'exact original blob '+p)
        require(git('ls-tree',CANDIDATE,p).split()[0]==git('ls-tree',HISTORICAL,p).split()[0]=='100644','exact file mode')
        require(git('ls-tree',MAIN,p)=='','new original path')
    require(git('rev-parse','refs/remotes/origin/main')==MAIN,'live main still exact predecessor')
    return git('rev-parse',CANDIDATE+'^{tree}')

def digest(x,n=64):return isinstance(x,str) and re.fullmatch('[0-9a-f]{'+str(n)+'}',x) is not None
def check_plan(p):
    require(set(p)=={'contract','scope','historical','recovery','audit'} and p['contract']==CONTRACT and p['historical']==PINS and p['scope'] in ('historical','final'),'fixed integration plan')
    if p['scope']=='historical':
        require(p['recovery'] is p['audit'] is None,'no premature final pins');return False
    for k,n,members in (('recovery','dev343-staged-recovery-aggregate',{'report.json','preheld.json'}),('audit','independent-rule-assessment-audit',{'audit.json'})):
        v=p[k]
        require(isinstance(v,dict) and set(v)==set(PINS['canceled']) and v['name']==n and type(v['run']) is int and v['run']>0 and type(v['id']) is int and v['id']>0 and type(v['bytes']) is int and v['bytes']>0 and digest(v['head'],40) and digest(v['sha256']) and set(v['members'])==members and all(digest(x) for x in v['members'].values()),'exact final artifact pin')
    require(p['recovery']['run']==49118146186 and p['recovery']['head']=='c8de2f78fbb2a347233dae1f57da5455c5177c17','fixed recovery source')
    return True
def load(folder,pin):
    p=folder/f"{pin['id']}.zip"
    require(p.stat().st_size==pin['bytes'],'exact archive size')
    with p.open('rb') as f:require(hashlib.file_digest(f,'sha256').hexdigest()==pin['sha256'],'exact outer digest')
    with zipfile.ZipFile(p) as z:
        require(z.testzip() is None and len(z.namelist())==len(pin['members']) and set(z.namelist())==set(pin['members']),'exact member set and CRC')
        out={n:z.read(n) for n in z.namelist()}
    require({n:sha(v) for n,v in out.items()}==pin['members'],'exact member hashes')
    return out
def historical(folder):
    pre,final,canceled=[load(folder,p) for p in PINS.values()]
    require(pre=={k:final[k] for k in pre},'exact historical pre/final bytes')
    h=json.loads(final['report.json']);c=json.loads(final['cold.json']);p=json.loads(final['preheld.json']);t=json.loads(final['pretraining.json'])
    require(h['contract']=='dev343-local-rule-acquisition-v1' and h['status']=='COMPLETED' and h['training_steps']==192 and h['source_unchanged'] and h['pretraining_gate'] and not any(h[k] for k in ('admission','dev337_gate_waiver','semantic_gain_pass','fact_acquisition_pass','assimilation_pass','autonomous_growth_pass','bounded_rule_gate')),'historical completed negative diagnostic')
    require(c==dict(cold_exact=True,source=h['source'],training_steps=0,pretraining_baseline=h['pretraining_baseline'],held_baseline=h['held_baseline'],held=h['held']),'exact historical cold')
    require(t==dict(cohort=h['cohort'],source=h['source'],baseline=h['pretraining_baseline'],gate=True,training_steps=0) and p==dict(cohort=h['cohort'],source=h['source'],material=h['material'],validation=h['validation'],pretraining_sha256=h['pretraining_sha256'],training_steps=192,gate=False) and h['pretraining_sha256']==sha(final['pretraining.json']) and h['preheld_sha256']==sha(final['preheld.json']),'historical pretraining/preheld provenance')
    require(set(h['material'])==set(ARMS),'all historical arms')
    for arm,m in h['material'].items():
        require(m['file_sha256']==sha(final[arm+'.safetensors']) and len(m['training']['steps'])==48 and m['training']['after']==m['state_sha256'],'historical material and step receipt')
    require(h['validation']['summary']['paired']==h['held']['summary']['paired']==0 and h['validation']['summary']['rule']==16 and h['held']['summary']['rule']==24 and h['held_baseline']['summary']['explicit_paired']==12 and h['held']['summary']['text_retained']==4 and len(h['held']['rows'])==28,'historical negative result')
    require(canceled['pretraining.json']==final['pretraining.json'] and set(canceled)=={'pretraining.json','a.safetensors','b.safetensors'},'canceled partial preserved, not resumed')
    return h
def final_check(folder,p,h,tree):
    require(check_plan(p),'BLOCKED: exact complete recovery and independent audit')
    f=load(folder,p['recovery']);r=json.loads(f['report.json']);v=json.loads(f['preheld.json']);a=json.loads(load(folder,p['audit'])['audit.json'])
    require(r['contract']=='dev343-staged-rule-recovery-v1' and r['status']=='COMPLETED' and r['canceled_run']==49030866560 and r['original_run_status']=='cancelled' and r['cohort']==h['cohort'] and r['source']==h['source'] and r['training_steps']==192 and r['per_shard_same_host_cold_exact'] and not any(r[k] for k in ('single_host_study','original_gate_arithmetic','admission','dev337_gate_waiver')),'separate complete staged negative recovery')
    require(r['preheld_sha256']==sha(f['preheld.json'])==a['preheld_sha256'] and v['validation']==r['validation'] and v['gate'] is False and len(r['validation_shards'])==10 and len(r['held_shards'])==14 and len(r['validation']['rows'])==20 and len(r['held']['rows'])==28,'full fixed staged cohort')
    m=r['material'];require(m['training_steps']==192 and set(m['arms'])==set(ARMS) and m['matched_training_profile'] is False and m['single_host_training'] is False and not m['admission'],'mixed host profiles preserved')
    require(a['contract']=='dev343-independent-staged-assessment-audit-v1' and a['scope']=='final' and a['run']==p['recovery']['run'] and a['head']==p['recovery']['head'] and a['cohort']==r['cohort'] and a['manifest_sha256']==r['manifest_sha256'] and a['validation_summary']==r['validation']['summary'] and a['held_summary']==r['held']['summary'] and a['held_baseline_summary']==r['held_baseline']['summary'] and a['validation_rows']==20 and a['held_rows']==28 and a['validation_counts']['generations']==120 and a['held_counts']['generations']==168 and a['held_counts']['baseline_generations']==104 and len(a['artifacts'])==60 and a['per_shard_same_host_cold_exact'] and not any(a[k] for k in ('validation_gate','original_gate_arithmetic','single_host_study','admission','dev337_gate_waiver')),'complete independent assessment audit')
    ta=a['training_audit'];require(ta['all_four_arms_audited'] and ta['training_steps']==192 and ta['saved_checkpoint_tensors']==112 and ta['run']==a['run'] and ta['head']==a['head'] and not ta['admission'],'independent full training receipt audit')
    require(a['artifacts']['dev343-staged-recovery-aggregate']==p['recovery']['members'] and a['artifacts']['original-canceled-partial']==PINS['canceled']['members'],'exact audit original bindings')
    return dict(contract=CONTRACT,candidate=CANDIDATE,candidate_tree=tree,predecessor=MAIN,exact_original_blobs=FILES,historical_run=48553117763,reconciled_run=49030866560,reconciled_status='cancelled',recovery_run=p['recovery']['run'],independent_audit_run=p['audit']['run'],historical_bounded_rule_gate=False,recovery_original_gate_arithmetic=False,scope='immutable-diagnostic-code-only',diagnostic_integration_evidence_pass=True,single_host_recovery_equivalence=False,reconciled_whole_study_pass=False,new_training_authorized=False,semantic_qualification=False,dev337_gate_waiver=False,admission=False,merge_executed=False)
if __name__=='__main__':
    q=argparse.ArgumentParser();q.add_argument('--folder',type=Path,required=True);q.add_argument('--output',type=Path,required=True);a=q.parse_args();p=json.loads(PLAN.read_bytes());enabled=check_plan(p);h=historical(a.folder);tree=tree_check()
    result=final_check(a.folder,p,h,tree) if enabled else dict(contract=CONTRACT,scope='historical-preflight-only',candidate=CANDIDATE,candidate_tree=tree,predecessor=MAIN,historical_negative_gate=True,diagnostic_integration_evidence_pass=False,final_recovery_required=True,admission=False,merge_executed=False)
    a.output.write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
