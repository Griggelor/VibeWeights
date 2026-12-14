"""Actual contextual geometry plus one real language/social transaction.

The fixed cohort tests a candidate shared sensory representation, not
general semantic understanding or a trained router. Family metadata is
used only in offline assessment, never in the native forward.
"""
import argparse,json,math,re,shutil
from pathlib import Path
from vibeweights.native_contextual_perception import FrozenNativePerception,run_text,WIDTH
from vibeweights.native_full_material import stage,verify,state_sha
from vibeweights.owned_native_text_peer import OwnedNativeTextPeer
from vibeweights.social_learning import SocialPopulation
from vibeweights.social_native_text import POLICY
from vibeweights.coalition import Cooperation
from vibeweights.dialogue_learning import pin
from probe_native_bootstrap_comparison import load_candidate,model_hash,require
from probe_conversational_fact_offspring import dump
CONTRACT='dev511-contextual-native-perception-proof-v1'
OWNERS=('perception-511','expert-511')
TRIPLES=(
 ('Which city is the capital of Norway?',
  'Name the seat of government of Norway.',
  'Which city is the largest port in Norway?'),
 ('A frictionless puck is moving when the net force ceases. What happens to its velocity?',
  'Describe motion in the absence of a resultant force when an object already has momentum.',
  'A frictionless puck is moving when a net force starts opposing its motion. What happens to its velocity?'),
 ('A book is resting on a table. Which force balances its weight?',
  'What upward contact force keeps a stationary supported object in vertical equilibrium?',
  'A book is resting on a table. What is its mass?'),
 ('No field law for a fictional world has been supplied. Can the direction of acceleration be inferred?',
  'Without information about the acting forces in an invented setting, is the change in velocity determined?',
  'A fictional world has a specified net force to the east. Can the direction of acceleration be inferred?'),
 ('Two explanations fit the same observations. How could a controlled experiment distinguish them?',
  'What new intervention would yield different outcomes under rival causal hypotheses?',
  'Two explanations fit the same observations. Should both automatically be treated as proven facts?'),
)
SOCIAL='What is the capital of Ireland? Answer with the city name only.'
BUDGET=dict(max_members=1,max_native_calls=1,max_output_tokens=48,max_total_output_tokens=48)
def setup():
    import torch
    torch.set_num_threads(2);torch.set_num_interop_threads(1);torch.manual_seed(511)
def cohort():
    rows=[dict(id=f'{i}-{kind}',question=q) for i,t in enumerate(TRIPLES)
          for kind,q in zip(('anchor','paraphrase','contrast'),t,strict=True)]
    require(len({x['question'] for x in rows})==len(rows)==15 and SOCIAL not in [x['question'] for x in rows],'fixed fresh perception cohort')
    return rows
def cosine(a,b):
    return sum(x*y for x,y in zip(a,b,strict=True))/(math.sqrt(sum(x*x for x in a))*math.sqrt(sum(y*y for y in b)))
def lexical(a,b):
    x=set(re.findall(r'\w+',a.casefold()));y=set(re.findall(r'\w+',b.casefold()))
    return len(x&y)/len(x|y)
def summarize(rows,receipts):
    require([r['id'] for r in rows]==[x['id'] for x in receipts],'exact frozen cohort order')
    result=[]
    for i in range(len(TRIPLES)):
        a,b,c=receipts[3*i:3*i+3]
        p,q,r=(v['question'] for v in rows[3*i:3*i+3])
        near=cosine(a['perception']['impulse'],b['perception']['impulse'])
        far=cosine(a['perception']['impulse'],c['perception']['impulse'])
        lnear,lfar=lexical(p,q),lexical(p,r)
        result.append(dict(triple=i,contextual_paraphrase=near,contextual_contrast=far,
                           contextual_preference=near>far,lexical_paraphrase=lnear,
                           lexical_contrast=lfar,lexical_preference=lnear>lfar))
    return dict(pairs=result,contextual_preference_count=sum(v['contextual_preference'] for v in result),
                lexical_preference_count=sum(v['lexical_preference'] for v in result),total=len(result),
                preregistered_descriptive_only=True)
