"""Read-only generic temporal latent export from existing graph tensors.

No teacher, task tag, answer-derived feature, training or runtime admission.
The native kernel is called at externally bounded recurrent horizons.
"""
import torch
from .qwen3_fragments import _hash,_hex
from .reachability_weights import ReachabilityWeights,encode_input,N,STEPS
from .reachability_learned_gates import LearnedReachability
from .graph_full_reproduction import architecture,DIRECT,TRAINED
from .serial_variation_acquisition import _pin
from .social_serial import require

CONTRACT="serial-frozen-graph-temporal-latent-v1"
MAX_CASES=128

class _TensorView:
    def __init__(self,tensors):self.t=tensors

@torch.inference_mode()
def trace(tensors,kind,payloads,*,expected_tensors_sha256,horizons,forward_limit,state_byte_limit):
    _hex(expected_tensors_sha256)
    shapes,weight_bytes=architecture(kind)
    require(type(tensors) is dict and set(tensors)==set(shapes) and
            all(isinstance(tensors[k],torch.Tensor) and tensors[k].dtype==torch.float32
                and tensors[k].device.type=="cpu" and tuple(tensors[k].shape)==v
                and torch.isfinite(tensors[k]).all() for k,v in shapes.items())
            and _pin(tensors)==expected_tensors_sha256,"temporal latent exact frozen tensors")
    require(type(payloads) is list and 1<=len(payloads)<=MAX_CASES and
            all(type(p) in (tuple,list) for p in payloads),"temporal latent bounded raw inputs")
    require(type(horizons) is list and horizons and all(type(h) is int and 1<=h<=STEPS for h in horizons)
            and horizons==sorted(set(horizons)) and horizons[-1]==STEPS,
            "temporal latent exact bounded horizon schedule")
    b=len(payloads);calls=len(horizons);state_bytes=4*b*N*(calls+2)
    require(type(forward_limit) is int and calls<=forward_limit<=STEPS and
            type(state_byte_limit) is int and state_bytes<=state_byte_limit<=4*MAX_CASES*N*(STEPS+2),
            "temporal latent export budget")
    x=torch.stack([encode_input(p) for p in payloads])
    cls=ReachabilityWeights if kind==DIRECT else LearnedReachability
    view=_TensorView(tensors)
    states=torch.stack([cls.forward(view,x,steps=h,return_state=True) for h in horizons],dim=1)
    require(states.shape==(b,calls,N) and torch.isfinite(states).all()
            and _pin(tensors)==expected_tensors_sha256,"temporal latent finite unchanged native states")
    # These are literal fields of the existing numeric input ABI. No target
    # distance, traversal, parity or teacher-derived features are produced.
    record={"contract":CONTRACT,"architecture":kind,"tensor_sha256":expected_tensors_sha256,
            "inputs_sha256":_hash([list(p) for p in payloads]),"horizons":horizons,
            "states":states.tolist(),"query":x[:,N*N+N:N*N+2*N].tolist(),
            "mask":x[:,-N:].tolist(),"batch":b,"native_batch_forwards":calls,
            "logical_recurrent_case_steps":b*sum(horizons),"owned_weight_bytes":weight_bytes,
            "exported_float32_bytes":state_bytes,"training_authorized":False,"admission_authorized":False}
    return record
