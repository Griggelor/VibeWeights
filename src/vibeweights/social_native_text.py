"""Experimental native-language contributions inside SocialPopulation.

Local activation and invitation heads are the existing social mechanism.
The diagnostic verifier observes actual text sets; it cannot assign owners,
generate a replacement answer, or supply inputs to the native experts.
No live answer release, automatic semantic truth or production admission.
"""
import math
import re
from .abi import ContractError
from .environment import identifier
from .dialogue_learning import require,pin
from .coalition import Op

POLICY='native-text-social-v1'
MAX_MEMBERS=4
MAX_TEXT=8192
MAX_TOKENS=256
MAX_PROMPT_TOKENS=1024
MAX_FORWARD=16

def valid_sha(v):return type(v) is str and re.fullmatch('[a-f0-9]{64}',v) is not None

class TextPeer:
    """Explicit experimental interface. Fixtures are not native proof."""
    output_width=1  # legacy schema placeholder, not a numeric contribution
    def contribute(self,payload):
        raise ContractError('text peer requires native text policy')
    def assert_live(self):
        raise NotImplementedError
    def propose_text(self,question,limit):
        raise NotImplementedError
    def refine_text(self,question,own,peers,limit):
        raise NotImplementedError
    def authorize_diagnostic_publication(self,question):
        """Default deny: only explicitly consented synthetic control peers opt in."""
        return False
    def request_text(self,question,own,limit):
        raise NotImplementedError
    def answer_request(self,question,request,limit):
        raise NotImplementedError
    def resolve_text(self,question,own,request,answer,limit):
        raise NotImplementedError

def validate_population(pop):
    from .social_head_replay import POLICY as REPLAY,STRATIFIED_POLICY
    require(pop.credit_policy==POLICY and pop.output_width==1 and len(pop.cores)<=MAX_MEMBERS
            and pop.head_policy in ('online-sgd-v1',REPLAY,STRATIFIED_POLICY) and pop.experimental_policy is None
            and pop.reference_abi is None and pop.self_credit_policy=='magnitude-v1'
            and all(isinstance(c,TextPeer) for c in pop.cores.values())
            and pop.impulse_source_sha256 is not None,'experimental text population contract')

def question(value):
    require(type(value) is str and 0<len(value.strip())<=MAX_TEXT and len(value)<=MAX_TEXT
            and len(value.encode('utf-8'))<=4*MAX_TEXT,'bounded natural language question')
    return value

