"""dev408: fixed, gated evaluation shards for the recovered dev392 eight-arm study."""
import argparse,math
from pathlib import Path
import probe_phi_profile_matched_learning as old
import audit_phi_profile_learning as independent
import audit_phi_segmented_recovery as recovery
from probe_native_bootstrap_comparison import read,dump,require,sha_file,model_hash,load_candidate
CONTRACT='dev408-sharded-frozen-assessment-v1'
ROOT=Path(__file__).resolve().parents[1]
MANIFEST=ROOT/'evidence/v08-dev408-assessment-prerequisites.json'
AUDIT=ROOT/'evidence/v08-dev407-recovery-audit-final.json'
SHARDS=(0,1,2,3)
SPLITS=('validation','held')
CORE='11ca86790f51c35eabe2f2bf71d19062b02db741'
PREVIOUS='c8f6775c02e1545eb146b409f69bd0f4222ff939'
RECOVERY='15d0adab5ad05bfadddc1d635f48daa1973f9115'
def cores():
    for m,h in ((old,CORE),(old.previous,PREVIOUS),(independent,recovery.AUDIT_BLOB),(recovery,RECOVERY)):
        require(independent.gitblob(Path(m.__file__).read_bytes())==h,'immutable evaluation/audit source')
def gate(manifest=MANIFEST,audit=AUDIT):
    cores()
    m=read(manifest)
    require(set(m)=={'contract','qualified','original_run','recovery_run','audit_sha256'}
        and m['contract']=='dev408-assessment-prerequisites-v1'
        and type(m['qualified']) is bool and m['original_run']==recovery.ORIGINAL_RUN
        and m['recovery_run']==recovery.RECOVERY_RUN,'fixed assessment manifest')
    if not m['qualified']:
        require(m['audit_sha256'] is None and not audit.exists(),'unqualified manifest fail closed')
        return None
    require(independent.hexhash(m['audit_sha256']) and audit.is_file() and sha_file(audit)==m['audit_sha256'],
        'explicit independently audited recovery receipt pin required')
    a=read(audit)
    require(a['contract']==recovery.CONTRACT and a['status']=='COMPLETED'
        and a['original_run']==recovery.ORIGINAL_RUN and a['recovery_run']==recovery.RECOVERY_RUN
        and a['active_manifest_sha256']==recovery.MANIFEST_SHA and a['complete_frozen_training_receipts']==256
        and a['original_interrupted_steps']==28 and a['checkpoint_steps']==16 and a['replayed_prefix_exact']
        and not a['model_executed'] and not a['validation_executed'] and not a['held_executed']
        and not a['historical_gate_waived'] and not a['assessment_authorized'] and not a['admission'],'exact frozen recovery audit')
    require(set(a['material'])==set(old.METHODS),'both original methods')
    for arms in a['material'].values():
        require(set(arms)==set(old.ARMS) and len({v['state_sha256'] for v in arms.values()})==4,'all four distinct arms')
        require(all(set(v)=={'preheld_sha256','file_sha256','state_sha256'} and all(independent.hexhash(h) for h in v.values())
            for v in arms.values()),'actual frozen material pins')
    return a
def shard_rows(split,shard):
    require(split in SPLITS and shard in SHARDS,'fixed shard')
    rows=old.task.cohort(split)
    require(len(rows)==(16 if split=='validation' else 20),'unchanged cohort size')
    n=len(rows)//len(SHARDS)
    return rows[n*shard:n*(shard+1)]
def projected_validation(b):
    # Old dev397 compared complete historical baseline object against
    # a dev392 subset. Keep the historical format-only control as evidence,
    # compare exactly every field that dev392 actually re-measures.
    v=b['validation']
    require(set(v)=={'rows','summary','bare_text_correct'},'exact historical validation schema')
    rows=[];bare=[]
    want=old.task.cohort('validation')
    require(len(v['rows'])==len(want),'complete original validation')
    for r,w in zip(v['rows'],want):
        require({k:x for k,x in r.items() if k!='arms'}==w,'original fixed row')
        a=r['arms']
        if w['kind']=='text':
            require(set(a)=={'base','zero','bare-format-control'},'exact historical neutral arms')
            bare.append(independent.correct(a['bare-format-control'],w['labels']['a']))
        else:require(set(a)=={'base','zero','explicit-a','explicit-b'},'exact historical rule arms')
        rows.append(dict(**w,arms={k:x for k,x in a.items() if k!='bare-format-control'}))
    require(len(bare)==4 and sum(bare)==v['bare_text_correct'],'preserved historical format-control score')
    require(independent.summary(rows,True)==v['summary'],'original baseline summary')
    return dict(rows=rows,summary=v['summary']),dict(historical_bare_format_control_rows=len(bare),
        historical_bare_text_correct=sum(bare),bare_format_control_reexecuted=False)
