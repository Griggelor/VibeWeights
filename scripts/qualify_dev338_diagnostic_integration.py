"""Read-only dev338 diagnostic integration evidence. No model execution."""
import argparse,hashlib,json,zipfile,subprocess
from pathlib import Path
CANDIDATE='19796a6bc6933cd5c55d83b0698f09afceb14999'
PREDECESSOR='385f060206429b179924b690d93a03cb0162b777'
MAIN='c5dff8588054968e838ffcaeedb8cffdfb193eb1'
HISTORICAL='d9557f542f79e7a1d0f7319e4c4b37b409aa8564'
FILES={'.github/workflows/phi-exact-scope-binding.yml':'4d24e37044f22eab37f18649c415ae9d58f80103','docs/DEVELOPMENT_CONTINUATION_DEV338.md':'534075a9097179eaa0a0df9648a0b3fecebe44f5','scripts/probe_phi_exact_scope_binding.py':'f9ecb4cf1bfa98f2890bd5a6b9e39762b1bf27fc','tests/test_phi_exact_scope_binding.py':'a0eea6faa4dba5631f9e40fb7d6d9ccaebddbf9b'}
PINS={
16323743715:('35c00b0b515b46d563d1d243006ed661403121a941682de71c2683e0e4eb83bf',{'preheld.json':'2579726211538fbd2f83c015d07187422b6ded2d5c41f82dc0a8f8e98b876d7a','report.json':'00091a0b89123f684a96a820fe3bb6f4c35d5aff91c0cf7e8767d3e543f626ac'}),
16331142534:('7f39217c5c66b714841be09bbee091ab6d1b3620ebae72b96900e4f4b18c09e1',{'preheld.json':'2579726211538fbd2f83c015d07187422b6ded2d5c41f82dc0a8f8e98b876d7a','report.json':'00091a0b89123f684a96a820fe3bb6f4c35d5aff91c0cf7e8767d3e543f626ac','cold.json':'73833aa01abb467c07dbc36afcd8d1937b507287ff169ddc96cb1fd9ef2c855f'}),
16686255057:('23f25d5320ccadce7f87145e3c36dc45ccc30d969c1354b52f90ae97557ce451',{'preheld.json':'38c909473922ba2defa3d914d6d2a528a8900400caf4094461106f1a9ca88287','report.json':'e38d64c7b505d6d7a506df8df19410053566462d4282fc5f2c452f157fd7d3d6'}),
16687973678:('6b1e48d7519106a914f624cd338018f9c2d01a6ecd42fc88f0aefe339d252931',{'audit.json':'4063f0bb10006af8671937752e475c9d26b1793da2974c8b809c5f370214f13f'})}
GATES={f:{k:False for k in ('free','score')} for f in ('keyed','sparse')}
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
def load(folder,i):
    p=folder/f'{i}.zip';outer,members=PINS[i]
    with p.open('rb') as f:require(hashlib.file_digest(f,'sha256').hexdigest()==outer,'exact outer')
    with zipfile.ZipFile(p) as z:
        require(z.testzip() is None and len(z.namelist())==len(members) and set(z.namelist())==set(members),'exact members/CRC')
        out={n:z.read(n) for n in members}
    require({n:sha(v) for n,v in out.items()}==members,'exact member hashes')
    return {n:json.loads(v) for n,v in out.items()}
def check(folder,tree):
    pre,final,recovery,audit=[load(folder,i) for i in PINS]
    h=final['report.json'];c=final['cold.json'];p=final['preheld.json'];r=recovery['report.json'];a=audit['audit.json']
    require(pre=={k:final[k] for k in pre},'historical exact pre/final')
    require(h['contract']=='dev338-exact-scope-binding-diagnostic-v1' and h['status']=='COMPLETED' and h['source_unchanged'] and h['oracle_record_diagnostic_only'] and h['gates']==GATES and h['training_steps']==0 and not any(h[k] for k in ('admission','semantic_recall_pass','assimilation_pass','autonomous_growth_pass','dev337_gate_waiver')),'historical negative diagnostic')
    require(c==dict(cold_exact=True,held=h['held'],source=h['source'],training_steps=0) and p['validation']==h['validation'],'historical strict cold')
    require(r['contract']=='dev338-fixed-row-recovery-v1' and r['status']=='COMPLETED' and r['canceled_run']==49027138021 and r['original_run_status']=='cancelled' and r['cohort']==h['cohort'] and r['source']==h['source'] and r['gates']==GATES and r['per_shard_same_host_cold_exact'] and not r['single_host_study'] and r['training_steps']==0 and not r['admission'] and not r['dev337_gate_waiver'],'separate complete sharded diagnostic')
    require(len(r['validation_shards'])==5 and len(r['held_shards'])==8 and len(r['validation']['rows'])==10 and len(r['held']['rows'])==15 and r['validation']==recovery['preheld.json']['validation'],'full recovered cohort')
    require(a['contract']=='dev338-recovery-independent-receipt-audit-v1' and a['scope']=='complete' and a['run']==49095347838 and a['head']=='d6f46785eeb8c0c273eb51b43d31ce49ccc3972c' and a['cohort']==r['cohort'] and a['counts']==dict(generations=350,scores=1120) and a['validation_rows']==10 and a['held_rows']==15 and a['complete_joint_gates']==GATES and a['validation_summary']==r['validation']['summary'] and a['held_summary']==r['held']['summary'] and a['preheld_sha256']==r['preheld_sha256'] and not a['admission'] and a['training_steps']==0,'complete independent receipt audit')
    return dict(contract='dev338-diagnostic-integration-qualification-v1',candidate=CANDIDATE,candidate_tree=tree,predecessor=MAIN,exact_original_blobs=FILES,historical_run=48359538672,reconciled_run=49027138021,reconciled_status='cancelled',recovery_run=49095347838,independent_audit_run=49142617144,original_gates=GATES,scope='immutable-diagnostic-code-only',diagnostic_integration_evidence_pass=True,single_host_recovery_equivalence=False,reconciled_whole_study_pass=False,training_authorized=False,semantic_qualification=False,dev337_gate_waiver=False,admission=False,merge_executed=False)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--folder',type=Path,required=True);p.add_argument('--output',type=Path,required=True);x=p.parse_args();x.output.write_text(json.dumps(check(x.folder,tree_check()),sort_keys=True,indent=2)+'\n')
