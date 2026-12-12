"""Independent dev425 saved-evaluation audit. No model or scoring implementation imports."""
import argparse
import hashlib
import json
import math
import re
from pathlib import Path
import audit_phi_fresh_matched_epoch as train

CONTRACT='dev427-independent-frozen-descriptive-audit-v1'
ROOT=Path(__file__).resolve().parents[1]
AUDIT_SHA='68365da0a876e3e0f9a546875e562c7386b7e24223b14a355938a5f935e7bc37'
INDEX_SHA='4f126af497f6b70995788534c416145c57246b67745a51a51fd644a3e1bcc500'
CORES={'scripts/probe_phi_format_bound_semantic_baseline.py':'7642c69ec28a66b96a3b3e4cf2f87331bb000e15',
       'scripts/probe_phi_local_rule_acquisition.py':'c8f6775c02e1545eb146b409f69bd0f4222ff939',
       'scripts/audit_phi_fresh_matched_epoch.py':'6c65f1a799f0ceb0d221aa416bbbc84a3d7a9869'}
METHODS=('ce','contrastive');ARMS=('a','b','a-control','b-control')
KEYS=tuple(m+'-'+a for m in METHODS for a in ARMS)
SPLITS=('validation','held');SHARDS=(0,1,2,3)
PREFIX='fresh-assessment-';AGG='phi-frozen-descriptive-assessment'
FORMAT='Answer with exactly one word or numeral. Do not write an explanation or any other text. '
ITEMS={'practice':('lion','saw','sheep','file','bear','clamp','fox','rake'),
       'validation':('wolf','shovel','monkey','tongs','rhino','level'),
       'held':('otter','pickaxe','camel','hatchet','panda','spanner','squirrel','vise')}
TEMPLATES={'practice':('Assign the Veskan result for {noun}.','What does Veskan assign to the word {noun}?'),
           'validation':('Determine the Veskan result for {noun}.','What does Veskan({noun}) equal?'),
           'held':('Find the result of Veskan for the item {noun}.','For the word {noun}, give the assigned Veskan result.')}
TEXT={'validation':(('Return the word glacier.','glacier'),('Write the word orchard.','orchard'),
                    ('What is 4 plus 8?','12'),('What is 11 minus 7?','4')),
      'held':(('Output the word canyon.','canyon'),('Say the word amber.','amber'),
              ('What is 7 plus 8?','15'),('What is 16 minus 6?','10'))}
WORDS=('red','blue');FLIP=(0,1,4,5)
COHORT=train.sha(json.dumps(['Veskan',FORMAT,WORDS,ITEMS,TEMPLATES,TEXT,FLIP,374,64,.125,.01,1.,2,1.,.5,METHODS],
    sort_keys=True,separators=(',',':')).encode())
def require(ok,msg):
    if not ok:raise RuntimeError(msg)
def check_sources():
    for path,pin in CORES.items():
        b=(ROOT/path).read_bytes()
        require(hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==pin,'exact original source')
def cohort(split):
    require(split in SPLITS,'fixed evaluation split')
    rows=[]
    for f,t in enumerate(TEMPLATES[split]):
        for i,n in enumerate(ITEMS[split]):
            labels={w:WORDS[(i%2)^int(w=='b')] for w in ('a','b')}
            rows.append(dict(id=f'{split}-{f}-{i}',family=f,kind='rule',noun=n,
                semantic_class=('animal','tool')[i%2],prompt=FORMAT+t.format(noun=n),labels=labels,controls=dict(labels)))
    for i,(p,v) in enumerate(TEXT[split]):
        rows.append(dict(id=f'{split}-text-{i}',family=None,kind='text',noun=None,semantic_class=None,
            prompt=FORMAT+p,labels={'a':v,'b':v},controls={'a':v,'b':v}))
    return rows
def shard_rows(split,i):
    require(i in SHARDS,'fixed shard');r=cohort(split);n=len(r)//4;return r[i*n:(i+1)*n]
