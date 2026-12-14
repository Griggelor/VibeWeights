"""Experimental token-free local recurrence for the existing GRU side expert.

A new independent local depth head observes its actual private hidden state.
No change to the original expert's material or fixed-depth forward contract.
The verifier receives actual target-plus-residual variants only after all
recurrent work; its labels never become native state or inference inputs.
"""
import hashlib,json,math
import torch
from .abi import ContractError

CONTRACT='latent-local-depth-v1'
LR=.35

def require(ok,why):
    if not ok:raise ContractError(why)

def pin(v):
    return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()

def tensor_sha(v):
    a=v.detach().contiguous().cpu()
    h=hashlib.sha256()
    h.update(str(a.dtype).encode())
    h.update(json.dumps(list(a.shape)).encode())
    h.update(memoryview(a.reshape(-1).view(torch.uint8).numpy()))
    return h.hexdigest()

def core_pin(expert):
    return pin(dict(contract=CONTRACT,owner=expert.id,dim=expert.dim,width=expert.width,
        iterations=expert.iterations,max_fraction=expert.max_fraction,
        tensors={k:tensor_sha(v) for k,v in sorted(expert.state_dict().items())}))

class LatentDepthHead:
    def __init__(self,expert):
        from .adaptive_latent import AdaptiveLatentExpert
        require(type(expert) is AdaptiveLatentExpert and expert.input.weight.device.type=='cpu'
                and expert.input.weight.dtype==torch.float32,'CPU latent depth reference core')
        self.owner=expert.id
        self.core_sha256=core_pin(expert)
        self.weights=torch.zeros(expert.width+2,dtype=torch.float32)
        self.revision=0
        self.sha256=self.identity()

    def identity(self):
        return pin(dict(contract=CONTRACT,owner=self.owner,core_sha256=self.core_sha256,
            revision=self.revision,weights_sha256=tensor_sha(self.weights)))

    def assert_live(self,expert):
        require(self.owner==expert.id and self.core_sha256==core_pin(expert)
                and type(self.revision) is int and self.revision>=0
                and self.weights.shape==(expert.width+2,) and self.weights.dtype==torch.float32
                and self.weights.device.type=='cpu' and bool(torch.isfinite(self.weights).all())
                and self.sha256==self.identity(),'exact local latent depth head')

def feature(state,step,budget):
    # A private recurrent state plus local depth and bias. No teacher target,
    # expert ranking, answer or semantic labels. CPU FP32 reference.
    z=torch.cat((state.detach().reshape(-1),torch.tensor([step/budget,1.],dtype=torch.float32)))
    return (z/z.norm()).float()

def assess(oracle,candidate):
    out=oracle(candidate.detach().clone())
    require(type(out) is tuple and len(out)==2 and type(out[0]) is bool
        and type(out[1]) in (int,float) and math.isfinite(out[1]) and -1<=out[1]<=1,
        'bounded independent latent assessment')
    return dict(verified=out[0],utility=float(out[1]))

def credit(after,before):
    d=after['utility']-before['utility']
    if after['verified'] and not before['verified'] and d>0:return min(1.,d)
    if before['verified'] and not after['verified'] and d<0:return max(-1.,d)
    return None

