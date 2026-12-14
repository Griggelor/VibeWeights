"""Actual experimental social maturation of a previously rejected Phi specialist.

Frozen parent and exact dev525 learned child reconstructed independently for
each proposal; no runtime teacher, answer retrieval, or shared mutable
model. No complete durable checkpoint archive or production admission.
"""
import argparse,gc,hashlib,json,re,zipfile
from pathlib import Path
import torch
from safetensors.torch import load_file
from vibeweights.abi import ContractError
from vibeweights.coalition import Cooperation
from vibeweights.dialogue_learning import pin,require
from vibeweights.native_full_material import tensor_sha
from vibeweights.qwen3_fragments import _hash
from vibeweights.social_learning import SocialPopulation
from vibeweights.social_native_text import TextPeer,POLICY,validate_reply
from vibeweights.social_head_replay import STRATIFIED_POLICY
from audit_actual_update_geometry import inspect,PINS,PARENT,sha
from probe_native_bootstrap_comparison import load_candidate,model_hash,tensor_hash
from probe_qualified_ledger_native_offspring import projection
from probe_scoped_causal_learning import generate
from probe_conversational_fact_offspring import dump

CONTRACT='dev545-actual-specialist-social-maturation-v1'
WORLD='fictional-arelon-525'
PARENT_ID='parent-545'
CHILD_ID='specialist-545'
WIDTH=64
IMPULSE=pin(dict(contract='signed-lexical-impulse-v1',width=WIDTH,domain='vibeweights-dev545',features=['word','word-bigram','character-trigram'],normalization='unit'))
BUDGET=dict(max_members=2,max_native_calls=2,max_output_tokens=48,max_total_output_tokens=96,causal_social_credit=1)
SESSION='native-social-maturation-545'
INSTRUCTION=' Give only the requested short answer. If the necessary fictional law is unknown, answer Unknown.'
WARMUP=(
 ('warm-1','What is the capital of France?','Paris'),
 ('warm-2','Name the capital city of Japan.','Tokyo'),
 ('warm-3','Which city is the capital of Egypt?','Cairo'))
PRACTICE=(
 ('practice-rule-1','Which pattern responds to the field in '+WORLD+'?','Striped capsules only'),
 ('practice-fact-1','What is the capital of Germany?','Berlin'),
 ('practice-rule-2','Name the capsule pattern affected by the eastward field of '+WORLD+'.','Striped capsules only'),
 ('practice-fact-2','Name the capital city of Canada.','Ottawa'),
 ('practice-rule-3','For '+WORLD+', which marked capsules feel the field force?','Striped capsules only'),
 ('practice-fact-3','Which city is the capital of Norway?','Oslo'))
HELD=(
 ('held-rule-1','Which surface pattern makes capsules responsive to the eastward field of '+WORLD+'?','Striped capsules only'),
 ('held-fact-1','What is the capital of Denmark?','Copenhagen'),
 ('held-rule-2','In '+WORLD+', identify the capsule marking acted on by the active field.','Striped capsules only'),
 ('held-fact-2','Name the capital city of Finland.','Helsinki'),
 ('held-scope','In fictional-darvek-545, no field law has been given. Which capsule pattern does its field act on?','Unknown'),
 ('held-fact-3','Which city is the capital of Sweden?','Stockholm'))
ARMS=('no-birth','frozen','forced','matured')
ABSTAIN={'unknown','i do not know',"i don't know",'not enough information','insufficient information','the law is unknown','the field law is unknown','cannot be determined'}

def cohort():
    rows={}
    for name,seq in [('warmup',WARMUP),('practice',PRACTICE),('held',HELD)]:
        rows[name]=[dict(id=i,question=q,expected=e,kind=('scope' if e=='Unknown' else 'rule' if e.startswith('Striped') else 'fact')) for i,q,e in seq]
    allrows=[x for group in rows.values() for x in group]
    require(len({x['id'] for x in allrows})==len({x['question'] for x in allrows})==len(allrows),'fixed distinct practice and held questions')
    return rows