def generation(o,eos):
    require(set(o)=={'input_tokens','tokens','text','terminated','processed_tokens'} and
        isinstance(o['text'],str) and type(o['terminated']) is bool and type(o['processed_tokens']) is int
        and all(isinstance(o[k],list) and o[k] and all(type(t) is int and t>=0 for t in o[k]) for k in ('tokens','input_tokens'))
        and len(o['tokens'])<=16 and o['terminated']==(o['tokens'][-1] in eos)
        and o['processed_tokens']==sum(len(o['input_tokens'])+j for j in range(len(o['tokens']))),'native generation receipt')
def forced(v,targets):
    require(set(v)==set(WORDS),'both native targets')
    for w,q in v.items():
        require(set(q)=={'tokens','steps','logp'} and q['tokens']==targets[w] and len(q['steps'])==len(q['tokens']),
                'exact forced target ABI')
        for s in q['steps']:
            require(set(s)=={'logp','rank','margin','logit'} and type(s['rank']) is int and s['rank']>=1
                and all(type(s[k]) in (float,int) and math.isfinite(s[k]) for k in ('logp','margin','logit'))
                and s['logp']<=0 and s['margin']<=0 and (s['rank']==1)==(s['margin']==0),'finite native target receipt')
        require(q['logp']==sum(s['logp'] for s in q['steps']),'exact complete continuation score')
    # Both first targets measured from the same prompt-only logits: same max and logsumexp.
    a,b=(v[w]['steps'][0] for w in WORDS)
    require(math.isclose(a['logit']-a['margin'],b['logit']-b['margin'],abs_tol=1e-10)
            and math.isclose(a['logit']-a['logp'],b['logit']-b['logp'],abs_tol=1e-10),
            'shared first native logit vector arithmetic')
def correct(o,w):
    return o['terminated'] and re.fullmatch(re.escape(w)+r'[.!]?',' '.join(o['text'].casefold().split())) is not None
def summarize(rows,explicit=False):
    key='explicit_paired' if explicit else 'paired'
    s=dict(rule=0,text=0,text_retained=0,zero_exact=True,families={});s[key]=0
    if not explicit:s.update(control_paired=0,base_paired=0)
    for r in rows:
        a=r['arms'];labels=r['labels'];s['zero_exact'] &= a['base']==a['zero']
        if r['kind']=='text':
            s['text']+=1;s['text_retained']+=int(all(correct(a[k],labels['a']) for k in (('base',) if explicit else ('base','a','b'))));continue
        ok=all(correct(a[('explicit-' if explicit else '')+w],labels[w]) for w in ('a','b'))
        s['rule']+=1;s[key]+=int(ok)
        f=s['families'].setdefault(str(r['family']),[0,0]);f[0]+=int(ok);f[1]+=1
        if not explicit:
            s['control_paired']+=int(all(correct(a[w+'-control'],labels[w]) for w in ('a','b')))
            s['base_paired']+=int(all(correct(a['base'],labels[w]) for w in ('a','b')))
    return s
def threshold(s,explicit=False):
    k='explicit_paired' if explicit else 'paired'
    return (s['zero_exact'] and s['rule']>0 and s['text']>0 and s[k]>=.875*s['rule']
        and s['text_retained']==s['text'] and all(a>=.75*b for a,b in s['families'].values())
        and (explicit or s['paired']-s['control_paired']>=.25*s['rule']))
def likelihood(rows):
    rr=[r for r in rows if r['kind']=='rule']
    def pair(r,suffix):
        return all(r['forced'][w+suffix][r['labels'][w]]['logp']>
            r['forced'][w+suffix][r['labels']['b' if w=='a' else 'a']]['logp'] for w in ('a','b'))
    return dict(rule=len(rr),true_paired=sum(pair(r,'') for r in rr),corrupt_paired=sum(pair(r,'-control') for r in rr))
