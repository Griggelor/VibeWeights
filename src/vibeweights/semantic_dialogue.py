"""Scoped linguistic fact records on the existing dialogue journal and KnowledgeLedger.

Trusted host annotations and explicit fictional-world adoption only. No
automated parsing, empirical truth claim, general language understanding,
global sharing, or parametric update. Exact typed lookup is a first interface.
"""
import json
import unicodedata
import uuid
from .abi import ContractError
from .environment import identifier
from .knowledge import integer
from .dialogue_learning import DialogueLearning, pin, require

NAMESPACE='semantic-facts-v1'
CONTRACT='dialogue-scoped-language-fact-v1'

def phrase(x,limit):
    require(type(x) is str and 0<len(x)<=limit and not any(unicodedata.category(c).startswith('C') for c in x),'bounded linguistic phrase')
    value=' '.join(unicodedata.normalize('NFC',x).split())
    require(bool(value),'nonempty linguistic phrase')
    return value

def identity(world,subject,relation):
    identifier(world)
    return [world,phrase(subject,160).casefold(),phrase(relation,160).casefold()]

def exact_fact(f):
    require(type(f) is dict and set(f)=={'subject','relation','value'},'exact host fact annotation')
    return dict(subject=phrase(f['subject'],160),relation=phrase(f['relation'],160),value=phrase(f['value'],500))

def head(d,key):
    row=d.db.execute('SELECT id FROM knowledge_heads_v1 WHERE scope=? AND key=?',(d.scope,key)).fetchone()
    return row[0] if row else None

def fkey(d,world,subject,relation):
    return d.prefix+':fact:'+pin(identity(world,subject,relation))[:32]

def values(meta):return tuple(bytes.fromhex(pin(meta)))

def checked(d,rid):
    rec,m=d.object(rid)
    require(m.get('fact_contract')==CONTRACT and rec.values==values({k:v for k,v in m.items() if k not in ('contract','session','record_sha256')}),
            'linguistic record binding')
    return rec,m

def append(d,key,meta,status,parents,expected=None):
    return d._append(key=key,topic=d.prefix+':language-facts',values=values(meta),
                     kind='hypothesis' if status=='HYPOTHESIS' else 'semantic',
                     status=status,expected=expected,parents=parents,metadata=meta)

def candidates(d,world,*,anchored=False):
    # A bounded, explicit local memory candidate view. No values are serialized
    # to the language model. No ranking or global expert routing.
    rows=d.db.execute("SELECT k.id FROM knowledge_v1 k JOIN knowledge_heads_v1 h ON h.id=k.id WHERE k.scope=? AND k.topic=? AND k.status='VERIFIED' ORDER BY k.id LIMIT 65",
                      (d.scope,d.prefix+':language-facts')).fetchall()
    require(len(rows)<=64,'linguistic candidate scan budget')
    out=[]
    for (rid,) in rows:
        rec,meta=checked(d,rid)
        require(meta['type']=='linguistic-adoption','linguistic candidate contract')
        if meta['world']!=world:continue
        try:d.ledger.current_verified(rid,d.access)
        except ContractError as e:
            if str(e)=='current verified knowledge required':continue
            raise
        d._current(rid)
        f=meta['fact']
        item=dict(record=rid,subject=f['subject'],relation=f['relation'])
        if anchored:
            anchor=meta.get('identity_anchor')
            if anchor is None:continue
            from .semantic_dialogue_bridge import literal_anchor
            require(literal_anchor(f['subject'],anchor),'stored identity anchor binding')
            item['anchor']=anchor
        out.append(item)
    require(len(out)<=16,'linguistic candidate list budget')
    return tuple(out)

