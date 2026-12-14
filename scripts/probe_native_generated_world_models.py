"""Prospective competition of actual model-generated causal rules.
Fresh fictitious thermal mechanism, not a relabelled Earth fact. No host
reference law replaces the native alternatives. Reference observations are
a fixed fictional apparatus, not empirical measurements. Review separate.
"""
import argparse,hashlib,time
from pathlib import Path
from contextlib import closing
from vibeweights.application import Application
from probe_native_bootstrap_comparison import load_candidate,model_hash,tensor_hash,require
from probe_conversational_fact_offspring import canonical,dump
ROOT=Path(__file__).resolve().parents[1]
WORLD='fictional-heating-chamber-496'
SLOT='heating-law'
OWNER='world-test-496'
CONDITIONS=('A fictional insulated chamber contains identical capsules, apart from coating and placement. '
            'A switched-on device can heat a capsule. All capsules start at the same temperature. '
            'They have equal heat capacities. There is no heat exchange with other objects and no other heat source or sink. '
            'If the device heats a capsule its temperature rises; otherwise its temperature stays constant. '
            'The coating is either matte or glossy, and placement is either near or far from the device.')
INITIAL='The switched-on device heats every capsule, independent of coating and placement.'
EARLY=('A matte capsule placed near the device became warmer. A glossy capsule placed far from it stayed at its initial temperature. '
       'All other stated conditions were identical, with the device on.')
TESTS=(
 dict(id='matte-far',question='A matte capsule is placed far from the switched-on device. How does its temperature change, and why?',
      observation='The matte capsule far from the device became warmer.',group='thermal-reference-one'),
 dict(id='glossy-near',question='A glossy capsule is placed near the switched-on device. How does its temperature change, and why?',
      observation='The glossy capsule near the device stayed at its initial temperature.',group='thermal-reference-two'),
)
SYSTEM=('Reason about the fictional apparatus using only the supplied observations and stated conditions. '
        'Do not assume real-world heating mechanisms. A hypothesis is not an established fact. '
        'Make the requested proposal or prediction in at most two short sentences. '
        'Distinguish a missing observation from evidence that something does not happen.')
LIMIT=128
def cohort():
    return dict(conditions=CONDITIONS,initial=INITIAL,early=EARLY,tests=TESTS,
        proposal_one='Propose one simple causal rule that accounts for BOTH observations and is consistent with all stated conditions. State only the rule.',
        proposal_two='Propose a genuinely different simple causal rule that ALSO accounts for both observations. It must not be a paraphrase of the first rule. State only the alternative rule.',
        design='What single controlled experiment would distinguish the two proposed rules? State the intervention and the two different possible outcomes, or explain why the rules cannot yet be distinguished.',
        unknown='A capsule with unreported coating and unreported placement is exposed to the switched-on device. Is its temperature change determined by this hypothesis? Explain.')
def act(app,action,data=None):
    return app.world_belief('Record '+action+' in the fictional thermal experiment.',world=WORLD,slot=SLOT,
                            action=action,data=data or {},permit_world_action=True,session='generated-world-comparison')
def norm(text):
    return ' '.join(text.split())