def normalize_budget(b):
    required={'max_members','max_native_calls','max_output_tokens','max_total_output_tokens'}
    require(type(b) is dict and required<=set(b)<=required|{'exchange_rounds','causal_social_credit','local_communication','local_reception','semantic_feedback','joint_social','publication_shot','adaptive_depth','individual_reception_credit','stratified_publication','resolved_semantic_learning','resolved_public_semantic_learning','consented_publication_control','joint_stratified_publication','joint_canonical_publication'}
            and all(type(v) is int for v in b.values())
            and 1<=b['max_members']<=MAX_MEMBERS and 1<=b['max_native_calls']<=MAX_FORWARD
            and 1<=b['max_output_tokens']<=MAX_TOKENS
            and 1<=b['max_total_output_tokens']<=MAX_FORWARD*MAX_TOKENS
            and ('causal_social_credit' not in b or b['causal_social_credit']==1)
            and ('local_communication' not in b or (b['local_communication']==1 and b.get('causal_social_credit')==1
                 and ('exchange_rounds' not in b or b.get('joint_social')==1)))
            and ('local_reception' not in b or (b['local_reception']==1 and b.get('causal_social_credit')==1
                 and b.get('exchange_rounds')==1 and b['max_members']<=2
                 and ('local_communication' not in b or b.get('joint_social')==1)))
            and ('stratified_publication' not in b or (b['stratified_publication']==1
                 and b.get('local_communication')==1 and b['max_members']<=2
                 and not any(k in b for k in ('joint_social','exchange_rounds','semantic_feedback','adaptive_depth'))))
            and ('individual_reception_credit' not in b or (b['individual_reception_credit']==1
                 and b.get('local_reception')==1 and 'adaptive_depth' not in b))
            and ('joint_social' not in b or (b['joint_social']==1 and b.get('local_communication')==1
                 and b.get('local_reception')==1))
            and ('adaptive_depth' not in b or (b['adaptive_depth'] in (1,2) and b.get('joint_social')==1
                 and 'publication_shot' not in b))
            and ('publication_shot' not in b or (b['publication_shot']==1 and b.get('joint_social')==1))
            and ('resolved_semantic_learning' not in b or (b['resolved_semantic_learning']==1
                 and b.get('semantic_feedback')==1 and b.get('individual_reception_credit')==1
                 and not any(k in b for k in ('joint_social','adaptive_depth','local_communication'))))
            and ('resolved_public_semantic_learning' not in b or (b['resolved_public_semantic_learning']==1
                 and b.get('joint_social')==1 and b.get('semantic_feedback')==1
                 and b.get('individual_reception_credit')==1 and 'adaptive_depth' not in b
                 and 'resolved_semantic_learning' not in b))
            and ('joint_stratified_publication' not in b or (b['joint_stratified_publication']==1
                 and b.get('resolved_public_semantic_learning')==1 and b['max_members']==2
                 and not any(k in b for k in ('consented_publication_control','adaptive_depth','stratified_publication','joint_canonical_publication'))))
            and ('joint_canonical_publication' not in b or (b['joint_canonical_publication']==1
                 and b.get('resolved_public_semantic_learning')==1 and b['max_members']==2
                 and not any(k in b for k in ('consented_publication_control','adaptive_depth','stratified_publication','joint_stratified_publication'))))
            and ('consented_publication_control' not in b or (b['consented_publication_control']==1
                 and b.get('resolved_public_semantic_learning')==1 and b['max_members']==2
                 and 'publication_shot' not in b))
            and ('semantic_feedback' not in b or (b['semantic_feedback']==1 and b.get('local_reception')==1))
            and ('exchange_rounds' not in b or (b['exchange_rounds']==1 and b['max_members']<=3)
                 or (b['exchange_rounds']==2 and b['max_members']<=2)),
            'explicit native text budget')
    return dict(b)

def validate_reply(value,limit):
    require(type(value) is dict and set(value)=={'text','tokens','terminated','prefix_sha256','prefix_tokens'}
            and type(value['text']) is str and len(value['text'])<=MAX_TEXT
            and type(value['tokens']) is list and 0<len(value['tokens'])<=limit
            and all(type(t) is int and 0<=t<2**31 for t in value['tokens'])
            and type(value['terminated']) is bool and valid_sha(value['prefix_sha256'])
            and type(value['prefix_tokens']) is int and 0<value['prefix_tokens']<=MAX_PROMPT_TOKENS,
            'exact bounded native text receipt')
    return value

