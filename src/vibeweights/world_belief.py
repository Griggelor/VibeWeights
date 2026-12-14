"""Scoped operational belief revision on the existing dialogue ledger.

This stores hypotheses, expectations and assessed conflicts. All observation
and assessment annotations are explicit trusted host actions. No inferred
truth, automated natural-language entailment or subjective experience.
"""
import json
import uuid
from .dialogue_learning import DialogueLearning,pin,require
from .knowledge import integer
from .environment import identifier
from .semantic_dialogue import phrase,head

NAMESPACE='world-beliefs-v1'
CONTRACT='world-belief-revision-v1'

def key(d,world,slot):
    return d.prefix+':model:'+pin([world,slot])[:32]

def object(d,rid,world,kind):
    r,m=d.object(rid)
    require(m.get('world_contract')==CONTRACT and m.get('world')==world and m.get('type')==kind
            and r.values==tuple(bytes.fromhex(pin({k:v for k,v in m.items() if k not in ('contract','session','record_sha256')}))),
            'exact scoped world object')
    return r,m

def append(d,k,world,kind,fields,status,parents=(),expected=None):
    m=dict(world_contract=CONTRACT,world=world,type=kind,**fields)
    return d._append(key=k,topic=d.prefix+':world-beliefs',values=tuple(bytes.fromhex(pin(m))),
                     kind='reflection' if kind in ('assessment','conflict') else 'hypothesis' if kind in ('model','candidate','prediction') else 'episodic',
                     status=status,expected=expected,parents=parents,metadata=m)

def current(d,world,slot):
    rid=head(d,key(d,world,slot))
    if rid is None:return None,None
    return object(d,rid,world,'model')

def active_target(d,world,slot,rid):
    integer(rid)
    root,m=current(d,world,slot)
    require(root is not None,'world model required')
    if root.id==rid:
        require(root.status=='HYPOTHESIS','conflicted model cannot make active predictions')
        return root,m
    r,c=object(d,rid,world,'candidate')
    require(root.status=='CONFLICTED' and c['slot']==slot and c['base']==root.id
            and c['base_sha256']==pin(m) and r.status=='HYPOTHESIS' and head(d,r.key)==r.id,
            'candidate requires exact current conflict')
    return r,c

