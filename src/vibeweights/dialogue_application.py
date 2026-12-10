"""Explicit dialogue mode of the regular Application, same session journal.

Only a host-configured local teacher sees selected current-turn text. All
formal assumptions require explicit adoption of an exact hypothesis. No
semantic task router, no hidden proof computation in text extraction.
"""
import json
import uuid
from .abi import ContractError
from .bootstrap import BootstrapExpert
from .knowledge import KnowledgeLedger, Access, integer
from .context import Op
from .knowledge_experience import ExperienceEvent
from .dialogue_learning import DialogueLearning, extract_relation, pair, verbalize_recall, require


class DialogueMode:
    def __init__(self,journal,learning,*,owner,teacher=None,allow_local_text=False):
        require(type(allow_local_text) is bool and (teacher is None or type(teacher) is BootstrapExpert),'dialogue host configuration')
        require(not allow_local_text or teacher is not None,'dialogue explicit teacher required')
        self.journal,self.learning=journal,learning
        self.access=Access(owner); self.scope='private:'+owner
        self.teacher,self.allow_local_text=teacher,allow_local_text
        self.ledger=KnowledgeLedger.on_connection(journal.db)
        with journal.db:
            journal.db.execute('BEGIN IMMEDIATE')
            journal.db.execute('CREATE TABLE IF NOT EXISTS dialogue_application_owner_v1(id INTEGER PRIMARY KEY CHECK(id=1),owner TEXT NOT NULL)')
            journal.db.execute('INSERT OR IGNORE INTO dialogue_application_owner_v1 VALUES(1,?)',(owner,))
            require(journal.db.execute('SELECT owner FROM dialogue_application_owner_v1').fetchall()==[(owner,)],'dialogue journal owner mismatch')

    def _record_memory_experience(self, uid, result):
        """Attribute successful actual READs, not SEARCH hits or model guesses.

        Called inside the same application transaction. A formal derivation
        may load irrelevant premises, so derivation credits only its checked
        actual witness. Recall credits only the exact retrieved conclusion.
        Neither retrieval nor use establishes truth/causality.
        """
        environment = result.get('environment')
        if environment is None:
            return
        loaded = set()
        for expert, op, record, _hits, records in environment['memory_trace']:
            if op == int(Op.READ):
                require(expert == self.access.expert and record in records,
                        'dialogue actual memory read attribution')
                loaded.add(record)
        for rid in sorted(loaded):
            rec = self.ledger.current_verified(rid,self.access)
            require(rec.scope == self.scope,'dialogue experience scope')
            self.ledger.experience._append_locked(self.access,ExperienceEvent(
                uid+':retrieved:'+str(rid),rid,uid,self.access.expert,
                'dialogue-formal-reference-v1','retrieved','dialogue.formal-precedence'))
        exposed=set(); previous_step=0
        for view in environment['memory_forward_views']:
            step=view['step']
            require(view['expert']==self.access.expert and type(step) is int
                    and previous_step<step<=environment['steps'] and set(view['records'])<=loaded,
                    'dialogue actual invocation view binding')
            previous_step=step; exposed.update(view['records'])
        for rid in sorted(exposed):
            self.ledger.experience._append_locked(self.access,ExperienceEvent(
                uid+':opportunity:'+str(rid),rid,uid,self.access.expert,
                'dialogue-formal-reference-v1','opportunity','dialogue.formal-precedence'))
        used=()
        if result['verified'] and result['action'] in ('derive','recall'):
            require(environment['status']=='OK' and not environment['faults'],
                    'dialogue used record must have actual successful read')
            if result['action']=='recall':
                used=(result['record'],)
            else:
                require(result.get('witness_contract')=='ordered-read-path-v1',
                        'dialogue successful derivation requires checked witness')
                used=tuple(result['witness'])
                require(used and len(set(used))==len(used), 'dialogue used witness shape')
            require(set(used)<=exposed and any(set(used)<=set(v['records']) for v in environment['memory_forward_views']),
                    'dialogue used records require actual invocation view')
        for rid in used:
            self.ledger.experience._append_locked(self.access,ExperienceEvent(
                uid+':used:'+str(rid),rid,uid,self.access.expert,
                'dialogue-formal-reference-v1','used','dialogue.formal-precedence'))

    def run(self,text,*,session='default',action='propose',slot=None,proposal_id=None,expected=None,query=None):
        self.journal.check(session)
        require(type(text) is str and 0<len(text.strip())<=4096 and len(text)<=4096,'dialogue application text bounds')
        require(action in ('propose','adopt','derive','recall'),'dialogue explicit action required')
        if action in ('propose','adopt'):
            from .environment import identifier
            identifier(slot)
        else: require(slot is None and proposal_id is None,'dialogue unexpected action fields')
        if action=='adopt':integer(proposal_id)
        else:require(proposal_id is None,'dialogue unexpected proposal')
        if expected is not None:integer(expected)
        require(action!='recall' or expected is None,'dialogue recall cannot revise')
        require(action in ('derive','recall') or query is None,'dialogue unexpected query')
        d=DialogueLearning(self.ledger,self.access,scope=self.scope,session=session)
        uid=uuid.uuid4().hex; extracted=provenance=None
        # No DB write transaction while awaiting the model. Only current text is sent.
        if action=='propose' or (action in ('derive','recall') and query is None):
            require(self.teacher is not None and self.allow_local_text,'dialogue local teacher not authorized; use typed query or configure local teacher')
            extracted,provenance=extract_relation(self.teacher,[{'actor':'user','text':text}],purpose='premise' if action=='propose' else 'query')
        elif query is not None:
            require(type(query) in (tuple,list) and len(query)==2,'dialogue typed query required')
            extracted=pair(*query)
        with d.application_transaction():
            user=d.turn(uid+'-user','user',text)
            result={'task':'dialogue.formal-precedence','action':action,'verified':False,'status':'UNKNOWN','output':'Keine eindeutige Beziehung extrahiert.',
                    'record':None,'user_turn':user.id,'scope':self.scope,'adapter':provenance,'query':list(extracted) if extracted else None}
            if action=='propose' and extracted is not None:
                h=d.record_teacher_hypothesis(slot,extracted,provenance,turns=(user.id,),expected=expected)
                result.update(status='HYPOTHESIS',record=h.id,output=f'Unbestätigte Interpretation: {extracted[0]} vor {extracted[1]}. Explizite Übernahme erforderlich.')
            elif action=='adopt':
                r=d.adopt_hypothesis(slot,proposal_id,user.id,expected=expected)
                result.update(status='ASSUMPTION',record=r.id,query=list(r.values),output=f'Als formale Annahme übernommen: {r.values[0]} vor {r.values[1]}.')
            elif action=='derive' and extracted is not None:
                proof=d.derive(uid+'-proof',*extracted,expected=expected)
                rid=proof['record'];result.update(record=rid,environment=proof['environment'])
                if rid is not None:
                    result.update(witness_contract=proof['witness_contract'],witness=proof['witness'])
                    result.update(status='VERIFIED_CONDITIONAL',verified=True,output=verbalize_recall({'status':'VERIFIED_CONDITIONAL','record':rid,'values':list(extracted)}))
                else:result['output']='Unter den aktuellen formalen Annahmen nicht ableitbar.'
            elif action=='recall' and extracted is not None:
                ans=d.recall(*extracted);result.update(status=ans['status'],verified=ans['record'] is not None,record=ans['record'],environment=ans['environment'],output=verbalize_recall(ans))
            self._record_memory_experience(uid,result)
            # Verification is conditional on the selected numeric query, not on
            # correctness of the teacher's language interpretation.
            result['conditional_verified']=result['verified']
            result['interpretation_verified']=False if provenance is not None else None
            if provenance is not None and action in ('derive','recall') and extracted is not None:
                result['verified']=False
                result['output']=f'Modellinterpretation der Frage: {extracted[0]} vor {extracted[1]}. '+result['output']
            answer=d.turn(uid+'-assistant','assistant',result['output']); result['assistant_turn']=answer.id
            self.learning.record(session,text,result,{})
            self.journal.db.execute('INSERT INTO turns(session,request,response) VALUES(?,?,?)',(session,text,json.dumps(result,ensure_ascii=False,allow_nan=False)))
        return result