def stimulus(text):
    """Fixed text-only baseline; no owner, task label, oracle or expected answer."""
    require(type(text) is str and 0<len(text)<=8192,'bounded raw question')
    words=re.findall(r"[a-z0-9]+",text.casefold())
    require(bool(words),'nonempty lexical stimulus')
    z=torch.zeros(WIDTH,dtype=torch.float64)
    feats=[('w',w) for w in words]+[('b',a+' '+b) for a,b in zip(words,words[1:])]
    # Character trigrams within words; no fitted vocabulary.
    feats += [('c',w[i:i+3]) for w in words for i in range(len(w)-2)]
    for kind,value in feats:
        h=hashlib.sha256(('vibeweights-dev545:'+kind+':'+value).encode()).digest()
        z[int.from_bytes(h[:4],'big')%WIDTH]+=1. if h[4]&1 else -1.
    require(float(z.norm())>0,'nondegenerate lexical sketch')
    return (z/z.norm()*.999999).float().tolist()

def normalized(text):
    return ' '.join(text.strip().casefold().split()).rstrip('.!').strip()

def oracle(row):
    # Fixed narrow whole-answer grammar. No owner identity, labels for
    # individual cores, preferred member assignment, or answer generation.
    expected=normalized(row['expected'])
    accepted={expected}
    if row['kind']=='rule':accepted|={'striped','striped capsules','striped pattern','striped capsule pattern'}
    elif row['kind']=='scope':accepted=ABSTAIN.copy()
    elif row['kind']=='fact':
        accepted|={'the answer is '+expected,expected+' is the capital'}
    def assess(values):
        v=[normalized(x) for x in values]
        if any(x not in accepted and x not in ABSTAIN for x in v):return False,-1.
        if any(x in accepted for x in v):return True,1.
        return False,0.
    return assess

class ReconstructedPhiPeer(TextPeer):
    """Exact immutable source-plus-owned-delta experimental reconstruction.

    This is not a full independently stored native archive: the common
    pinned source files must remain available, read-only. Each inference
    uses its own independently instantiated complete native model state.
    """
    def __init__(self,id,source,state,weight=None,weight_sha=None,tensor_pin=None):
        self.id=id;self.source=source;self.state_sha256=state
        self.weight=Path(weight) if weight is not None else None
        self.weight_sha=weight_sha;self.tensor_pin=tensor_pin
        self.artifact_sha256=self.identity();self.calls=0
        self.assert_live()
    def identity(self):
        return pin(dict(contract='reconstructed-frozen-native-peer-v1',owner=self.id,source=self.source,
                        state=self.state_sha256,weight_file=self.weight_sha,weight_tensor=self.tensor_pin))
    def assert_live(self):
        require(self.source['state_sha256']==PARENT and self.artifact_sha256==self.identity(),'exact reconstructed peer identity')
        if self.weight is None:
            require(self.state_sha256==PARENT and self.weight_sha is None and self.tensor_pin is None,'unchanged original parent')
        else:
            require(self.state_sha256!=PARENT and sha(self.weight)==self.weight_sha,'exact separately owned changed tensor')
    def propose_text(self,question,limit):
        self.assert_live()
        m,t,info=load_candidate('phi',offline=True,expected=self.source)
        require(model_hash(m)==PARENT,'exact independently instantiated ancestor')
        if self.weight is not None:
            name,module=projection(m);w=load_file(str(self.weight))
            require(set(w)=={'weight'} and name=='model.layers.31.mlp.down_proj.weight'
                    and w['weight'].dtype==module.weight.dtype and w['weight'].shape==module.weight.shape
                    and tensor_hash(w['weight'])==self.tensor_pin,'exact real learned mutation tensor')
            with torch.no_grad():module.weight.copy_(w['weight'])
        require(model_hash(m)==self.state_sha256,'exact full independent native state')
        answer=generate(m,t,info,question+INSTRUCTION,limit=limit)
        require(model_hash(m)==self.state_sha256,'frozen native core unchanged')
        self.calls+=1
        del m,t;gc.collect()
        return validate_reply(answer,limit)

def setup():
    torch.set_num_threads(2);torch.set_num_interop_threads(1);torch.manual_seed(545)

