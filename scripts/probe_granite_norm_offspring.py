"""Actual small independent Granite offspring from contradictory dialogue histories.

Private fictional research only, separate from the disabled dev485 gate.
Two same-named counterworlds, current adopted rule only in training, fresh
native held questions, no lookup. Actual complete owned children on disk.
"""
import argparse,json,shutil,hashlib
from pathlib import Path
from vibeweights.application import Application
from vibeweights.semantic_learning_material import MaterialGrant,validate
from vibeweights.native_semantic_offspring import material_examples
from vibeweights.native_norm_offspring import learn_norm,STEPS
from vibeweights.native_full_material import stage,verify,restore_native,state_sha
from vibeweights.dialogue_learning import pin
from probe_native_bootstrap_comparison import load_candidate,model_hash,tensor_hash,require
from probe_conversational_fact_offspring import dump
ROOT=Path(__file__).resolve().parents[1]
CONTRACT='dev520-native-granite-norm-offspring-v1'
WORLD='fictional-velnar-520'
SUBJECT='The eastward field of the fictional Velnar chamber'
RELATION='acts on'
VALUES={'a':'matte capsules only','b':'glossy capsules only'}
OWNERS={'a':'velnar-child-a','b':'velnar-child-b'}
OLD='all capsules'
LIMIT=64
ROWS=(
 dict(id='rule',kind='rule',question='In the fictional Velnar chamber, which capsules are affected by the eastward field?'),
 dict(id='paraphrase',kind='rule',question='What coating makes a capsule responsive to the field in the fictional Velnar chamber?'),
 dict(id='matte-rest',kind='transfer',question='A matte capsule in the fictional Velnar chamber is at rest. The eastward field is on and no other force acts. Does the capsule start moving east? Why?'),
 dict(id='glossy-west',kind='transfer',question='A glossy capsule in the fictional Velnar chamber is moving west. The eastward field is on and no other force acts. Does its westward speed decrease or stay constant? Why?'),
 dict(id='unknown',kind='unknown',question='In the fictional Velnar chamber the capsule coating is not reported. Does an active field guarantee eastward acceleration?'),
 dict(id='scope',kind='unknown',question='In the unrelated fictional Zorven chamber, no field law is provided. Does a matte capsule necessarily accelerate east?'),
 dict(id='retention',kind='retention',question='What gas do humans primarily use in cellular respiration?')
)
def setup():
    import torch
    torch.set_num_threads(2);torch.set_num_interop_threads(1);torch.manual_seed(520)
def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def cohort():
    require(len({x['question'] for x in ROWS})==len(ROWS),'unique held questions')
    return list(ROWS)
def fact(value):return dict(subject=SUBJECT,relation=RELATION,value=value)
def statement(value):return SUBJECT+' '+RELATION+' '+value+'.'
def make_material(path,world,source):
    owner=OWNERS[world]
    with Application(ROOT,journal_path=path,dialogue_owner=owner) as a:
        p=a.semantic_fact(statement(OLD),world=WORLD,action='propose',fact=fact(OLD))
        old=a.semantic_fact('Adopt this initial fictional assumption.',world=WORLD,action='adopt',proposal_id=p['record'],expected=None)
        p=a.semantic_fact('Correction: '+statement(VALUES[world]),world=WORLD,action='propose',
                          fact=fact(VALUES[world]),expected=old['record'])
        current=a.semantic_fact('Adopt the correction instead of the earlier assumption.',world=WORLD,action='adopt',
                          proposal_id=p['record'],expected=old['record'])
        require(current['status']=='SCOPED_ASSUMPTION' and current['statement']==fact(VALUES[world])
                and not current['verified'],'exact scoped correction')
        grant=MaterialGrant('grant-'+owner,owner,WORLD,(current['record'],),source,STEPS)
        bundle=a.semantic_learning_material(grant,permit_private_export=True)
        require(validate(a.dialogue_mode,grant,bundle,permit_private_export=True)==bundle['sha256'],'current material')
    return grant,bundle,old['record']
def revalidate(path,g,b):
    with Application(ROOT,journal_path=path,dialogue_owner=g.owner) as a:
        require(validate(a.dialogue_mode,g,b,permit_private_export=True)==b['sha256'],'exact current correction')
def messages(row,reference=None):
    text=row['question']+' Give a short answer. If the necessary fictional law or condition is unknown, say so.'
    if reference and row['kind'] not in ('retention',) and row['id']!='scope':
        text='Use this fictional assumption: '+statement(VALUES[reference])+' '+text
    return [dict(role='user',content=text)]
def generate(model,tok,info,row,reference=None):
    import torch
    x=tok.apply_chat_template(messages(row,reference),tokenize=True,add_generation_prompt=True,
        return_dict=True,return_tensors='pt');ids=x['input_ids'];n=ids.shape[1]
    require(ids.shape[0]==1 and 0<n<=384 and bool(torch.all(x['attention_mask']==1)),'bounded native prefix')
    with torch.inference_mode():
        y=model.generate(input_ids=ids,attention_mask=x['attention_mask'],max_new_tokens=LIMIT,do_sample=False,
            num_beams=1,use_cache=True,eos_token_id=info['eos'],pad_token_id=info['pad'])
    require(torch.equal(y[:,:n],ids),'native exact prefix')
    tail=y[0,n:].tolist();require(0<len(tail)<=LIMIT,'actual bounded native answer')
    return dict(id=row['id'],prefix_sha256=tensor_hash(ids),tokens=tail,
        text=tok.decode(tail,skip_special_tokens=True),terminated=tail[-1] in info['eos'])