@torch.inference_mode()
def run(expert,source,target,head,*,max_steps,diagnostic=False,oracle=None,learn=False,explore_steps=1):
    from .adaptive_latent import AdaptiveLatentExpert
    require(type(expert) is AdaptiveLatentExpert and type(head) is LatentDepthHead
        and type(max_steps) is int and 1<=max_steps<=8
        and type(explore_steps) is int and 1<=explore_steps<=max_steps
        and (explore_steps==1 or (diagnostic and learn and oracle is not None))
        and type(diagnostic) is bool and type(learn) is bool
        and (oracle is None or callable(oracle)) and (not learn or (diagnostic and oracle is not None)),
        'explicit latent depth diagnostic contract')
    head.assert_live(expert)
    require(source.shape==(1,expert.dim) and target.shape==source.shape and source.device.type=='cpu',
        'single private latent state reference')
    f=expert.features(source,target)
    x=torch.tanh(expert.input(f));state=torch.zeros_like(x)
    cap=target.detach().norm(dim=-1,keepdim=True)*expert.max_fraction
    def readout(h):
        d=expert.output(h)
        d=d*torch.minimum(torch.ones_like(cap),cap/d.norm(dim=-1,keepdim=True).clamp_min(1e-12))
        require(bool(torch.isfinite(d).all()),'finite latent recurrent proposal')
        return d.detach().clone()
    def step(h):
        result=expert.state(x,h)
        require(bool(torch.isfinite(result).all()),'finite recurrent hidden state')
        return result
    old=head.weights.clone();prior=head.sha256;revision=head.revision
    state=step(state);delta=readout(state);used=1;shadow=0
    trace=[];transitions=[];termination='step_budget';forced_steps=0
    while used<max_steps:
        z=feature(state,used,max_steps);score=float(old@z);policy=score>0.
        shot=used<explore_steps;cont=policy or shot
        if shot and not policy:forced_steps+=1
        row=dict(depth=used,state_sha256=tensor_sha(state),proposal_sha256=tensor_sha(delta),
                 feature_sha256=tensor_sha(z),score=score,**{'continue':cont})
        if explore_steps>1:row.update(policy_continue=policy,exploration_opportunity=shot,exploration_forced=shot and not policy)
        if not cont and not diagnostic:
            trace.append(row);termination='local_stop';break
        next_state=step(state);next_delta=readout(next_state)
        row.update(next_state_sha256=tensor_sha(next_state),next_proposal_sha256=tensor_sha(next_delta),
                   shadow=not cont)
        trace.append(row)
        transitions.append((z.clone(),delta.clone(),next_delta.clone(),used,cont))
        if not cont:
            shadow=1;termination='local_stop';break
        state=next_state;delta=next_delta;used+=1
    head.assert_live(expert)
    require(head.sha256==prior,'frozen decision material')
    evidence=[];gradients=[]
    # Only the actual recurrent alternatives, not an oracle-created state.
    # A shadow is never substituted for the locally selected actual result.
    if oracle is not None:
        for z,b,a,depth,cont in transitions:
            before=assess(oracle,target+b);after=assess(oracle,target+a)
            reward=credit(after,before)
            evidence.append(dict(depth=depth,before=before,after=after,target=reward,applied=cont))
            if reward is not None:gradients.append((reward-float(old@z))*z)
    head.assert_live(expert)
    require(head.sha256==prior,'verifier may not alter depth material')
    update=None
    if learn and gradients:
        w=old+LR*torch.stack(gradients).mean(0)
        require(bool(torch.isfinite(w).all()),'finite local depth update')
        head.weights=w.detach().clone();head.revision+=1;head.sha256=head.identity()
        update=dict(previous=prior,revision=head.revision,sha256=head.sha256,observations=len(gradients))
    receipt=dict(contract=CONTRACT,owner=head.owner,core_sha256=head.core_sha256,
        source_sha256=tensor_sha(source),target_sha256=tensor_sha(target),
        initial_head_sha256=prior,initial_head_revision=revision,actual_delta_sha256=tensor_sha(delta),
        trace=trace,actual_recurrent_steps=used,diagnostic_shadow_steps=shadow,
        total_recurrent_steps=used+shadow,termination=termination,evidence=evidence,update=update,
        all_decisions_before_oracle=True,core_unchanged=True,token_generation_calls=0,
        local_stop_is_not_verification=True,semantic_generalization_proven=False,release_authorized=False)
    if explore_steps>1:receipt['exploration']=dict(contract='local-depth-exposure-v1',
        minimum_actual_steps=explore_steps,forced_continuations=forced_steps,
        independent_of_head_score=True,learning_only=True,adjacent_verified_credit_only=True)
    return delta,receipt