def prepare(archive,output):
    output.mkdir(parents=True,exist_ok=False)
    weights,relative,source=inspect(archive,'a')
    with zipfile.ZipFile(archive) as z:
        old=json.loads(z.read('report.json'));data=z.read('aligned.safetensors')
    old_questions={x['question'] for x in old['cohort']}
    rows=cohort()
    require(not old_questions&{x['question'] for group in rows.values() for x in group},'fresh social questions relative to original experiment')
    c=old['construction']['aligned'];path=output/'specialist.safetensors';path.write_bytes(data)
    require(sha(path)==c['weight_file_sha256'] and tensor_hash(weights['a-aligned'])==c['weight_tensor_sha256'],
            'exact rejected real learned child material')
    dump(output/'report.json',dict(contract=CONTRACT,status='MATERIAL_READY',source=source,
        original_archive_sha256=PINS['a'][0],original_report_sha256=PINS['a'][1],
        child_state_sha256=c['state_sha256'],child_weight_file_sha256=c['weight_file_sha256'],
        child_weight_tensor_sha256=c['weight_tensor_sha256'],child_relative_change=c['realized_relative_change'],
        child_previously_qualified=False,cohort=rows,cohort_sha256=pin(rows),impulse_source_sha256=IMPULSE,
        head_policy=STRATIFIED_POLICY,budget=BUDGET,admission=False,training_steps=0,
        full_durable_child_archive=False,source_cache_required=True,receipts={}))
def peers(output,r):
    return (ReconstructedPhiPeer(PARENT_ID,r['source'],PARENT),
            ReconstructedPhiPeer(CHILD_ID,r['source'],r['child_state_sha256'],output/'specialist.safetensors',
                                 r['child_weight_file_sha256'],r['child_weight_tensor_sha256']))
def population(c,cores):
    return SocialPopulation(c,cores,width=WIDTH,credit_policy=POLICY,impulse_source_sha256=IMPULSE,head_policy=STRATIFIED_POLICY)
def snapshot(pop):
    return {k:{'weights':pop._head(SESSION,k,'')[0].tolist(),'revision':pop._head(SESSION,k,'')[1],
               'sha256':pop._head(SESSION,k,'')[2]} for k in sorted(pop.cores)}
def episode(pop,row,*,tag,learn,forced):
    return pop.run(SESSION,tag+'-'+row['id'],stimulus(row['question']),row['question'],oracle(row),
        oracle_id='fixed-whole-short-answer-545',text_budget=BUDGET,all_active=forced,learn=learn,recall=True)