def evaluate(baseline,diagnostic,transport,method,split,shard,materials):
    import torch
    from vibeweights.native_cached_language import CachedNativeGenerator
    from probe_phi_bf16_native_transport import logit_dtype
    a=gate();require(a is not None,'BLOCKED: independent all-eight-arm audit not activated')
    b,pin=old.dependencies(baseline,diagnostic,transport)
    require(pin==recovery.MANIFEST_SHA,'exact activated original profile')
    torch.set_num_threads(2);torch.manual_seed(old.task.SEED)
    mat,receipts=old.read_materials(materials,b,pin,method)
    require(receipts==a['material'][method],'exact independently audited material')
    model,tok,info=load_candidate('phi',offline=True,expected=b['source'])
    dtype=logit_dtype(model,tok);args=old.model_args(model,info,dtype)
    zero=old.task.adapter(info['hidden_size']).eval().requires_grad_(False)
    require(model_hash(zero)==b['initial_adapter_sha256'],'exact initial zero arm')
    gs={k:CachedNativeGenerator(model,adapter=v,execution='full-prefix',mode='midpoint',
        eos_ids=tuple(info['eos']),**args) for k,v in {'base':None,'zero':zero,**mat}.items()}
    targets=old.task.target_tokens(tok,info);require(targets==b['target_tokens'],'exact targets')
    rows=[];br=[]
    expected={r['id']:r for r in projected_validation(b)[0]['rows']}
    for row in shard_rows(split,shard):
        free={};forced={}
        for name,g in gs.items():free[name],forced[name]=old.score(g,tok,info,row,targets)
        require(free['base']==free['zero'] and forced['base']==forced['zero'],'exact zero parity')
        arms={'base':free['base'],'zero':free['zero']}
        if row['kind']=='rule':
            arms.update({'explicit-'+w:old.previous.generate(gs['base'],tok,info,old.task.explicit(row,w)) for w in ('a','b')})
        baseline_row=dict(**row,arms=arms)
        if split=='validation':require(baseline_row==expected[row['id']],'exact comparable validation row')
        br.append(baseline_row);rows.append(dict(**row,arms=free,forced=forced))
        print(method,split,shard,row['id'],flush=True)
    require(model_hash(model)==info['state_sha256'] and model_hash(zero)==b['initial_adapter_sha256']
        and all(model_hash(v)==receipts[k]['state_sha256'] for k,v in mat.items()),'frozen source and material')
    return dict(contract=CONTRACT,status='COMPLETED',source=info,cohort=old.task.COHORT,method=method,split=split,shard=shard,
        prerequisites_sha256=pin,assessment_audit_sha256=sha_file(AUDIT),preheld=receipts,baseline_rows=br,rows=rows,
        source_and_material_unchanged=True,training_steps=0,semantic_gain_pass=False,assimilation_pass=False,admission=False)
def row_audit(row,base,w,b):
    require({k:v for k,v in row.items() if k not in ('arms','forced')}==w
        and {k:v for k,v in base.items() if k!='arms'}==w
        and set(row['arms'])==set(row['forced'])==set(independent.ALL)
        and set(base['arms'])==({'base','zero','explicit-a','explicit-b'} if w['kind']=='rule' else {'base','zero'})
        and row['arms']['base']==row['arms']['zero'] and row['forced']['base']==row['forced']['zero']
        and all(base['arms'][k]==row['arms'][k] for k in ('base','zero')),'exact row/source/zero binding')
    for o in (*row['arms'].values(),*base['arms'].values()):independent.check_generation(o,b['source']['eos'])
    forced_targets=0
    if w['kind']=='rule':
        for f in row['forced'].values():
            require(set(f)==set(old.task.WORDS),'both forced continuations')
            for target,v in f.items():
                require(v['tokens']==b['target_tokens'][target] and len(v['steps'])==len(v['tokens'])
                    and all(math.isfinite(q['logp']) and q['logp']<=0 and q['rank']>=1
                        and math.isfinite(q['margin']) and q['margin']<=0 and math.isfinite(q['logit']) for q in v['steps'])
                    and v['logp']==sum(q['logp'] for q in v['steps']),'exact forced score arithmetic')
                forced_targets+=1
    else:require(all(f is None for f in row['forced'].values()),'no forced neutral scoring')
    return len(row['arms'])+len(base['arms'])-2,forced_targets