def execute(pop,session,episode,x,z,payload,oracle,oracle_id,spec_sha,eligible,members,initial,scores,events,
            shot_ids,exploration_members,learn,budget,chain,*,selection_intervention=None,selection_exclusions=None):
    """Reuse the already decided local membership, existing head updates and journal.

    Independent mode reuses exact subsets of actual responses. Optional
    exchange mode recomputes peer-conditioned responses for each intervention.
    The verifier receives sorted TEXT only (no owner IDs, no competence labels).
    A full group can be evaluated but no answer is automatically released.
    """
    import json
    from .qwen3_fragments import _hash
    from .social_serial import credit
    require(pop.db.in_transaction,'existing social transaction required')
    validate_population(pop);question(payload);budget=normalize_budget(budget)
    from .social_canonical_publication import profile
    canonical=bool(budget.get('joint_canonical_publication'))
    if canonical:
        from .social_native_communication import install as install_communication
        install_communication(pop.db)
    profile(pop.db,session,canonical,create=True)
    semantic=None
    if budget.get('semantic_feedback'):
        from .social_semantic_feedback import Feedback
        semantic=Feedback(oracle,oracle_id)
    group=sorted(members);limit=budget['max_output_tokens'];exchange=budget.get('exchange_rounds',0)
    from .social_native_exchange import plan,refine
    groups,planned=plan(group,exchange)
    reception_mode=bool(budget.get('local_reception'))
    if reception_mode and len(group)==2:planned=6
    joint=bool(budget.get('joint_social'))
    if joint and len(group)==1:planned=2
    depth=budget.get('adaptive_depth',0)
    if depth:planned+=depth*(4 if len(group)==2 else len(group))
    preflight=planned
    require(len(group)<=budget['max_members'] and planned<=budget['max_native_calls']
            and planned*limit<=budget['max_total_output_tokens'],'native text aggregate budget exceeded')
    control=bool(budget.get('consented_publication_control'))
    if control:
        require(not learn and len(group)==2 and group==sorted(eligible)==initial
            and not shot_ids and not exploration_members and selection_intervention is None
            and selection_exclusions is None and all(pop.cores[k].authorize_diagnostic_publication(payload) is True for k in group),
            'frozen two-owner publication control requires explicit consent from every owner')
    if exchange==1:
        require(all(type(pop.cores[k]).refine_text is not TextPeer.refine_text for k in group),
                'peer-conditioned native capability required')
    if exchange==2 and len(group)==2:
        require(all(all(getattr(type(pop.cores[k]),n) is not getattr(TextPeer,n)
                    for n in ('request_text','answer_request','resolve_text')) for k in group),
                'directed native question capability required')
    for owner in group:pop.cores[owner].assert_live()
    contributions={}
    for owner in group:
        core=pop.cores[owner]
        contributions[owner]=validate_reply(core.propose_text(payload,limit),limit)
        core.assert_live()
        events.append(dict(kind=(Op.PROBE if owner in exploration_members else Op.PROPOSE).name,owner=owner,peer=None))
    # Freeze all actual generations before calling the external verifier.
    # The verifier never influences a subsequent subgroup response.
    initial_responses=contributions
    reception=None
    public=group
    if joint:
        from . import social_native_communication as comm
        from . import social_native_reception as reception_module
        from .social_native_joint import prepare_exchange
        decisions,local=comm.decide(pop.db,session,z,initial_responses,canonical=bool(budget.get('joint_canonical_publication')))
        public, responses,exchange_receipt,usage,reception=prepare_exchange(pop,session,episode,z,payload,group,
            initial_responses,limit,decisions,explore=learn and bool(budget.get('publication_shot')),control=control)
        planned=len(group)+(4 if len(public)==2 else len(public))
    elif reception_mode:
        from . import social_native_reception as reception_module
        responses,exchange_receipt,usage,reception=reception_module.refine(pop,session,z,payload,group,groups,initial_responses,limit)
    elif exchange==2:
        from .social_native_questions import directed
        responses,exchange_receipt,usage=directed(pop,payload,group,groups,initial_responses,limit)
    else:
        responses,exchange_receipt,usage=refine(pop,payload,group,groups,initial_responses,limit,exchange)
    first_public=responses[tuple(public)]
    depth_state=None
    if depth:
        from . import social_native_depth as adaptive
        responses,depth_state=adaptive.run(pop,session,z,payload,public,responses,limit,depth,usage)
        planned+=depth_state['additional_calls']
    actual_public=responses[tuple(public)]
    contributions={**initial_responses,**actual_public} if joint else actual_public
    require(planned<=preflight and usage['native_calls']==planned and usage['output_tokens']<=budget['max_total_output_tokens'],
            'exact native text execution budget')
    if exchange:
        for owner in public:
            if joint or len(group)>1:events.append(dict(kind=Op.LOOP.name,owner=owner,peer=None))
    if depth:
        for step in depth_state['actual']['rounds']:
            for owner,d in step['decisions'].items():
                if d['continue']:events.append(dict(kind=Op.LOOP.name,owner=owner,peer=None))
    communication=None
    if budget.get('local_communication') and not joint:
        from . import social_native_communication as comm
        decisions,local=comm.decide(pop.db,session,z,contributions)
    calls={}
    def evaluate(active):
        if semantic is not None:return semantic.evaluate(active)
        values=tuple(sorted(v['text'] for v in active.values()))
        ok,u=oracle(values)
        require(type(ok) is bool and type(u) in (float,int) and math.isfinite(u) and -1<=u<=1,
                'independent text oracle contract')
        require(bool(active) or not ok,'empty text group cannot be verified')
        return {'verified':bool(ok and all(v['terminated'] and v['text'].strip() for v in active.values())),
                'utility':float(u)}
    def assessment(owners):
        key=tuple(sorted(owners))
        if key in calls:return calls[key]
        # Include duplicates: the evaluator may detect contradictory or
        # redundant proposals. No central best-answer selection.
        active={k:initial_responses[k] for k in key} if budget.get('local_communication') and not joint else responses[key]
        result=evaluate(active)
        calls[key]=result
        return result
    full=assessment(public);empty=assessment(())
    without={k:assessment([p for p in public if p!=k]) for k in public}
    solo={k:assessment([k]) for k in public}
    marginal,participation,independent=credit(full,without,empty,solo)
    changes=[]
    maturation=None
    if budget.get('causal_social_credit'):
        from .social_native_maturation import targets
        maturation=targets(full,without,empty,solo)
    published_full=full
    published=public
    if budget.get('local_communication') and not joint:
        published_full,communication=comm.learn(pop.db,session,episode,local,decisions,assessment,empty,solo,enabled=learn,
            stratified=bool(budget.get('stratified_publication')))
        published=communication['published']
        communication['all_proposals_assessment']=full
        communication['all_proposals_maturation']=maturation
        # A privately withheld proposal is not an observed public disturbance.
        # Only actual published owners receive activation/invitation updates;
        # the distinct communication head learns from the private toggle.
        maturation=targets(published_full,{k:assessment([p for p in published if p!=k]) for k in published},
                           empty,{k:solo[k] for k in published})
    reception_receipt=None
    extra_oracle_calls=0
    if semantic is not None:
        # Independent semantic annotations of actual initial and reconsidered
        # texts; diagnostics only, no additional native generation or inputs.
        semantic.observe_opportunities(initial_responses,exchange_receipt)
    learning_resolution=None
    public_learning_resolution=None
    effective_learn=learn
    if budget.get('resolved_semantic_learning'):
        learning_resolution=semantic.learning_resolution(initial_responses,exchange_receipt)
        effective_learn=learn and learning_resolution['all_responses_classified']
    if budget.get('resolved_public_semantic_learning'):
        public_learning_resolution=semantic.public_learning_resolution(exchange_receipt)
        effective_learn=learn and bool(public) and public_learning_resolution['all_public_responses_classified']
    if reception_mode:
        reception_receipt,extra_oracle_calls=reception_module.learn(pop.db,session,episode,reception,
                first_public,evaluate,enabled=effective_learn and not depth,
                individual_credit=bool(budget.get('individual_reception_credit')))
    if joint:
        from .social_native_joint import learn_publication
        communication=learn_publication(pop.db,session,episode,local,decisions,maturation,reception_receipt,
            enabled=effective_learn and not depth,individual_credit=bool(budget.get('individual_reception_credit')),
            stratified=bool(budget.get('joint_stratified_publication')),canonical=bool(budget.get('joint_canonical_publication')))
    depth_receipt=None
    if depth:
        depth_receipt,depth_calls=adaptive.learn(pop.db,session,episode,depth_state,evaluate,enabled=learn)
        extra_oracle_calls+=depth_calls
    if effective_learn and not depth:
        for k in published:
            # Positive solo competence needs verified contribution; a
            # nonverified partial answer cannot activate a new expert.
            v=solo[k];delta=v['utility']-empty['utility']
            reward=max(-1.,min(1.,delta)) if v['verified'] else min(0.,max(-1.,delta))
            if exchange and participation[k]>0:
                # A useful complement need not solve the whole task alone.
                # Only a verified full result lost in a recomputed removal
                # intervention with positive utility difference grants this.
                reward=max(reward,marginal[k])
            if maturation is not None:reward=maturation['activation'][k]['target']
            changes.append(pop._update(session,episode,k,'',x,reward,.15))
        for owner in published:
            for peer in published:
                if owner==peer:continue
                if maturation is not None:
                    target=maturation['invitations'][owner].get(peer)
                    if target is not None:changes.append(pop._update(session,episode,owner,peer,x,target,.2))
                    continue
                if participation[owner]>0 and participation[peer]>0:
                    changes.append(pop._update(session,episode,owner,peer,x,1.,.2))
                elif participation[peer]<0:
                    changes.append(pop._update(session,episode,owner,peer,x,-1.,.2))
    receipt=dict(contract='social-episodes-v1',session=session,episode=episode,spec_sha256=spec_sha,
                 oracle_id=oracle_id,impulse=list(z),payload=payload,scores=scores,self_activated=initial,
                 shot_ids=shot_ids,members=group,events=events,contributions=contributions,
                 candidate=sorted(contributions[k]['text'] for k in published),verified=published_full['verified'],
                 released=None,utility=published_full['utility'],without=without,marginal=marginal,updates=changes,
                 core_calls=usage['native_calls'],oracle_calls=semantic.calls if semantic is not None else len(calls)+extra_oracle_calls,
                 native_text=dict(contract=POLICY,budget=budget,empty=empty,solo=solo,participation=participation,
                    independent=independent,actual_output_tokens=usage['output_tokens'],
                    release_authorized=False,semantic_truth_proven=False))
    if reception_receipt is not None:receipt['native_text']['reception']=reception_receipt
    if depth_receipt is not None:receipt['native_text']['adaptive_depth']=depth_receipt
    if semantic is not None:receipt['native_text']['semantic_feedback']=semantic.receipt(
        individual_credit=bool(budget.get('individual_reception_credit')))
    if learning_resolution is not None:
        receipt['native_text']['learning_resolution']={**learning_resolution,
            'requested_learning':learn,'effective_learning':effective_learn}
    if public_learning_resolution is not None:
        receipt['native_text']['public_learning_resolution']={**public_learning_resolution,
            'requested_learning':learn,'effective_learning':effective_learn}
    if communication is not None:receipt['native_text']['communication']=communication
    if joint:receipt['native_text']['joint_social']=dict(contract='native-joint-social-v1',
        preflight_native_calls=preflight,actual_planned_calls=planned,private_proposals_never_peer_inputs=True,
        independent_local_heads=True,release_authorized=False)
    if maturation is not None:
        receipt['native_text'].update(social_maturation=maturation,actual_prefix_tokens=usage['prefix_tokens'],
                                      planned_native_calls=planned)
    if exchange:
        receipt['native_text'].update(exchange=exchange_receipt,actual_prefix_tokens=usage['prefix_tokens'],
                                      planned_native_calls=planned)
    if len(chain)>1:receipt['population_sha256']=chain[-1][1]
    if selection_intervention is not None:receipt['selection_intervention']=list(selection_intervention)
    if selection_exclusions is not None:receipt['selection_exclusions']=list(selection_exclusions)
    pop.db.execute('INSERT INTO social_episodes_v1 VALUES(?,?,?,?,?)',
        (session,episode,spec_sha,json.dumps(receipt,sort_keys=True,separators=(',',':')),_hash(receipt)))
    return receipt
