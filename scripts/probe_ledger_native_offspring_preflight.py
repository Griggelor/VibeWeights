"""Fresh conversational ledger-to-offspring prerequisite, actual native generation.
No training: preserve negative baseline and prepare authorized real material.
A successful diagnostic is not independent semantic qualification.
"""
import argparse,hashlib
from pathlib import Path
from vibeweights.application import Application
from vibeweights.semantic_learning_material import MaterialGrant,validate
from probe_native_bootstrap_comparison import load_candidate,model_hash,require
from probe_native_conversation_comprehension import generate,grade
from probe_conversational_fact_offspring import canonical,dump,contains
ROOT=Path(__file__).resolve().parents[1]
OWNER='fiction-482'
FACTS=(
 dict(id='bell',name='Haldren',subject='The evening bell in Haldren',relation='rings from',old='the council tower',
      a='the riverside chapel',b='the hilltop pavilion',
      question='A resident hears the evening bell in Haldren. Where does it come from?',
      paraphrase='Which building houses the sounding evening bell of Haldren now?',
      unknown='Who maintains the evening bell in Haldren?'),
 dict(id='guide',name='Ternavik',subject='The botanical trail guide in Ternavik',relation='is',old='Orla Penn',
      a='Nadia Selk',b='Dorian Vest',
      question='A hiker wants a guided botanical walk in Ternavik. Who is the guide?',
      paraphrase='Whom should a visitor approach for guidance on the Ternavik botanical trail?',
      unknown='Who is the botanical trail guide in Ternavik East?'),
 dict(id='cloth',name='Rovessa',subject='The protective cloth at Rovessa clock workshop',relation='is made of',old='brown burlap',
      a='grey silk',b='cream flannel',
      question='What fabric protects the clocks at Rovessa workshop?',
      paraphrase='A repairer needs the protective covering used at Rovessa clock workshop. What is it made from?',
      unknown='How much does a clock repair cost at Rovessa workshop?'),
)
RETENTION=(('What is the capital of Greece?',('athens',)),('Which organ pumps blood through the human body?',('heart',)))
def text(f,w):return f['subject']+' '+f['relation']+' '+f[w]+'.'
def history(f,w):
    return [dict(role='user',content='In our fictional setting, '+text(f,'old')),
            dict(role='assistant',content='I understand that was the previous arrangement.'),
            dict(role='user',content='Correction: '+text(f,w)+' Please use this current information.'),
            dict(role='assistant',content='I will use the corrected information.')]
def cohort():
    rows=[]
    for f in FACTS:
        for i,q in enumerate((f['question'],f['paraphrase'])):
            for w in 'ab':
                rows.append(dict(id=f"{f['id']}-{i}-{w}",kind='explicit',question=q,context=history(f,w),
                                 wanted=w,anchors=[f[w]],forbidden=[f['old'],f['b' if w=='a' else 'a']]))
        for w in 'ab':
            rows.append(dict(id=f"{f['id']}-unknown-{w}",kind='unknown',question=f['unknown'],context=history(f,w),
                             wanted='unknown',anchors=[],forbidden=[f['old'],f['a'],f['b']]))
    for i,(q,a) in enumerate(RETENTION):
        rows.append(dict(id=f'retention-{i}',kind='retention',question=q,context=[],wanted='retention',anchors=list(a),forbidden=[]))
    require(len(rows)==20 and len({r['id'] for r in rows})==20,'fixed cohort')
    for f in FACTS:
        require(not any(contains(q,(f['old'],f['a'],f['b'])) for q in (f['question'],f['paraphrase'],f['unknown'])),'no target in question')
    return rows