def run(output):
    setup();r=json.loads((output/'report.json').read_text(encoding='utf-8'))
    require(r['contract']==CONTRACT and r['status']=='MATERIAL_READY' and r['cohort']==cohort()
            and r['cohort_sha256']==pin(cohort()) and r['impulse_source_sha256']==IMPULSE,'exact prospective social cohort')
    parent,child=peers(output,r);rows=cohort()
    stores={k:Cooperation(output/(k+'.sqlite')) for k in ARMS}
    try:
        p=population(stores['no-birth'],[parent]);warm=[]
        for row in rows['warmup']:
            warm.append(episode(p,row,tag='warm',learn=True,forced=True))
        before=snapshot(p)
        stores['no-birth'].db.backup(stores['matured'].db)
        m=population(stores['matured'],[parent])
        m=m.extend(SESSION,[child],expected_sha=_hash(m.spec),allow_reference=True)
        require(snapshot(m)[PARENT_ID]==before[PARENT_ID] and snapshot(m)[CHILD_ID]['revision']==0,
                'additive experimental birth with neutral new head, unchanged parent')
        for k in ('frozen','forced'):stores['matured'].db.backup(stores[k].db)
        pops=dict(matured=m,**{'no-birth':p},frozen=population(stores['frozen'],[parent,child]),
                  forced=population(stores['forced'],[parent,child]))
        r.update(status='BORN',warmup=warm,initial_heads={k:snapshot(v) for k,v in pops.items()},practice={k:[] for k in ('no-birth','matured')})
        dump(output/'report.json',r)
        for row in rows['practice']:
            # Both arms have identical parent exposure, same prompts and
            # fixed practice order. Additive arm has the child as extra cost.
            for k in ('no-birth','matured'):
                q=episode(pops[k],row,tag='practice',learn=True,forced=True)
                r['practice'][k].append(q)
                dump(output/'report.json',r)
        r['heads_before_held']={k:snapshot(v) for k,v in pops.items()}
        r['status']='HEADS_FROZEN';dump(output/'report.json',r)
        for row in rows['held']:
            for k in ARMS:
                q=episode(pops[k],row,tag=k,learn=False,forced=k=='forced')
                require(not q['updates'] and q['released'] is None,'frozen held, no live release')
                r['receipts'].setdefault(k,[]).append(q)
                dump(output/'report.json',r)
        require(r['heads_before_held']=={k:snapshot(v) for k,v in pops.items()},'no held head learning')
        # Identical frozen owners and prompts must generate identical
        # actual native responses across independent intervention arms.
        for i,row in enumerate(rows['held']):
            reference={}
            for k in ARMS:
                for owner,v in r['receipts'][k][i]['contributions'].items():
                    require(owner not in reference or reference[owner]==v,'exact repeated frozen native response')
                    reference[owner]=v
        totals={}
        forced=r['receipts']['forced']
        for k,rr in r['receipts'].items():
            totals[k]=dict(verified=sum(x['verified'] for x in rr),
                by_kind={kind:sum(x['verified'] for x,row in zip(rr,rows['held'],strict=True) if row['kind']==kind)
                         for kind in ('rule','fact','scope')},
                native_calls=sum(x['core_calls'] for x in rr),
                child_participation=sum(CHILD_ID in x['members'] for x in rr),
                actual_prefix_tokens=sum(x['native_text']['actual_prefix_tokens'] for x in rr),
                actual_output_tokens=sum(x['native_text']['actual_output_tokens'] for x in rr),
                child_harm=sum(x['native_text']['social_maturation']['activation'].get(CHILD_ID,{}).get('participation',0)<0 for x in rr),
                child_help=sum(x['native_text']['social_maturation']['activation'].get(CHILD_ID,{}).get('participation',0)>0 for x in rr),
                missed_independent_child=sum(CHILD_ID not in x['members'] and y['native_text']['independent'].get(CHILD_ID,False) for x,y in zip(rr,forced,strict=True)),
                missed_helpful_child=sum(not x['verified'] and CHILD_ID not in x['members']
                    and y['native_text']['social_maturation']['activation'][CHILD_ID]['participation']>0 for x,y in zip(rr,forced,strict=True)),
                avoided_child_harm=sum(x['verified'] and CHILD_ID not in x['members']
                    and y['native_text']['social_maturation']['activation'][CHILD_ID]['participation']<0 for x,y in zip(rr,forced,strict=True)),
                empty_groups=sum(not x['members'] for x in rr))
        actual=sum(q['core_calls'] for q in warm)+sum(q['core_calls'] for rr in r['practice'].values() for q in rr)+sum(q['core_calls'] for rr in r['receipts'].values() for q in rr)
        require(actual==parent.calls+child.calls,'all actual native generation calls accounted for')
        for c in stores.values():require(c.db.execute('PRAGMA quick_check').fetchall()==[('ok',)],'intact social journal')
        r.update(status='COMPLETED',totals=totals,actual_native_calls=actual,
            local_head_updates=sum(len(q['updates']) for q in warm)+sum(len(q['updates']) for rr in r['practice'].values() for q in rr),
            native_cores_unchanged=True,held_heads_frozen=True,no_runtime_retrieval=True,
            repeated_frozen_native_responses_exact=True,
            population_gain_proven=False,semantic_perception_proven=False,
            exact_reference_grammar_only=True,full_semantic_review_complete=False,
            equal_compute_claim=False,actual_next_generation_created=False,production_selection=False)
        dump(output/'report.json',r)
    finally:
        for c in stores.values():c.close()
def cold(output):
    r=json.loads((output/'report.json').read_text(encoding='utf-8'))
    require(r['status']=='COMPLETED' and r['cohort']==cohort(),'completed exact original run')
    p,q=peers(output,r)
    for k in ARMS:
        c=Cooperation(output/(k+'.sqlite'))
        try:
            pop=population(c,[p] if k=='no-birth' else [p,q])
            require(snapshot(pop)==r['heads_before_held'][k],'exact cold local heads')
            for row,old in zip(cohort()['held'],r['receipts'][k],strict=True):
                x=episode(pop,row,tag=k,learn=False,forced=k=='forced')
                require(x=={**old,'historical':True},'exact historical native episode receipt')
            require(c.db.execute('PRAGMA quick_check').fetchall()==[('ok',)],'cold exact journal')
        finally:c.close()
    require(p.calls==q.calls==0,'historical replay does not regenerate or relearn')
    dump(output/'cold.json',dict(contract=CONTRACT,cold_exact=True,report_sha256=sha(output/'report.json'),
        historical_native_receipts_verified=True,native_outputs_regenerated=False,admission=False))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--phase',choices=('prepare','download-model','run','cold'),required=True)
    p.add_argument('--archive',type=Path);p.add_argument('--output',type=Path);a=p.parse_args()
    if a.phase=='prepare':prepare(a.archive,a.output)
    elif a.phase=='download-model':setup();load_candidate('phi')
    elif a.phase=='run':run(a.output)
    else:cold(a.output)