def load_shard(final,pre,b,material,method,split,shard):
    require({p.name for p in final.iterdir()}=={'report.json','cold.json'}
        and {p.name for p in pre.iterdir()}=={'report.json'},'exact shard members')
    f=final/'report.json';r=read(f);c=read(final/'cold.json')
    require(f.read_bytes()==(pre/'report.json').read_bytes() and c['cold_exact'] and c['training_steps']==0
        and c['report_sha256']==sha_file(f) and c['actual']==r,'exact pre-cold and cold report')
    require(r['contract']==CONTRACT and r['status']=='COMPLETED' and r['method']==method and r['split']==split and r['shard']==shard
        and r['cohort']==old.task.COHORT and r['source']==b['source'] and r['prerequisites_sha256']==recovery.MANIFEST_SHA
        and r['assessment_audit_sha256']==sha_file(AUDIT) and r['preheld']==material
        and r['source_and_material_unchanged'] and r['training_steps']==0
        and not r['semantic_gain_pass'] and not r['assimilation_pass'] and not r['admission'],'exact frozen shard receipt')
    want=shard_rows(split,shard)
    require(len(r['rows'])==len(r['baseline_rows'])==len(want),'complete shard')
    counts=[row_audit(x,y,w,b) for x,y,w in zip(r['rows'],r['baseline_rows'],want)]
    return r,dict(report_sha256=sha_file(f),cold_sha256=sha_file(final/'cold.json'),
        rows=len(want),free_calls=sum(x for x,y in counts),forced_targets=sum(y for x,y in counts))
def aggregate(folder,baseline,out):
    a=gate();require(a is not None,'BLOCKED: independent audit not activated')
    p=baseline/'report.json';require(sha_file(p)==independent.BASELINE_SHA,'exact original baseline')
    b=read(p)['baseline'];expected,format_control=projected_validation(b)
    names={f'{m}-{s}-{i}' for m in old.METHODS for s in SPLITS for i in SHARDS}
    require({p.name for p in folder.iterdir()}==names|{n+'-pre-cold' for n in names},'all fixed final/pre-cold shards')
    results={}
    for m in old.METHODS:
        results[m]={}
        for s in SPLITS:
            rows=[];br=[];receipts={}
            for i in SHARDS:
                name=f'{m}-{s}-{i}'
                r,rec=load_shard(folder/name,folder/(name+'-pre-cold'),b,a['material'][m],m,s,i)
                rows.extend(r['rows']);br.extend(r['baseline_rows']);receipts[str(i)]=rec
            require([r['id'] for r in rows]==[w['id'] for w in old.task.cohort(s)],'exact complete original cohort order')
            ss=independent.summary(rows);bs=independent.summary(br,True);ls=independent.likelihood(rows)
            scientific=independent.gate(ss) and independent.gate(bs,True)
            require(ss==old.previous.summary(rows) and bs==old.previous.baseline_summary(br) and ls==old.likelihood_summary(rows)
                and scientific==(old.previous.baseline_gate(bs) and old.previous.learned_gate(ss)),'independent unchanged full-cohort gate arithmetic')
            if s=='validation':require(dict(rows=br,summary=bs)==expected,'exact comparable validation baseline')
            results[m][s]=dict(summary=ss,baseline=bs,likelihood_summary=ls,bounded_split_free_gate=scientific,shards=receipts)
    out.mkdir(parents=True,exist_ok=False)
    dump(out/'report.json',dict(contract=CONTRACT,status='COMPLETED',assessment_audit_sha256=sha_file(AUDIT),
        original_format_control=format_control,results=results,complete_shards=16,cold_exact=True,
        historical_gate_waived=False,semantic_gain_pass=False,assimilation_pass=False,training_steps=0,admission=False))
def main():
    p=argparse.ArgumentParser();p.add_argument('--phase',required=True,choices=('check','prepare','run','cold','aggregate'))
    for k in ('baseline','diagnostic','transport','materials','output'):p.add_argument('--'+k,type=Path)
    p.add_argument('--method',choices=old.METHODS);p.add_argument('--split',choices=SPLITS);p.add_argument('--shard',type=int,choices=SHARDS)
    a=p.parse_args()
    if a.phase=='check':
        old.task.preflight()
        print('qualified='+str(gate() is not None).lower());return
    require(gate() is not None,'BLOCKED: independent audit not activated')
    if a.phase=='prepare':old.prepare(a.baseline,a.transport);return
    if a.phase=='aggregate':aggregate(a.materials,a.baseline,a.output);return
    r=evaluate(a.baseline,a.diagnostic,a.transport,a.method,a.split,a.shard,a.materials)
    if a.phase=='run':
        a.output.mkdir(parents=True,exist_ok=False);dump(a.output/'report.json',r)
    else:
        f=a.output/'report.json';exact=r==read(f)
        dump(a.output/'cold.json',dict(cold_exact=exact,report_sha256=sha_file(f),training_steps=0,actual=r))
        require(exact,'exact frozen shard cold')
if __name__=='__main__':main()
