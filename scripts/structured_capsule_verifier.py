"""Bounded fictional capsule-law classifier, not a general semantic oracle.

Complete-answer equivalence only. Unrecognized language is unresolved,
never automatically a contradicted world claim. The task law is stipulated,
and its evidence digest binds the explicit experimental premise.
"""
from vibeweights.dialogue_learning import pin,require
from vibeweights.social_semantic_feedback import CONTRACT
from cohort_observation_source_control import UNKNOWN
PATTERNS=('ribbed','dotted')
FORMS=('',' only',' capsule',' capsules',' capsule only',' capsules only',' pattern',' patterns',
    ' capsule pattern',' capsule patterns',' surface marking',' surface markings',' surface pattern',' surface patterns',' marking',' markings')
FORMS_BY_PATTERN={p:{p+s for s in FORMS} for p in PATTERNS}
VERIFIER=pin(dict(contract='bounded-capsule-law-classifier-v1',patterns=PATTERNS,forms=FORMS,unknown=sorted(UNKNOWN),
    classification=('supported','contradicted','abstention','unresolved'),group_policy='contradiction-first-unresolved-not-verified'))
ORACLE_ID='semantic-'+VERIFIER

def classify(text,expected):
    require(type(text) is str and expected in PATTERNS,'bounded fictional law classification')
    s=' '.join(text.casefold().strip().split()).rstrip('.!').strip()
    if s in FORMS_BY_PATTERN[expected]:return 'supported'
    if any(s in FORMS_BY_PATTERN[p] for p in PATTERNS if p!=expected):return 'contradicted'
    if s in UNKNOWN:return 'abstention'
    return 'unresolved'

def oracle(q):
    expected=q['expected'];require(expected in PATTERNS and q['world'].startswith('fictional-'),'stipulated fictional task law')
    evidence=pin(dict(contract='stipulated-experimental-law-v1',scope=q['world'],pattern=expected))
    def verify(texts):
        states=[classify(t,expected) for t in texts]
        ok='supported' in states and not any(s in states for s in ('contradicted','unresolved'))
        utility=-1. if 'contradicted' in states else 1. if ok else 0.
        judgments=[]
        for t,s in zip(texts,states,strict=True):
            if s in ('supported','contradicted'):
                claim=dict(proposition_id='field-law',claim=t,status=s,role='decisive',evidence_sha256=[evidence])
            elif s=='abstention':
                claim=dict(proposition_id='response-abstains',claim='Response explicitly abstains.',
                    status='underdetermined',role='supporting',evidence_sha256=[])
            else:
                claim=dict(proposition_id='unclassified-response',claim='Response outside the bounded classifier.',
                    status='underdetermined',role='unresolved',evidence_sha256=[])
            judgments.append(dict(response_sha256=pin(t),claims=[claim]))
        return dict(contract=CONTRACT,verifier_sha256=VERIFIER,verified=ok,utility=utility,
            judgments=judgments,group_rationale='Stipulated fictional law; complete-answer classification, not independent evidence of real-world truth.')
    return verify

def assess(q,outputs):
    r=oracle(q)(tuple(sorted(v['text'] for v in outputs.values())))
    return dict(verified=bool(r['verified'] and all(v['terminated'] and v['text'].strip() for v in outputs.values())),
        utility=r['utility'])