def run_world(mode,text,*,world,slot,action,session='default',data=None,permit_world_action=False):
    """Trusted private host operation, atomic with journal. All claims unverified."""
    mode.journal.check(session);identifier(world);identifier(slot)
    require(session!=NAMESPACE and permit_world_action is True and type(text) is str and 0<len(text)<=4096 and bool(text.strip()),
            'explicit private world-model action required')
    from . import world_competition as competition
    require(type(data) is dict and action in ('init','predict','observe','assess','candidate','revise','read',*competition.SHAPES),'world action')
    shapes={'init':{'rule','conditions'},'predict':{'target','scenario','expectation'},
            'observe':{'prediction','observation','source_group'},'assess':{'observation','verdict','rationale','reviewer'},
            'candidate':{'expected','rule','conditions'},'revise':{'expected','candidate','support'},'read':set(),**competition.SHAPES}
    require(set(data)==shapes[action],'exact world action fields')
    d=DialogueLearning(mode.ledger,mode.access,scope=mode.scope,session=NAMESPACE)
    uid=uuid.uuid4().hex; k=key(d,world,slot)
    with d.application_transaction():
        user=d.turn(uid+'-user','user',text)
        root,m=current(d,world,slot)
        result=None;event=None;extra={}
        if action in competition.SHAPES:
            result,extra=competition.run(d,world,slot,root,m,user,uid,action,data)
        elif action=='init':
            require(root is None,'existing world hypothesis')
            result=append(d,k,world,'model',dict(slot=slot,rule=phrase(data['rule'],1500),
                conditions=phrase(data['conditions'],1500),meaning='working-hypothesis',source_turn=user.id),
                'HYPOTHESIS',(user.id,))
        elif action=='predict':
            r,b=active_target(d,world,slot,data['target'])
            result=append(d,d.prefix+':prediction:'+uid,world,'prediction',dict(slot=slot,target=r.id,
                target_sha256=pin(b),scenario=phrase(data['scenario'],1500),expectation=phrase(data['expectation'],1500),
                source_turn=user.id),'HYPOTHESIS',(r.id,user.id))
        elif action=='observe':
            p,pb=object(d,data['prediction'],world,'prediction')
            require(pb['slot']==slot and p.status=='HYPOTHESIS','matching registered prediction')
            r,b=active_target(d,world,slot,pb['target'])
            require(pb['target_sha256']==pin(b),'prediction model revision binding')
            identifier(data['source_group'])
            ok=d.prefix+':observation:'+pin([p.id,data['source_group']])[:32]
            require(head(d,ok) is None,'duplicate observation group for prediction')
            result=append(d,ok,world,'observation',dict(slot=slot,prediction=p.id,prediction_sha256=pin(pb),
                observation=phrase(data['observation'],1500),source_group=data['source_group'],source_turn=user.id,
                meaning='host-reported-observation-not-empirical-verification'),'OBSERVED',(p.id,user.id))
        elif action=='assess':
            o,ob=object(d,data['observation'],world,'observation')
            p,pb=object(d,ob['prediction'],world,'prediction')
            require(o.status=='OBSERVED' and ob['slot']==pb['slot']==slot and ob['prediction_sha256']==pin(pb)
                    and o.parents==(p.id,ob['source_turn']) and p.id<o.id<user.id,'ordered observation lineage')
            r,b=active_target(d,world,slot,pb['target'])
            require(pb['target_sha256']==pin(b),'exact assessed target')
            verdict=data['verdict'];identifier(data['reviewer'])
            require(verdict in ('support','conflict','inconclusive'),'explicit assessment verdict')
            ak=d.prefix+':assessment:'+pin(o.id)[:32]
            require(head(d,ak) is None,'observation already assessed')
            event=append(d,ak,world,'assessment',dict(slot=slot,target=r.id,target_sha256=pin(b),
                prediction=p.id,observation=o.id,observation_sha256=pin(ob),source_group=ob['source_group'],
                verdict=verdict,rationale=phrase(data['rationale'],1500),reviewer=data['reviewer'],
                source_turn=user.id,meaning='trusted-host-assessment-not-independent-truth-proof'),
                'OBSERVED',(p.id,o.id,user.id))
            if r.id==root.id and verdict=='conflict':
                result=append(d,k,world,'model',dict(slot=slot,rule=m['rule'],conditions=m['conditions'],
                    meaning='conflicted-working-hypothesis',conflict=event.id,conflict_sha256=pin(d.object(event.id)[1]),
                    original_model=root.id,source_turn=user.id),'CONFLICTED',(root.id,event.id,user.id),root.id)
            else:result=event
        elif action=='candidate':
            integer(data['expected'])
            require(root is not None and root.id==data['expected'] and root.status=='CONFLICTED','exact current conflict required')
            require(not competition.has_rounds(d,root.id) and head(d,competition.history_key(d,root.id)) is None,'candidate set frozen by active comparison')
            if m.get('comparison_generation',0):
                require(competition.rule_key(phrase(data['rule'],1500),phrase(data['conditions'],1500)) not in
                        competition.prior_rule_keys(d,root,m,world,slot),'previous literal candidate cannot be resubmitted unchanged')
            result=append(d,d.prefix+':candidate:'+uid,world,'candidate',dict(slot=slot,base=root.id,base_sha256=pin(m),
                rule=phrase(data['rule'],1500),conditions=phrase(data['conditions'],1500),
                source_turn=user.id,meaning='alternative-working-hypothesis'),'HYPOTHESIS',(root.id,user.id))
        elif action=='revise':
            integer(data['expected'])
            require(root is not None and root.id==data['expected'] and root.status=='CONFLICTED','exact current conflict required')
            require(not competition.has_rounds(d,root.id) and not m.get('comparison_generation',0),'comparison requires complete contest selection')
            c,cb=active_target(d,world,slot,data['candidate'])
            require(not competition.prior_conflict(d,world,slot,c.id),'candidate has adverse assessment')
            require(c.id!=root.id,'alternative model required')
            a,ab=object(d,data['support'],world,'assessment')
            conflict,cm=object(d,m['conflict'],world,'assessment')
            require(pin(cm)==m['conflict_sha256'] and cm['verdict']=='conflict' and cm['target']==m['original_model'],
                    'original conflict assessment')
            require(ab['slot']==slot and ab['verdict']=='support' and ab['target']==c.id
                    and ab['target_sha256']==pin(cb) and a.id>c.id
                    and ab['source_group']!=cm['source_group'],'new supporting observation group required')
            # The replacement is still a hypothesis, never empirically VERIFIED.
            result=append(d,k,world,'model',dict(slot=slot,rule=cb['rule'],conditions=cb['conditions'],
                meaning='revised-working-hypothesis',candidate=c.id,support=a.id,prior_conflict=root.id,
                source_turn=user.id),'HYPOTHESIS',(root.id,c.id,a.id,user.id),root.id)
        else:
            result=root
        now,nm=current(d,world,slot)
        out=dict(task='dialogue.world-belief',action=action,world=world,slot=slot,scope=mode.scope,
                 user_turn=user.id,record=None if result is None else result.id,
                 assessment=None if event is None else event.id,
                 current_model=None if now is None else now.id,
                 model_status='UNKNOWN' if now is None else now.status,
                 rule=None if nm is None else nm['rule'],conditions=None if nm is None else nm['conditions'],
                 empirically_verified=False,autonomous_revision=False,admission=False,
                 output='No current working hypothesis.' if now is None else
                 'Current '+now.status.lower()+' working hypothesis: '+nm['rule'])
        out.update(extra)
        if extra.get('comparison_status')=='UNRESOLVED':out['output']='Unresolved comparison: '+extra['comparison_reason']+'.'
        reply=d.turn(uid+'-assistant','assistant',out['output']);out['assistant_turn']=reply.id
        mode.learning.record(session,text,out,{})
        d.db.execute('INSERT INTO turns(session,request,response) VALUES(?,?,?)',(session,text,json.dumps(out,ensure_ascii=False,allow_nan=False)))
        return out
