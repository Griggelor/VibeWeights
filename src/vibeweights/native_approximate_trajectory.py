"""Separate, explicitly approximate research comparison of actual native fits.

Never mark an approximate gradient as exact or enable it in the existing
fit_target contract. Evaluate the final material using the native full
model. This compares two operators on one bounded disposable instance,
not a population, production qualification or competence test.
"""
import math,time
import torch
from .dialogue_learning import require
from .native_target_tail_replay import TargetTailReplay
from .native_semantic_offspring import construct,actual_ce,frob
from .native_full_material import state_sha,tensor_sha

RELATIVE_GRADIENT_LIMIT=.02
COSINE_MIN=.999
STEPS=4
SEED=503

def approximate_probe_ok(receipt):
    cases=receipt['cases']
    require(len(cases)==2 and [v['mode'] for v in cases]==['zero','nonzero'],'exact two native gradient probes')
    def ok(v):
        x=v['comparisons']['target-fp32-backward']
        rel=x['gradient_relative_l2'];cos=x['gradient_cosine']
        return (all(x[k] for k in ('logits_exact','ce_exact','finite'))
                and rel is not None and math.isfinite(rel) and rel<=RELATIVE_GRADIENT_LIMIT
                and cos is not None and math.isfinite(cos) and cos>=COSINE_MIN)
    return all(ok(v) for v in cases)

def compare(cache,*,permit_approximate_research=False):
    require(type(cache) is TargetTailReplay and permit_approximate_research is True,
            'explicit disposable approximate trajectory experiment only')
    m=cache.model;source=cache.parent_sha;module=cache.module
    require(state_sha(m)==source and cache.cache_sha==cache._cache_identity(),'exact immutable original source')
    qualification=cache.qualify(seed=SEED)
    result=dict(contract='native-approximate-trajectory-v1',qualification=qualification,
                steps_per_arm=STEPS,seed=SEED,approximate_probe_limits=dict(relative_l2=RELATIVE_GRADIENT_LIMIT,cosine=COSINE_MIN),
                exact_mode_qualified='target-native' in cache.qualified_modes,
                approximate_probe_passed=approximate_probe_ok(qualification),
                approximate_mode_exact_qualified='target-fp32-backward' in cache.qualified_modes,
                trajectories={},training_steps=0,admission=False,formal_qualification=False)
    if not result['exact_mode_qualified'] or not result['approximate_probe_passed']:
        result.update(status='PROBE_REFUSED',source_unchanged=state_sha(m)==source)
        return result
    original=module.weight.detach().clone();size=frob(original);weights={}
    for mode in ('target-native','target-fp32-backward'):
        start=time.monotonic()
        # This is deliberately separate from fit_target: approximate use is
        # never marked as exact. Both fits use identical A/B initialization,
        # steps, optimizer, native forward objective, rounded cap and seed.
        candidate,receipt=construct(module,lambda:cache.target_loss(mode),steps=STEPS,seed=SEED)
        seconds=time.monotonic()-start
        require(state_sha(m)==source,'original native state unchanged by fit')
        try:
            with torch.no_grad():
                module.weight.copy_(candidate)
                merged=float(actual_ce(m,cache.examples))
            require(math.isfinite(merged),'finite actual native merged objective')
            changed=state_sha(m);require(changed!=source,'actual changed candidate')
        finally:
            with torch.no_grad():module.weight.copy_(original)
        require(state_sha(m)==source,'disposable reference restored')
        weights[mode]=candidate
        result['trajectories'][mode]=dict(fit=receipt,fit_seconds=seconds,merged_native_ce=merged,
            candidate_state_sha256=changed,weight_sha256=tensor_sha(candidate))
        result['training_steps']+=STEPS
    exact,fast=(weights[k] for k in ('target-native','target-fp32-backward'))
    delta=frob(exact.float()-original.float())
    difference=frob(exact.float()-fast.float())
    require(delta>0,'nonzero exact native update')
    ce_gap=abs(result['trajectories']['target-native']['merged_native_ce']-
               result['trajectories']['target-fp32-backward']['merged_native_ce'])
    result.update(status='COMPLETED',source_unchanged=True,rounded_candidates_exact=torch.equal(exact,fast),
                  rounded_candidate_difference_relative_parent=difference/size,
                  rounded_candidate_difference_relative_exact_update=difference/delta,
                  merged_native_ce_absolute_difference=ce_gap,
                  descriptive_close_update=(difference/delta<=.02 and ce_gap<=.005),
                  actual_native_semantic_readout=False,independent_children_created=False)
    return result
