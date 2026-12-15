"""Structured independent semantic feedback for actual reception episodes.

The verifier sees sorted raw response text only, never owner IDs or preferred
assignments. The host supplies the semantic/evidence judgments after all
native calls. These are provenance-bound attestations, not a proof of truth.
Only existing causal receiver targets affect heads; semantic gaps are
recorded without fabricating a causal reward or injecting a corrected answer.
"""
import math,re
from .dialogue_learning import pin,require

CONTRACT='native-semantic-feedback-v1'
def sha(v):return type(v) is str and re.fullmatch('[0-9a-f]{64}',v) is not None
def bounded(v,n):return type(v) is str and 0<len(v.strip())<=n and len(v)<=n

def validate(record,texts,verifier):
    require(type(record) is dict and set(record)=={'contract','verifier_sha256','verified','utility',
            'judgments','group_rationale'} and record['contract']==CONTRACT and record['verifier_sha256']==verifier
            and type(record['verified']) is bool and type(record['utility']) in (int,float)
            and math.isfinite(record['utility']) and -1<=record['utility']<=1
            and bounded(record['group_rationale'],4096),'structured semantic feedback')
    require(type(record['judgments']) is list and len(record['judgments'])==len(texts)
            and (bool(texts) or not record['verified']),'semantic feedback exact response cardinality')
    for judgment,text in zip(record['judgments'],texts,strict=True):
        require(type(judgment) is dict and set(judgment)=={'response_sha256','claims'}
                and judgment['response_sha256']==pin(text) and type(judgment['claims']) is list
                and len(judgment['claims'])<=32,'semantic feedback exact response binding')
        seen=set()
        for claim in judgment['claims']:
            require(type(claim) is dict and set(claim)=={'proposition_id','claim','status','role','evidence_sha256'}
                    and bounded(claim['proposition_id'],128) and bounded(claim['claim'],1024)
                    and claim['status'] in ('supported','contradicted','underdetermined')
                    and claim['role'] in ('decisive','supporting','irrelevant','unresolved')
                    and type(claim['evidence_sha256']) is list and len(claim['evidence_sha256'])<=8
                    and all(sha(v) for v in claim['evidence_sha256'])
                    and len(set(claim['evidence_sha256']))==len(claim['evidence_sha256'])
                    and (claim['status']=='underdetermined' or bool(claim['evidence_sha256']))
                    and claim['proposition_id'] not in seen,'bounded evidence-bearing semantic proposition')
            seen.add(claim['proposition_id'])
    return record