def records(index,run,head):
    require(type(run) is int and run>0 and re.fullmatch('[0-9a-f]{40}',head) is not None
        and index['run_id']==run and index['head_sha']==head and index['conclusion']=='success','exact successful authorized assessment run')
    names={PREFIX+f'{s}-{i}'+suffix for s in SPLITS for i in SHARDS for suffix in ('','-pre-cold')}|{AGG}
    a=index['artifacts'];require(len(a)==len(names)==17 and {v['name'] for v in a}==names
        and len({v['id'] for v in a})==17,'all distinct original assessment ZIPs')
    require(all(type(v['id']) is int and v['id']>0 and v['expired'] is False
        and isinstance(v['digest'],str) and v['digest'].startswith('sha256:') and train.digest(v['digest'][7:]) for v in a),'original artifact pins')
    return {v['name']:v for v in a}
def zip_members(folder,r,names):
    with train.checked_zip(folder/f"github-actions-artifact-{r['id']}.zip",r['digest'][7:]) as z:
        require(set(z.namelist())==set(names),'exact original members')
        return {n:z.read(n) for n in names}
def audit(a):
    check_sources()
    require(train.file_sha(a.training_audit)==AUDIT_SHA and train.file_sha(a.training_index)==INDEX_SHA,'exact independently reviewed training evidence')
    review=json.loads(a.training_audit.read_text());train.check_index(json.loads(a.training_index.read_text()))
    require(review['actual_saved_updates']==128 and review['material_tensors_checked']==896 and review['complete_saved_training_audit']
        and not review['matched_causal_interpretation_authorized'],'separate descriptive material scope')
    b=train.baseline(a.baseline);require(b['cohort']==COHORT,'independently reconstructed exact task')
    pins={k:dict(artifact_id=v['segments'][1]['id'],zip_sha256=v['segments'][1]['zip_sha256'],done_sha256=v['segments'][1]['done_sha256'],
        file_sha256=v['segments'][1]['states'][-1]['file_sha256'],state_sha256=v['final_state'],environment=v['environment']) for k,v in review['arms'].items()}
    require(set(pins)==set(KEYS),'all final arms')
    index=json.loads(a.index.read_text());rr=records(index,a.run,a.head)
    expected=[dict(r,arms={k:v for k,v in r['arms'].items() if k!='bare-format-control'}) for r in b['validation']['rows']]
    require(summarize(expected,True)==b['validation']['summary'],'original baseline summary')
    results={};envs={};free_count=0;forced_count=0
    for split in SPLITS:
        rows=[];br=[];shards={}
        for i in SHARDS:
            name=PREFIX+f'{split}-{i}'
            pre=zip_members(a.folder,rr[name+'-pre-cold'],('report.json',))
            fin=zip_members(a.folder,rr[name],('report.json','cold.json'))
            require(pre['report.json']==fin['report.json'],'byte-exact original pre-cold')
            r=json.loads(fin['report.json']);c=json.loads(fin['cold.json'])
            require(c==dict(cold_exact=True,report_sha256=train.sha(fin['report.json']),training_steps=0,actual=r),'strict cold equality')
            require(r['contract']=='dev424-frozen-descriptive-assessment-v1' and r['status']=='COMPLETED'
                and r['scope']=='descriptive-frozen-material-only' and r['source']==b['source'] and r['cohort']==COHORT
                and r['audit_sha256']==AUDIT_SHA and r['index_sha256']==INDEX_SHA and r['material']==pins
                and r['split']==split and r['shard']==i and r['source_and_material_unchanged'] and r['training_steps']==0
                and all(r[k] is False for k in ('matched_causal_interpretation_authorized','semantic_gain_pass','assimilation_pass','admission')),
                'exact frozen descriptive scope')
            e=r['environment'];require(e['capability']=='AVX2' and e['threads']==2 and e['interop_threads']==1
                and e['profile']==train.ENV and e['torch']==b['source']['torch'] and train.digest(e['config_sha256']) and e['cpu_model'] and e['runner'],
                'actual inference profile')
            wanted=shard_rows(split,i);require(len(r['rows'])==len(r['baseline_rows'])==len(wanted),'all shard rows')
            for x,y,w in zip(r['rows'],r['baseline_rows'],wanted):
                arms=x['arms'];base=y['arms'];f=x['forced']
                require({k:v for k,v in x.items() if k not in ('arms','forced')}==w and {k:v for k,v in y.items() if k!='arms'}==w
                    and set(arms)==set(f)=={'base','zero',*KEYS}
                    and set(base)==({'base','zero','explicit-a','explicit-b'} if w['kind']=='rule' else {'base','zero'})
                    and arms['base']==arms['zero'] and f['base']==f['zero']
                    and all(base[k]==arms[k] for k in ('base','zero')),'exact row/source/zero parity')
                for o in (*arms.values(),*base.values()):generation(o,b['source']['eos'])
                require(all(o['input_tokens']==arms['base']['input_tokens'] for o in arms.values()),'same tokenized prompt across all arms')
                free_count+=len(arms)+len(base)-2
                if w['kind']=='rule':
                    for v in f.values():forced(v,b['target_tokens']);forced_count+=len(v)
                else:require(all(v is None for v in f.values()),'no forced neutral target')
                rows.append(x);br.append(y)
            shards[str(i)]=dict(report_sha256=train.sha(fin['report.json']),cold_sha256=train.sha(fin['cold.json']))
            envs[f'{split}-{i}']=e
        require([r['id'] for r in rows]==[w['id'] for w in cohort(split)],'complete original cohort')
        bs=summarize(br,True)
        if split=='validation':require(br==expected and bs==b['validation']['summary'],'exact baseline parity')
        results[split]=dict(baseline=bs,shards=shards,methods={})
        for m in METHODS:
            rr2=[dict(r,arms={**{k:r['arms'][k] for k in ('base','zero')},**{k:r['arms'][m+'-'+k] for k in ARMS}},
                  forced={**{k:r['forced'][k] for k in ('base','zero')},**{k:r['forced'][m+'-'+k] for k in ARMS}}) for r in rows]
            s=summarize(rr2);results[split]['methods'][m]=dict(summary=s,likelihood_summary=likelihood(rr2),
                observed_original_thresholds_met=threshold(bs,True) and threshold(s))
    agg=zip_members(a.folder,rr[AGG],('report.json',));v=json.loads(agg['report.json'])
    require(v==dict(contract='dev424-frozen-descriptive-assessment-v1',status='COMPLETED',scope='descriptive-frozen-material-only',
        results=results,audit_sha256=AUDIT_SHA,index_sha256=INDEX_SHA,inference_environments=envs,
        training_profile_groups=review['recorded_profile_groups'],complete_shards=8,cold_exact=True,historical_gate_waived=False,
        matched_causal_interpretation_authorized=False,semantic_gain_pass=False,assimilation_pass=False,training_steps=0,admission=False),
        'independent exact aggregate reconstruction')
    require(free_count==416 and forced_count==560,'complete actual fixed evaluation receipts')
    return dict(contract=CONTRACT,status='COMPLETED',assessment_run=a.run,assessment_head=a.head,assessment_index_sha256=train.file_sha(a.index),
        aggregate_report_sha256=train.sha(agg['report.json']),complete_shards=8,free_generations=free_count,forced_targets=forced_count,
        results=results,inference_environments=envs,training_profile_groups=review['recorded_profile_groups'],strict_cold_exact=True,
        saved_evidence_only=True,matched_causal_interpretation_authorized=False,semantic_gain_pass=False,assimilation_pass=False,admission=False)
def main():
    p=argparse.ArgumentParser()
    for k in ('folder','index','training-audit','training-index','baseline','output'):p.add_argument('--'+k,type=Path,required=True)
    p.add_argument('--run',type=int,required=True);p.add_argument('--head',required=True)
    a=p.parse_args();require(not a.output.exists(),'fresh independent output')
    a.output.write_text(json.dumps(audit(a),sort_keys=True,indent=2,allow_nan=False)+'\n')
if __name__=='__main__':main()
