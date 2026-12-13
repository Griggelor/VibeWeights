"""Read-only dev340 diagnostic integration evidence. No model execution."""
import argparse,hashlib,json,zipfile,subprocess
from pathlib import Path
CANDIDATE='58f7816eb687933cac4835861e66059905f2908c'
PREDECESSOR='189670fb237863b3726aaf99cbb59168f614bf1a'
MAIN='34429e00bfb0df7367c6620927cc493bd06cecae'
HISTORICAL='8893326d99dbdf1762fbdaf0ae55c49d23e2b568'
FILES={'.github/workflows/phi-field-binding-decomposition.yml':'f025a5120749a499190f370aa19c8daf5742b3b9','docs/DEVELOPMENT_CONTINUATION_DEV340.md':'8464075a0e11c735b8bc81be4f4265282b747357','scripts/probe_phi_field_binding_decomposition.py':'b575a4c2d1da525a1244a81769f9cafe88c9534e','tests/test_phi_field_binding_decomposition.py':'163e33cd6fd29e41cd7968f79f8ea9d96e6c7262'}
PINS={
16341837544:('f0bed6f5ad07219a8a0f5fbfa666e853ece3454e90e89549e2b9a26ac03d69ce',{'preheld.json':'3956615207f317834227062ef7574f42bcb1f220f20183a9cf94411bbf5e21f7','report.json':'62972bafb4124206201d01aeea630a6c0d98e3972b26cf37f0de66df30ef0ac6'}),
16349205928:('affea9a09d34195aac24614b61e79cfe36bea32233445af8db4f73bc62e096d3',{'preheld.json':'3956615207f317834227062ef7574f42bcb1f220f20183a9cf94411bbf5e21f7','report.json':'62972bafb4124206201d01aeea630a6c0d98e3972b26cf37f0de66df30ef0ac6','cold.json':'b2574b1e881fa7b0f411d675001c4f6ccc6fbebd489817f9a6c6613b324239d0'}),
16651541617:('94818d2953ce7769a9fa681037f591ebeba00bae9e3bb26dc85f4be1d42201df',{'preheld.json':'b74e4e0fc54a3e866958ef1fa6150b9c90f4bae41759910f09175e670d4e26ce'}),
16683051991:('88b156692c566ae4d304783971a53e203cb458c3a1c68a12f9d5e50d8a07a564',{'preheld.json':'b74e4e0fc54a3e866958ef1fa6150b9c90f4bae41759910f09175e670d4e26ce','report.json':'24ab6ae3fcc1ec0933cd7a014a0cef20bd82292fd1346589339e5b669a23b667'}),
16684467097:('8e3ee90b7d2b4ba82a2e3bf3d25e23baef8468c9e6a900c2617b02217e450344',{'audit.json':'2c38c889ba2796c28ae477ce64682f140b0300c8cb8a85e0e3bd16a4794b3536'})}
GATES={f:{k:False for k in ('free','score')} for f in ('value','field_read','scope_check')}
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
    pre,final,canceled,recovery,audit=[load(folder,i) for i in PINS]
    h=final['report.json'];c=final['cold.json'];p=final['preheld.json'];r=recovery['report.json'];a=audit['audit.json']
    require(pre=={k:final[k] for k in pre},'historical exact pre/final')
    require(h['contract']=='dev340-native-field-binding-decomposition-v1' and h['status']=='COMPLETED' and h['source_unchanged'] and h['gates']==GATES and h['training_steps']==0 and not any(h[k] for k in ('admission','semantic_gain_pass','assimilation_pass','dev337_gate_waiver')),'historical negative diagnostic')
    require(c==dict(cold_exact=True,held=h['held'],source=h['source'],training_steps=0) and p['validation']==h['validation'],'historical strict cold')
    require(canceled['preheld.json']==recovery['preheld.json'] and r['preheld_sha256']==PINS[16651541617][1]['preheld.json'] and r['original_validation_reused'] and r['validation']==canceled['preheld.json']['validation'],'exact original canceled validation preserved')
    require(r['contract']=='dev340-fixed-held-row-recovery-v1' and r['status']=='COMPLETED' and r['canceled_run']==49027194158 and r['original_run_status']=='cancelled' and r['cohort']==h['cohort'] and r['source']==h['source'] and r['gates']==GATES and r['per_shard_same_host_cold_exact'] and not r['single_host_study'] and r['training_steps']==0 and not r['admission'] and not r['dev337_gate_waiver'],'separate complete sharded diagnostic')
    require(len(r['held_shards'])==15 and len(r['validation']['rows'])==10 and len(r['held']['rows'])==15,'full recovered cohort')
    require(a['contract']=='dev340-recovery-independent-receipt-audit-v1' and a['scope']=='complete' and a['run']==49115114548 and a['head']=='43e4f5cf96ab061b65655907a9c220b9e89d277e' and a['cohort']==r['cohort'] and a['counts']==dict(generations=455,scores=1400) and a['validation_rows']==10 and a['held_rows']==15 and a['held_shards']==list(range(15)) and a['complete_joint_gates']==GATES and a['validation_summary']==r['validation']['summary'] and a['held_summary']==r['held']['summary'] and a['preheld_sha256']==r['preheld_sha256'] and not a['admission'] and a['training_steps']==0,'complete independent receipt audit')
    return dict(contract='dev340-diagnostic-integration-qualification-v1',candidate=CANDIDATE,candidate_tree=tree,predecessor=MAIN,exact_original_blobs=FILES,historical_run=48399208589,reconciled_run=49027194158,reconciled_status='cancelled',recovery_run=49115114548,independent_audit_run=49133762955,original_gates=GATES,scope='immutable-diagnostic-code-only',diagnostic_integration_evidence_pass=True,single_host_recovery_equivalence=False,reconciled_whole_study_pass=False,training_authorized=False,semantic_qualification=False,dev337_gate_waiver=False,admission=False,merge_executed=False)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--folder',type=Path,required=True);p.add_argument('--output',type=Path,required=True);x=p.parse_args();x.output.write_text(json.dumps(check(x.folder,tree_check()),sort_keys=True,indent=2)+'\n')