class Feedback:
    def __init__(self,oracle,oracle_id):
        require(type(oracle_id) is str and oracle_id.startswith('semantic-') and sha(oracle_id[9:]),
                'semantic feedback requires exact verifier identifier')
        self.verifier=oracle_id[9:];self.oracle=oracle;self.cache={};self.evaluations=[];self.opportunities={}
        self.calls=0

    def evaluate(self,active):
        texts=tuple(sorted(v['text'] for v in active.values()))
        if texts not in self.cache:
            # Copy the validated data via canonical JSON to prevent later
            # mutation of a verifier-owned object changing history.
            import json
            raw=validate(self.oracle(texts),texts,self.verifier)
            raw=json.loads(json.dumps(raw,allow_nan=False))
            self.cache[texts]=raw;self.calls+=1
        raw=self.cache[texts]
        result=dict(verified=bool(raw['verified'] and all(v['terminated'] and v['text'].strip() for v in active.values())),
                    utility=float(raw['utility']))
        self.evaluations.append(dict(response_receipt_sha256={k:pin(v) for k,v in sorted(active.items())},
            feedback_sha256=pin(raw),assessment=result))
        return result

    def decisive(self,owner,response):
        self.evaluate({owner:response})
        raw=self.cache[(response['text'],)]
        if not response['terminated']:return set()
        return {c['proposition_id'] for c in raw['judgments'][0]['claims']
                if c['status']=='supported' and c['role']=='decisive'}

    def observe_opportunities(self,initial,exchange):
        decisions=exchange['decisions'];variants=exchange['variants']
        for owner,d in sorted(decisions.items()):
            peer=d['peer']
            available=self.decisive(peer,initial[peer])
            own=self.decisive(owner,initial[owner])
            without=self.decisive(owner,variants[owner]['without'])
            with_peer=self.decisive(owner,variants[owner]['with'])
            selected=with_peer if d['receive'] else without
            self.opportunities[owner]=dict(peer=peer,peer_initial_decisive=sorted(available),
                already_in_own_initial=sorted(available&own),
                absent_from_selected_response=sorted(available-selected),
                appears_only_in_peer_conditioned=sorted((available&with_peer)-without),
                still_absent_with_peer=sorted(available-with_peer),
                proposition_alignment_host_attested=True,causal_reward_inferred=False)

    def learning_resolution(self,initial,exchange):
        """Conservative opt-in experimental classification coverage check.
        All real initial/variant responses already annotated (or singleton
        annotations cached by observe_opportunities). This is not a truth
        check; explicit supported/contradicted/underdetermined claims may
        all be classified, but unresolved roles or no claims cannot teach.
        """
        unresolved=[]
        responses=[(owner,'initial',v) for owner,v in sorted(initial.items())]
        responses.extend((owner,arm,v) for owner,variants in sorted(exchange['variants'].items())
            for arm,v in sorted(variants.items()))
        for owner,arm,v in responses:
            self.evaluate({owner:v})
            raw=self.cache[(v['text'],)]
            claims=raw['judgments'][0]['claims']
            reasons=[]
            if not v['terminated'] or not v['text'].strip():reasons.append('incomplete_response')
            if not claims:reasons.append('no_classification')
            if any(c['role']=='unresolved' for c in claims):reasons.append('unresolved_classification')
            if reasons:unresolved.append(dict(owner=owner,variant=arm,response_sha256=pin(v),reasons=reasons))
        return dict(contract='semantic-classification-coverage-v1',all_responses_classified=not unresolved,
            response_count=len(responses),unresolved=unresolved,truth_independently_proven=False,
            learning_guard_only=True,release_authorized=False)

    def public_learning_resolution(self,exchange):
        """Optional joint guard over actual *public* generations only.

        Withheld private receipts never enter verifier inputs. Public
        singleton reconsideration is included even without a reception pair.
        No classified content is thereby certified true.
        """
        public=exchange['public_initial_owners'];initial=exchange['initial']
        variants=exchange['variants'];singleton=exchange.get('singleton_reconsideration',{})
        withheld=sorted(exchange['private_initial'])
        require(public==sorted(set(public)) and set(initial)==set(public)
            and not set(public)&set(withheld)
            and set(variants)==set(public if len(public)==2 else [])
            and set(singleton)==set(public if len(public)==1 else []),
            'exact public classification coverage')
        responses=[(o,'initial',v) for o,v in sorted(initial.items())]
        responses.extend((o,arm,v) for o,pair in sorted(variants.items()) for arm,v in sorted(pair.items()))
        responses.extend((o,'singleton',v) for o,v in sorted(singleton.items()))
        unresolved=[]
        for owner,arm,v in responses:
            self.evaluate({owner:v})
            claims=self.cache[(v['text'],)]['judgments'][0]['claims']
            reasons=[]
            if not v['terminated'] or not v['text'].strip():reasons.append('incomplete_response')
            if not claims:reasons.append('no_classification')
            if any(c['role']=='unresolved' for c in claims):reasons.append('unresolved_classification')
            if reasons:unresolved.append(dict(owner=owner,variant=arm,response_sha256=pin(v),reasons=reasons))
        return dict(contract='joint-public-semantic-classification-coverage-v1',
            public_owners=public,withheld_owners=withheld,response_count=len(responses),
            all_public_responses_classified=not unresolved,unresolved=unresolved,
            withheld_proposals_not_classified=True,truth_independently_proven=False,
            learning_guard_only=True,release_authorized=False)

    def receipt(self,*,individual_credit=False):
        result=dict(contract=CONTRACT,verifier_sha256=self.verifier,
            annotations=[dict(text_sha256=[pin(t) for t in texts],feedback_sha256=pin(raw),feedback=raw)
                         for texts,raw in self.cache.items()],
            evaluations=self.evaluations,opportunities=self.opportunities,
            actual_verifier_calls=self.calls,owner_blind_inputs=True,all_feedback_after_native_generation=True,
            evidence_truth_independently_proven=False,semantic_features_proven=False,
            learning_uses_existing_causal_target_only=not individual_credit,release_authorized=False)
        if individual_credit:
            from .social_native_reception import INDIVIDUAL_CONTRACT
            result.update(reception_credit_contract=INDIVIDUAL_CONTRACT,
                learning_uses_verified_group_or_individual_intervention=True,
                proposition_annotation_reward=False)
        return result