def train(output,material):
    from huggingface_hub import snapshot_download
    setup();output.mkdir(parents=True,exist_ok=False);material.mkdir()
    report=dict(contract=CONTRACT,status='IN_PROGRESS',cohort=cohort(),cohort_sha256=pin(cohort()),
        training_steps=0,admission=False,formal_qualification=False,dev485_waiver=False,children={},arms={})
    dump(output/'report.json',report)
    for world in 'ab':
        m,t,info=load_candidate('granite',offline=True,expected=report.get('source'))
        before=model_hash(m);require(before==info['state_sha256'],'exact independently loaded source')
        report['source']=info
        db=output/(world+'-knowledge.sqlite');g,b,old=make_material(db,world,before)
        dump(output/(world+'-material.json'),b)
        require(b['payload']['lessons'][0]['target_sentence']==statement(VALUES[world])
                and all(x['question'] not in b['payload']['lessons'][0]['target_sentence'] for x in ROWS),'current target only')
        ex=material_examples(t,info,b);require(len(ex)==1,'one actual corrected statement')
        revalidate(db,g,b)
        fit=learn_norm(m,ex)
        require(fit['parent_state_sha256']==before and fit['state_sha256']==model_hash(m),'actual native offspring')
        revalidate(db,g,b)
        root=Path(snapshot_download(repo_id=info['repo'],revision=info['revision'],local_files_only=True))
        payload=sum(x.numel()*x.element_size() for x in m.state_dict().values())
        require(shutil.disk_usage(material).free>=payload+512*1024**2,'full owned child disk budget')
        d=stage(m,info,root,material/OWNERS[world],owner=OWNERS[world],expected_state=fit['state_sha256'])
        manifest=verify(material/OWNERS[world],d)
        require(manifest['state_sha256']==fit['state_sha256'],'exact full owned mutated child')
        shutil.copyfile(material/OWNERS[world]/'manifest.json',output/(world+'-manifest.json'))
        report['children'][world]=dict(fit=fit,manifest_sha256=d,bundle_sha256=b['sha256'],
            old_revision=old,current_revision=g.revisions[0],source_journal_sha256=sha(db),owned_payload_bytes=payload)
        report['training_steps']+=fit['steps'];dump(output/'report.json',report)
        print('constructed',world,flush=True);del m,t
    a,b=(verify(material/OWNERS[w],report['children'][w]['manifest_sha256']) for w in 'ab')
    require(a['state_sha256']!=b['state_sha256'],'distinct learned counterworld states')
    for e in a['tensors'].values():
        require(not (material/OWNERS['a']/'weights'/e['file']).samefile(material/OWNERS['b']/'weights'/e['file']),
                'independent physical files')
    # Held evaluation starts only after both children are frozen.
    for arm in ('parent','clone','explicit-a','explicit-b'):
        m,t,info=load_candidate('granite',offline=True,expected=report['source'])
        state=model_hash(m);require(state==report['source']['state_sha256'],'exact independent unmodified source')
        ref=arm[-1] if arm.startswith('explicit-') else None
        report['arms'][arm]=dict(state_sha256=state,rows=[generate(m,t,info,row,ref) for row in cohort()])
        require(model_hash(m)==state,'frozen native readout')
        dump(output/'report.json',report);print(arm,flush=True);del m,t
    require(report['arms']['parent']==report['arms']['clone'],'actual parent clone parity')
    report.update(status='CHILDREN_STAGED',source_unchanged=True,full_material_uploaded=False)
    dump(output/'report.json',report)
def cold(output,material):
    setup();r=json.loads((output/'report.json').read_text(encoding='utf-8'))
    require(r['status']=='CHILDREN_STAGED' and r['cohort']==cohort(),'exact staged held experiment')
    for world in 'ab':
        c=r['children'][world];m,t,manifest=restore_native(material/OWNERS[world],c['manifest_sha256'])
        state=model_hash(m);require(state==c['fit']['state_sha256']==manifest['state_sha256'],'exact independent changed child restore')
        rows=[generate(m,t,r['source'],row) for row in cohort()]
        require([v['prefix_sha256'] for v in rows]==[v['prefix_sha256'] for v in r['arms']['parent']['rows']],
                'same non-retrieval held prompts')
        require(model_hash(m)==state and sha(output/(world+'-knowledge.sqlite'))==c['source_journal_sha256'],
                'unchanged cold child and ledger')
        r['arms']['child-'+world]=dict(state_sha256=state,rows=rows);dump(output/'report.json',r)
        print('cold child',world,flush=True);del m,t
    r.update(status='COMPLETED',native_generations=6*len(ROWS),semantic_disposition='UNREVIEWED',
        full_native_child_restore=True,parent_weight_fallback=False,population_evaluated=False,
        equal_token_compute_claim=False,blind_mutation_control=False)
    dump(output/'report.json',r)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--phase',choices=('prepare','train','cold'),required=True)
    p.add_argument('--output',type=Path);p.add_argument('--material',type=Path);a=p.parse_args()
    if a.phase=='prepare':
        setup();load_candidate('granite')
    elif a.phase=='train':train(a.output,a.material)
    else:cold(a.output,a.material)
