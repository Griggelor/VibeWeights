"""Technical cumulative displacement bound in each group's own aligned space.

No cognitive ranking, cross-space addition, confidence calculation or
semantic claim. Applied consistently to actual, shadow and removal states.
"""
import math
import torch
from .latent_local_depth import require,tensor_sha

CONTRACT='aligned-cumulative-drift-v1'

def bound(original,candidate,fraction):
    require(isinstance(original,torch.Tensor) and isinstance(candidate,torch.Tensor)
        and original.shape==candidate.shape and original.ndim==2 and original.shape[0]==1
        and original.dtype==candidate.dtype==torch.float32 and original.device.type==candidate.device.type=='cpu'
        and bool(torch.isfinite(original).all()) and bool(torch.isfinite(candidate).all())
        and type(fraction) in (float,int) and math.isfinite(fraction) and 0<fraction<=1,
        'bounded aligned cumulative drift inputs')
    o=original.detach().double();v=candidate.detach().double();offset=v-o
    distance=float(offset.norm());cap=float(o.norm())*fraction
    # FP32 representation can round a theoretically projected state outside
    # the exact FP64 bound. Reduce the factor until the actual output fits;
    # if resolution prevents this, returning the original is conservative.
    result=candidate.detach().clone()
    if distance>cap:
        if cap==0.:result=original.detach().clone()
        else:
            scale=cap/distance
            for _ in range(8):
                result=(o+offset*scale).float()
                if bool(torch.isfinite(result).all()) and float((result.double()-o).norm())<=cap:break
                scale*=.999999
            else:result=original.detach().clone()
    actual=float((result.double()-o).norm())
    require(bool(torch.isfinite(result).all()) and actual<=cap,'exact represented cumulative drift bound')
    return result,dict(contract=CONTRACT,original_sha256=tensor_sha(original),
        unbounded_sha256=tensor_sha(candidate),bounded_sha256=tensor_sha(result),
        displacement_before=distance,displacement_after=actual,cap=cap,
        clipped=not torch.equal(result,candidate),semantic_verification=False)