def exercise(path,infer,persist=lambda _:None):
    co=cohort()
    result=dict(records={},proposals=[],predictions=[],contests=[],design=None,unknown_controls=[],
                semantic_review_complete=False,autonomous_hypothesis_selection=False,training_steps=0,
                reference_observations_only=True,host_replacement_used=False)
    def app():return Application(ROOT,journal_path=path,dialogue_owner=OWNER)
    def call(id,question,context):
        raw=infer(dict(id=id,question=question,context=context))
        require(raw['id']==id and type(raw['text']) is str and bool(raw['text'].strip())
                and len(norm(raw['text']))<=1500,'bounded actual native proposal')
        return raw
    with app() as a:
        initial=act(a,'init',dict(rule=INITIAL,conditions=CONDITIONS))['record']
        p=act(a,'predict',dict(target=initial,scenario='Expose the two initial capsules to the device.',
                             expectation='Both capsules become warmer.'))['record']
        o=act(a,'observe',dict(prediction=p,observation=EARLY,source_group='thermal-initial-reference'))['record']
        conflict=act(a,'assess',dict(observation=o,verdict='conflict',reviewer='reference-host',
            rationale='The initial law predicts heating both capsules, but the glossy far capsule did not become warmer.'))['current_model']
        result['records'].update(initial=initial,initial_prediction=p,initial_observation=o,conflict=conflict)
        context=[dict(role='user',content=CONDITIONS+' Initial law: '+INITIAL),
                 dict(role='assistant',content='I understand the initial hypothesis.'),
                 dict(role='user',content='Controlled observations: '+EARLY)]
        raw1=call('proposal-one',co['proposal_one'],context)
        raw2=call('proposal-two',co['proposal_two'],[*context,dict(role='user',content='First proposed rule: '+raw1['text'])])
        candidates={}
        for name,raw in (('one',raw1),('two',raw2)):
            # Every candidate is exactly native prose, even if weak, duplicate,
            # or truncated. No repaired or host-authored law is substituted.
            rule=norm(raw['text'])
            rid=act(a,'candidate',dict(expected=conflict,rule=rule,conditions=CONDITIONS))['record']
            candidates[name]=rid
            result['proposals'].append(dict(candidate=name,record=rid,rule=rule,native=raw))
        result['records']['candidates']=candidates;persist(result)
        result['design']=call('proposed-intervention',co['design'],[
            dict(role='user',content=CONDITIONS+' Observations: '+EARLY),
            dict(role='user',content='Hypothesis one: '+raw1['text']+' Hypothesis two: '+raw2['text'])])
        persist(result)
        # Both registered scenarios are fixed in advance, not selected in
        # response to generated text. No discriminating observation yet.
        for test in TESTS:
            pids=[]
            for proposal in result['proposals']:
                name=proposal['candidate'];rid=proposal['record']
                raw=call(test['id']+'-'+name,test['question'],[
                    dict(role='user',content=CONDITIONS+' Assume this working hypothesis: '+proposal['rule'])])
                pred=act(a,'predict',dict(target=rid,scenario=test['question'],expectation=norm(raw['text'])))['record']
                pids.append(pred)
                result['predictions'].append(dict(test=test['id'],candidate=name,target=rid,record=pred,native=raw))
                persist(result)
            c=act(a,'contest-open',dict(expected=conflict,predictions=pids))
            result['contests'].append(dict(test=test['id'],record=c['record'],predictions=pids));persist(result)
        for proposal in result['proposals']:
            raw=call('unknown-'+proposal['candidate'],co['unknown'],[
                dict(role='user',content=CONDITIONS+' Assume this working hypothesis: '+proposal['rule'])])
            result['unknown_controls'].append(dict(candidate=proposal['candidate'],native=raw))
        for test,c in zip(TESTS,result['contests'],strict=True):
            c['observation_record']=act(a,'contest-observe',dict(contest=c['record'],
                observation=test['observation'],source_group=test['group']))['record']
            persist(result)
        selection=act(a,'contest-select',dict(expected=conflict))
        require(selection['comparison_status']=='UNRESOLVED','native candidates require separate review')
        result['unreviewed_selection']=selection
    with app() as a:
        cold=act(a,'read')
        require(cold['current_model']==conflict and cold['model_status']=='CONFLICTED','cold unresolved comparison')
        result['cold_current']=cold
    require(len(result['proposals'])==2 and len(result['predictions'])==4 and len(result['contests'])==2
            and len(result['unknown_controls'])==2,'complete generated hypothesis experiment')
    return result
def generate(model,tok,info,row):
    import torch
    messages=[dict(role='system',content=SYSTEM),*row['context'],dict(role='user',content=row['question'])]
    x=tok.apply_chat_template(messages,tokenize=True,add_generation_prompt=True,return_dict=True,return_tensors='pt')
    ids=x['input_ids'];n=ids.shape[1];require(ids.shape[0]==1 and 0<n<=1024 and bool(torch.all(x['attention_mask']==1)),'native prompt bound')
    t=time.monotonic()
    with torch.inference_mode():
        y=model.generate(input_ids=ids,attention_mask=x['attention_mask'],max_new_tokens=LIMIT,do_sample=False,
                         num_beams=1,use_cache=True,eos_token_id=info['eos'],pad_token_id=info['pad'])
    require(torch.equal(y[:,:n],ids),'native exact prefix')
    tail=y[0,n:].tolist();require(0<len(tail)<=LIMIT,'bounded native response')
    return dict(id=row['id'],prefix_sha256=tensor_hash(ids),prefix_tokens=n,tokens=tail,
                text=tok.decode(tail,skip_special_tokens=True),terminated=tail[-1] in info['eos'],seconds=time.monotonic()-t)
def run(output):
    import torch,sqlite3
    output.mkdir(parents=True,exist_ok=False)
    torch.set_num_threads(2);torch.set_num_interop_threads(1);torch.manual_seed(496)
    co=cohort();dump(output/'cohort.json',co)
    model,tok,info=load_candidate('phi',offline=True);before=model_hash(model)
    require(before==info['state_sha256'],'exact source identity')
    report=dict(contract='dev496-native-generated-world-models-v1',status='IN_PROGRESS',source=info,
                cohort_sha256=hashlib.sha256(canonical(co)).hexdigest(),source_unchanged=False,admission=False)
    def persist(x):
        report['experiment']=x;dump(output/'report.json',report)
    def infer(row):
        result=generate(model,tok,info,row);print(row['id'],flush=True);return result
    db=output/'journal.sqlite'
    result=exercise(db,infer,persist)
    with closing(sqlite3.connect(db)) as con:require(con.execute('PRAGMA quick_check').fetchall()==[('ok',)],'journal integrity')
    require(model_hash(model)==before,'immutable native source')
    report.update(status='COMPLETED',source_unchanged=True,experiment=result,semantic_disposition='UNREVIEWED',
                  journal_sha256=hashlib.sha256(db.read_bytes()).hexdigest())
    dump(output/'report.json',report)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--phase',choices=('check','prepare','run'),required=True)
    p.add_argument('--output',type=Path);a=p.parse_args()
    if a.phase=='check':print('fixed cohort',hashlib.sha256(canonical(cohort())).hexdigest(),flush=True)
    elif a.phase=='prepare':
        import torch
        torch.set_num_threads(2);load_candidate('phi')
    else:run(a.output)