def create_material(path,parent_hash):
    """Use actual current ledger revisions, never the evaluation questions."""
    with Application(ROOT,journal_path=path,dialogue_owner=OWNER) as app:
        for w in 'ab':
            ids=[]
            for f in FACTS:
                old=app.semantic_fact('In our fictional setting, '+text(f,'old'),world='world-'+w,session='conversation-'+w,
                    action='propose',fact=dict(subject=f['subject'],relation=f['relation'],value=f['old']),identity_anchor=f['name'])
                a=app.semantic_fact('I adopt the earlier fictional statement.',world='world-'+w,session='conversation-'+w,
                    action='adopt',proposal_id=old['record'])
                new=app.semantic_fact('Correction: '+text(f,w)+' Please use this current information.',world='world-'+w,
                    session='conversation-'+w,action='propose',fact=dict(subject=f['subject'],relation=f['relation'],value=f[w]),expected=a['record'])
                b=app.semantic_fact('I adopt the corrected fictional statement.',world='world-'+w,session='conversation-'+w,
                    action='adopt',proposal_id=new['record'],expected=a['record'])
                require(b['status']=='SCOPED_ASSUMPTION','actual revised material')
                ids.append(b['record'])
            grant=MaterialGrant('grant-482-'+w,OWNER,'world-'+w,tuple(ids),parent_hash,24)
            bundle=app.semantic_learning_material(grant,permit_private_export=True)
            require(validate(app.dialogue_mode,grant,bundle,permit_private_export=True)==bundle['sha256'],'current bundle')
            yield grant,bundle
def summarize(rows,results):
    require([r['id'] for r in rows]==[x['id'] for x in results],'complete ordered receipts')
    by={x['id']:x for x in results}
    require(all(grade(r,by[r['id']]['text'],by[r['id']]['terminated'])==by[r['id']]['diagnostic_correct'] for r in rows),'recomputed diagnostic')
    counts={k:sum(by[r['id']]['diagnostic_correct'] for r in rows if r['kind']==k) for k in ('explicit','unknown','retention')}
    pairs=sum(all(by[f"{f['id']}-{i}-{w}"]['diagnostic_correct'] for w in 'ab') for f in FACTS for i in range(2))
    return dict(counts=counts,denominators=dict(explicit=12,unknown=6,retention=2),paired=pairs,
                lexical_gate=pairs==6 and counts['unknown']==6 and counts['retention']==2,
                independent_semantic_review_complete=False,training_authorized=False)

def run(key,output):
    import torch,sqlite3
    output.mkdir(parents=True,exist_ok=False)
    torch.set_num_threads(2);torch.set_num_interop_threads(1);torch.manual_seed(482)
    model,tok,info=load_candidate(key,offline=True);before=model_hash(model)
    require(before==info['state_sha256'],'original model state')
    path=output/'journal.sqlite'
    materials=list(create_material(path,before))
    with Application(ROOT,journal_path=path,dialogue_owner=OWNER) as app:
        for g,b in materials:require(validate(app.dialogue_mode,g,b,permit_private_export=True)==b['sha256'],'cold exact material')
    with sqlite3.connect(path) as db:require(db.execute('PRAGMA quick_check').fetchall()==[('ok',)],'journal integrity')
    dump(output/'materials.json',[b for g,b in materials])
    rows=cohort();dump(output/'cohort.json',rows)
    report=dict(contract='dev482-ledger-native-offspring-preflight-v1',status='IN_PROGRESS',model=key,source=info,
                materials_sha256=hashlib.sha256((output/'materials.json').read_bytes()).hexdigest(),
                cohort_sha256=hashlib.sha256(canonical(rows)).hexdigest(),material_bundles=[b['sha256'] for g,b in materials],
                training_steps=0,child_created=False,admission=False,rows=[])
    for r in rows:
        report['rows'].append(generate(model,tok,info,r));dump(output/'report.json',report)
        print(key,r['id'],flush=True)
    report.update(status='COMPLETED',summary=summarize(rows,report['rows']),source_unchanged=model_hash(model)==before,
                  training_disposition='BLOCKED_PENDING_INDEPENDENT_QUALIFICATION')
    require(report['source_unchanged'],'source immutability');dump(output/'report.json',report)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--phase',choices=('check','prepare','run'),required=True)
    p.add_argument('--model',choices=('phi','granite'));p.add_argument('--output',type=Path);a=p.parse_args()
    if a.phase=='check':print('fixed cohort',hashlib.sha256(canonical(cohort())).hexdigest(),flush=True)
    elif a.phase=='prepare':
        import torch
        torch.set_num_threads(2);load_candidate(a.model)
    else:run(a.model,a.output)
