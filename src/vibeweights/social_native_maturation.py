"""Local native-social feedback from actual membership interventions.

No competence labels, preferred member assignment or output selection.
The host's independent verifier supplies only the already executed
group/subgroup assessments. Absence of exposure is not negative evidence.
"""
import math
from .dialogue_learning import require
from .social_serial import credit
CONTRACT='native-social-maturation-credit-v1'

def targets(full,without,empty,solo):
    require(set(without)==set(solo),'same actual exposed owners')
    def assess(v):
        require(type(v) is dict and set(v)=={'verified','utility'}
                and type(v['verified']) is bool and type(v['utility']) in (int,float)
                and math.isfinite(v['utility']) and -1<=v['utility']<=1,'bounded actual subgroup assessment')
    for v in [full,empty,*without.values(),*solo.values()]:assess(v)
    require(not empty['verified'],'empty group cannot verify')
    # A truncated/unverified answer may have positive raw oracle utility,
    # but must not mask a verified removal or count as a useful complement.
    # Keep the original raw assessments in the episode; use conservative
    # effective utility only for this opt-in local learning policy.
    def effective(v):return dict(verified=v['verified'],utility=v['utility'] if v['verified'] else min(0.,v['utility']))
    full=effective(full);empty=effective(empty)
    without={k:effective(v) for k,v in without.items()};solo={k:effective(v) for k,v in solo.items()}
    marginal,participation,independent=credit(full,without,empty,solo)
    activation={};invitations={}
    for owner in sorted(solo):
        single=solo[owner];delta=single['utility']-empty['utility']
        solo_target=max(-1.,min(1.,delta)) if single['verified'] else min(0.,max(-1.,delta))
        if participation[owner]<0:
            # Actual removal repairs a failed group. This takes precedence
            # over a competent answer in isolation.
            target=marginal[owner];reason='verified_removal_repairs_group'
        elif participation[owner]>0:
            target=max(solo_target,marginal[owner]);reason='verified_complementary_contribution'
        elif independent[owner]:
            # Redundancy is not damage. Preserve known independent skill
            # and let later measured contribution decide specialization.
            target=solo_target;reason='verified_independent_competence'
        elif solo_target<0:
            target=solo_target;reason='negative_observed_solo_utility'
        else:
            target=0.;reason='unresolved_or_neutral_observation'
        activation[owner]=dict(target=target,reason=reason,solo_target=solo_target,
            marginal=marginal[owner],participation=participation[owner],independent=independent[owner],
            verified_redundant=bool(full['verified'] and without[owner]['verified'] and marginal[owner]==0.))
    for owner in sorted(solo):
        local={}
        for peer in sorted(set(solo)-{owner}):
            if participation[peer]<0:
                local[peer]=marginal[peer]
            elif participation[peer]>0 and (participation[owner]>0 or independent[owner]):
                local[peer]=marginal[peer]
        invitations[owner]=local
    return dict(contract=CONTRACT,activation=activation,invitations=invitations,
                effective_utility='unverified-positive-clamped-to-zero',
                unexposed_negative_credit=False,central_assignment=False,release_authorized=False)