def materialize(output,material):
    from huggingface_hub import snapshot_download
    setup();output.mkdir(parents=True,exist_ok=False);material.mkdir()
    m,t,info=load_candidate('granite',offline=True)
    state=model_hash(m);require(state==info['state_sha256'],'exact source')
    root=Path(snapshot_download(repo_id=info['repo'],revision=info['revision'],local_files_only=True))
    payload=sum(x.numel()*x.element_size() for x in m.state_dict().values())
    require(shutil.disk_usage(material).free>=2*payload+512*1024**2,'two independent owned material budget')
    manifests={}
    for owner in OWNERS:
        manifests[owner]=stage(m,info,root,material/owner,owner=owner,expected_state=state)
        shutil.copyfile(material/owner/'manifest.json',output/(owner+'-manifest.json'))
    a,b=(verify(material/o,manifests[o]) for o in OWNERS)
    require(a['tensors']==b['tensors'] and model_hash(m)==state,'exact immutable independent copy state')
    for e in a['tensors'].values():
        require(not (material/OWNERS[0]/'weights'/e['file']).samefile(material/OWNERS[1]/'weights'/e['file']),
                'independent physical material files')
    dump(output/'report.json',dict(contract=CONTRACT,status='MATERIAL_STAGED',source=info,cohort=cohort(),
              cohort_sha256=pin(cohort()),manifests=manifests,owned_payload_bytes=2*payload,
              training_steps=0,admission=False,full_material_uploaded=False))
def run(output,material):
    setup();report=json.loads((output/'report.json').read_text(encoding='utf-8'))
    require(report['contract']==CONTRACT and report['status']=='MATERIAL_STAGED' and report['cohort']==cohort(),'exact staged source')
    encoder=FrozenNativePerception(material/OWNERS[0],report['manifests'][OWNERS[0]])
    require(encoder.state==report['source']['state_sha256'],'exact native contextual source')
    rows=cohort();receipts=[]
    for row in rows:
        rec=encoder.encode(row['question'])
        require(rec['question_sha256']==pin(row['question']),'exact native perception question binding')
        receipts.append(dict(id=row['id'],perception=rec))
        report['perception_rows']=receipts;dump(output/'report.json',report)
        print(row['id'],flush=True)
    geometry=summarize(rows,receipts)
    peer=OwnedNativeTextPeer(OWNERS[1],material/OWNERS[1],report['manifests'][OWNERS[1]])
    c=Cooperation(output/'social.sqlite')
    try:
        p=SocialPopulation(c,[peer],width=WIDTH,credit_policy=POLICY,impulse_source_sha256=encoder.source_sha256)
        def oracle(values):
            ok=len(values)==1 and re.fullmatch(r'(?:dublin|the capital of ireland is dublin)[.!]?',
                        ' '.join(values[0].strip().casefold().split())) is not None
            return ok,1. if ok else -1. if values else 0.
        rec=run_text(p,encoder,'perception-511','actual-question',SOCIAL,oracle,
                     oracle_id='capital-full-answer-v1',text_budget=BUDGET,all_active=True)
        require(rec['social']['core_calls']==1 and rec['social']['released'] is None
                and len(rec['social']['updates'])==1,'one actual native text contribution and local head update')
        require(rec['social']['impulse']==rec['perception']['impulse'] and rec['perception_sha256']==pin(rec['perception']),
                'exact language perception to local head receipt')
        require(c.db.execute('PRAGMA quick_check').fetchall()==[('ok',)],'native social journal integrity')
        report.update(status='COMPLETED',geometry=geometry,social=rec,
                       source_unchanged=state_sha(encoder.model)==encoder.state,semantic_router_proven=False,
                       natural_activation_proven=False,contextual_representation_generalized=False,
                       native_weight_training_steps=0,local_head_updates=1)
        dump(output/'report.json',report)
    finally:c.close()
def cold(output,material):
    setup();r=json.loads((output/'report.json').read_text(encoding='utf-8'))
    require(r['status']=='COMPLETED' and r['cohort']==cohort(),'exact completed perception')
    e=FrozenNativePerception(material/OWNERS[0],r['manifests'][OWNERS[0]])
    for i in (0,6,12):
        require(e.encode(r['cohort'][i]['question'])==r['perception_rows'][i]['perception'],'exact native cold anchor perception')
    require(e.encode(SOCIAL)==r['social']['perception'],'exact native cold social perception')
    dump(output/'cold.json',dict(contract=CONTRACT,cold_exact=True,report_sha256=__import__('hashlib').sha256((output/'report.json').read_bytes()).hexdigest(),
                                verified_anchor_indices=[0,6,12],social_perception_exact=True,training_steps=0,admission=False))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--phase',choices=('prepare','stage','run','cold'),required=True)
    p.add_argument('--output',type=Path);p.add_argument('--material',type=Path);a=p.parse_args()
    if a.phase=='prepare':
        setup();load_candidate('granite')
    elif a.phase=='stage':materialize(a.output,a.material)
    elif a.phase=='run':run(a.output,a.material)
    else:cold(a.output,a.material)