def run_semantic(mode,text,*,session='default',action,world,fact=None,query=None,proposal_id=None,expected=None,interpret_text=False,revision_bound=False,identity_anchor=None,guarded_match=False,chat_proposal=False):
    """Same application transaction; all input fields are trusted host actions.

    A private owner may recall across their own sessions. Explicit world IDs
    isolate fictional assertions; verified occurrence/adoption != world truth.
    """
    mode.journal.check(session);identifier(world)
    require(session!=NAMESPACE and type(text) is str and 0<len(text.strip())<=4096 and len(text)<=4096,'linguistic dialogue text/session')
    require(action in ('propose','adopt','recall','withdraw'),'linguistic explicit host action')
    require(type(interpret_text) is bool and type(revision_bound) is bool and type(guarded_match) is bool,'linguistic interpretation flags')
    require(type(chat_proposal) is bool and (not chat_proposal or (interpret_text and action=='propose' and expected is None and not revision_bound and identity_anchor is None)), 'chat proposal flags')
    require(not guarded_match or (interpret_text and action=='recall'),'guarded local recall only')
    if identity_anchor is not None:
        require(action=='propose' and not revision_bound and expected is None,'anchor only for initial proposal')
        identity_anchor=phrase(identity_anchor,160)
        require(len(identity_anchor)>=3,'nontrivial explicit entity anchor')
    require(not revision_bound or (interpret_text and action=='propose' and expected is not None),'explicit revision target required')
    if interpret_text:
        require(action in ('propose','recall') and fact is query is proposal_id is None and
                mode.teacher is not None and mode.allow_local_text is True,'explicit local linguistic interpretation permission')
    else:
        require((fact is not None)==(action=='propose') and (query is not None)==(action in ('recall','withdraw')) and
                (proposal_id is not None)==(action=='adopt'),'linguistic action fields')
    if proposal_id is not None:integer(proposal_id)
    if expected is not None:integer(expected)
    require(action!='recall' or expected is None,'read-only linguistic revision')
    if fact is not None:fact=exact_fact(fact)
    if query is not None:
        require(type(query) is dict and set(query)=={'subject','relation'},'typed linguistic query')
        query={k:phrase(v,160) for k,v in query.items()}
    d=DialogueLearning(mode.ledger,mode.access,scope=mode.scope,session=NAMESPACE)
    adapter=None;selected=None;snapshot=();no_match=False;target=None
    if interpret_text:
        from .semantic_dialogue_bridge import interpret
        if action=='recall':snapshot=candidates(d,world,anchored=guarded_match)
        if revision_bound:
            from .semantic_dialogue_bridge import interpret_revision
            rec,meta=checked(d,expected)
            require(rec.status=='VERIFIED' and meta['type']=='linguistic-adoption' and meta['world']==world
                    and head(d,rec.key)==expected,'live matching revision required')
            d._current(expected)
            target=dict(record=expected,subject=meta['fact']['subject'],relation=meta['fact']['relation'])
            identity_anchor=meta.get('identity_anchor')
            value,adapter=interpret_revision(mode.teacher,text,target)
            obj=None if value is None else dict(subject=target['subject'],relation=target['relation'],value=value)
        elif guarded_match:
            from .semantic_dialogue_bridge import interpret_guarded_match
            obj,adapter=interpret_guarded_match(mode.teacher,text,snapshot)
        else:
            obj,adapter=interpret(mode.teacher,text,action,snapshot,chat=True) if chat_proposal else interpret(mode.teacher,text,action,snapshot)
        if chat_proposal and obj is not None:
            # Only the existing terminal grammar's two relation keys and word
            # identities are eligible; unknown model labels fail closed.
            import re
            name=r'[A-Za-zÄÖÜäöüß][\w-]{0,39}'
            relation={'farbe':'Farbe','standort':'Standort'}.get(obj['relation'].casefold())
            words={word.casefold() for word in re.findall(r'[\w-]+',unicodedata.normalize('NFC',text))}
            if (relation is None or not re.fullmatch(name,obj['subject']) or not re.fullmatch(name,obj['value'])
                    or obj['subject'].casefold() not in words or obj['value'].casefold() not in words):
                obj=None
            else:
                obj=dict(subject=obj['subject'],relation=relation,value=obj['value'])
        no_match=obj is None
        if action=='propose':fact=obj
        elif obj is not None:
            selected=obj
            q=next(c for c in snapshot if c['record']==obj)
            query=dict(subject=q['subject'],relation=q['relation'])
    uid=uuid.uuid4().hex
    with d.application_transaction():
        if interpret_text and action=='recall':
            require(candidates(d,world,anchored=guarded_match)==snapshot,'linguistic candidate snapshot changed')
        if revision_bound:
            rec,meta=checked(d,expected)
            require(rec.status=='VERIFIED' and meta['world']==world and head(d,rec.key)==expected
                    and dict(record=expected,subject=meta['fact']['subject'],relation=meta['fact']['relation'])==target,
                    'linguistic revision snapshot changed')
            d._current(expected)
        user=d.turn(uid+'-user','user',text)
        out=dict(task='dialogue.scoped-language-fact',action=action,world=world,scope=mode.scope,
                 user_turn=user.id,record=None,status='UNKNOWN',verified=False,empirically_verified=False,
                 autonomous_extraction=False,output='No current adopted statement in this fictional world.')
        if adapter is not None:
            out.update(adapter=adapter,model_interpreted=True,interpretation_verified=False)
        if no_match:
            out['output']='No unambiguous linguistic interpretation.'
        elif action=='propose':
            key=fkey(d,world,fact['subject'],fact['relation'])
            if chat_proposal:
                expected=head(d,key)
                if expected is not None:
                    old,prior=checked(d,expected)
                    require(prior['world']==world and prior['type'] in ('linguistic-adoption','linguistic-withdrawal'), 'matching chat target')
                    if old.status=='VERIFIED':
                        d._current(expected)
                        out['previous_statement']=prior['fact']
                out['expected']=expected
            require(head(d,key)==expected,'stale linguistic target')
            # Preserve established anchors on every correction path. Never let
            # a new model phrasing silently redirect an anchored identity.
            if expected is not None:
                old,prior=checked(d,expected)
                prior_anchor=prior.get('identity_anchor')
                if prior_anchor is not None:
                    require(identity_anchor is None or identity_anchor==prior_anchor,'immutable identity anchor')
                    identity_anchor=prior_anchor
            if identity_anchor is not None:
                from .semantic_dialogue_bridge import literal_anchor
                require(literal_anchor(fact['subject'],identity_anchor),'anchor missing in proposed subject')
                if expected is None:require(literal_anchor(text,identity_anchor),'anchor missing in source utterance')
            meta=dict(fact_contract=CONTRACT,type='linguistic-proposal',world=world,fact=fact,
                      target_key=key,expected=expected,source_session=session,source_turn=user.id,
                      meaning='unverified-model-proposal' if adapter is not None else 'unverified-host-annotation')
            if adapter is not None:meta['adapter']=adapter
            if revision_bound:meta['revision_bound']=expected
            if identity_anchor is not None:meta['identity_anchor']=identity_anchor
            r=append(d,d.prefix+':proposal:'+uid,meta,'HYPOTHESIS',(user.id,))
            out.update(record=r.id,status='HYPOTHESIS',statement=fact,output='Proposed statement; not adopted or independently verified.')
        elif action=='adopt':
            h,p=checked(d,proposal_id)
            require(h.status=='HYPOTHESIS' and p['type']=='linguistic-proposal' and p['world']==world and head(d,h.key)==h.id,
                    'current matching linguistic hypothesis required')
            require(p['expected']==expected and head(d,p['target_key'])==expected,'stale linguistic adoption')
            require(h.parents==(p['source_turn'],) and user.id not in h.parents,'separate adoption turn')
            for rid in h.parents:d._current(rid)
            if expected is not None:
                old,m=checked(d,expected)
                require(old.key==p['target_key'] and m['world']==world and m['type'] in ('linguistic-adoption','linguistic-withdrawal'),
                        'matching previous linguistic revision')
            meta=dict(fact_contract=CONTRACT,type='linguistic-adoption',world=world,fact=p['fact'],
                      source_session=p['source_session'],source_turn=p['source_turn'],
                      adoption_session=session,adoption_turn=user.id,proposal=h.id,proposal_sha256=pin(p),
                      meaning='explicitly-adopted-fictional-world-assumption')
            if 'identity_anchor' in p:meta['identity_anchor']=p['identity_anchor']
            r=append(d,p['target_key'],meta,'VERIFIED',(p['source_turn'],user.id),expected)
            out.update(record=r.id,status='SCOPED_ASSUMPTION',statement=p['fact'],output='Adopted in this fictional world: '+statement(p['fact']))
        else:
            key=fkey(d,world,query['subject'],query['relation']);rid=head(d,key)
            if selected is not None:require(rid==selected,'selected linguistic revision changed')
            if action=='withdraw':
                require(rid is not None and rid==expected,'exact current linguistic revision required')
                old,m=checked(d,rid)
                require(old.status=='VERIFIED' and m['type']=='linguistic-adoption','live adopted linguistic statement required')
                meta=dict(fact_contract=CONTRACT,type='linguistic-withdrawal',world=world,fact=m['fact'],
                          withdrawal_session=session,withdrawal_turn=user.id,meaning='withdrawn-fictional-world-assumption')
                if 'identity_anchor' in m:meta['identity_anchor']=m['identity_anchor']
                r=append(d,key,meta,'INVALIDATED',(user.id,),expected)
                out.update(record=r.id,status='WITHDRAWN',output='Statement withdrawn from this fictional world.')
            elif rid is not None:
                r,m=checked(d,rid)
                if r.status=='VERIFIED':
                    try:d.ledger.current_verified(rid,d.access)
                    except ContractError as e:
                        if str(e)!='current verified knowledge required':raise
                    else:
                        d._current(rid)
                        require(m['type']=='linguistic-adoption' and m['world']==world and
                                r.parents==(m['source_turn'],m['adoption_turn']),'linguistic adopted lineage')
                        h,p=checked(d,m['proposal'])
                        require(h.status=='HYPOTHESIS' and p['type']=='linguistic-proposal' and pin(p)==m['proposal_sha256']
                                and p['fact']==m['fact'] and p['source_turn']==m['source_turn'] and p['target_key']==key
                                and p.get('identity_anchor')==m.get('identity_anchor'),
                                'linguistic exact adoption receipt')
                        out.update(record=r.id,status='SCOPED_ASSUMPTION',statement=m['fact'],
                                   output='In this fictional world: '+statement(m['fact']))
        if adapter is not None and out['status']=='SCOPED_ASSUMPTION':out['output']='Unverified model interpretation of the question. '+out['output']
        reply=d.turn(uid+'-assistant','assistant',out['output']);out['assistant_turn']=reply.id
        mode.learning.record(session,text,out,{})
        d.db.execute('INSERT INTO turns(session,request,response) VALUES(?,?,?)',(session,text,json.dumps(out,ensure_ascii=False,allow_nan=False)))
        return out

def statement(f):return f['subject']+' '+f['relation']+' '+f['value']+'.'

