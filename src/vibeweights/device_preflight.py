"""Bounded operator preflight, not a native-model or physical residency test."""
import platform
import torch
from torch.nn import functional as F


from .execution_device import resolve_device as _device


def _attention(d,dtype):
    x=torch.arange(24,device=d,dtype=dtype).reshape(1,3,8)/24
    q=x.reshape(1,3,2,4).transpose(1,2)
    scores=(q@q.transpose(-1,-2))*.5
    mask=torch.ones((3,3),device=d,dtype=torch.bool).triu(1)
    return scores.masked_fill(mask,torch.finfo(dtype).min).softmax(-1)@q


def _recurrent(d,dtype):
    x=torch.arange(24,device=d,dtype=dtype).reshape(1,4,6)/24
    k=torch.arange(12,device=d,dtype=dtype).reshape(4,1,3)/12
    h=F.silu(F.conv1d(F.pad(x,(2,0)),k,groups=4)).transpose(1,2)
    h=h*torch.rsqrt(h.square().sum(-1,keepdim=True)+1e-6)
    mem=torch.zeros((1,4,4),device=d,dtype=dtype)
    out=[]
    for i in range(h.shape[1]):
        key=h[:,i];mem=mem*.75
        prediction=(mem*key.unsqueeze(-1)).sum(-2)
        delta=(key-prediction)*.5
        mem=mem+key.unsqueeze(-1)*delta.unsqueeze(-2)
        out.append((mem*key.unsqueeze(-1)).sum(-2))
    return torch.cat((torch.stack(out,dim=1).flatten(),mem.flatten()))


def _sparse(d,dtype):
    x=torch.arange(8,device=d,dtype=dtype).reshape(2,4)/8
    rows=torch.tensor([0,2,1,3,2],device=d,dtype=torch.long)
    cols=torch.tensor([0,0,1,1,2],device=d,dtype=torch.long)
    values=torch.tensor([.5,-.25,1.,.125,-.5],device=d,dtype=dtype)
    out=torch.zeros((2,3),device=d,dtype=dtype)
    out.index_add_(1,cols,x[:,rows]*values)
    return out


def _embedding_linear(d,dtype):
    w=torch.arange(32,device=d,dtype=dtype).reshape(8,4)/32
    x=F.embedding(torch.tensor([[0,3,7]],device=d,dtype=torch.long),w)
    x=x*torch.rsqrt(x.square().mean(-1,keepdim=True)+1e-6)
    return F.linear(F.silu(x),w)


def _check(op,d,dtype,atol,rtol):
    ref=op(torch.device('cpu'),torch.float64)
    actual=op(d,dtype)
    if actual.device!=d or actual.dtype!=dtype or actual.shape!=ref.shape:
        raise RuntimeError('operator device/dtype/shape mismatch')
    if d.type=='cuda':torch.cuda.synchronize(d)
    a=actual.detach().cpu().double()
    if not torch.isfinite(a).all() or not torch.isfinite(ref).all():
        raise RuntimeError('nonfinite operator result')
    err=float((a-ref).abs().max())
    return {'status':'PASS' if torch.allclose(a,ref,atol=atol,rtol=rtol) else 'FAIL',
            'actual_device':str(actual.device),'dtype':str(dtype),'max_abs_error':err,
            'atol':atol,'rtol':rtol}


def is_strix_halo_target(system,hip,architecture):
    # Strict explicit ROCm architecture evidence; don't infer from name or memory size.
    return (system=='Windows' and isinstance(hip,str) and bool(hip) and isinstance(architecture,str)
            and architecture.split(':',1)[0]=='gfx1151')

@torch.inference_mode()
def probe(request):
    d=_device(request)
    info={'contract':'native-operator-preflight-v1','requested_device':str(request),
          'resolved_device':str(d),'platform':platform.platform(),'torch':str(torch.__version__),
          'hip':torch.version.hip,'cuda':torch.version.cuda,
          'scope':'small synthetic operator checks only; no native model, GPU residency, Q4 or performance acceptance'}
    if d.type=='cuda':
        info['device_name']=torch.cuda.get_device_name(d)
        props=torch.cuda.get_device_properties(d)
        info['reported_device_total_memory_bytes']=int(props.total_memory)
        arch=getattr(props,'gcnArchName',None)
        info['gcn_arch_name']=str(arch) if arch is not None else None
        info['strix_halo_verified']=is_strix_halo_target(platform.system(),torch.version.hip,info['gcn_arch_name'])
    specs=[('embedding_linear_fp32',_embedding_linear,torch.float32,2e-5,2e-5),
           ('causal_attention_fp32',_attention,torch.float32,2e-5,2e-5),
           ('recurrent_conv_fp32',_recurrent,torch.float32,2e-5,2e-5),
           ('sparse_accumulation_fp64',_sparse,torch.float64,1e-12,1e-12)]
    checks={}
    for name,op,dtype,atol,rtol in specs:
        try:checks[name]=_check(op,d,dtype,atol,rtol)
        except Exception as exc:checks[name]={'status':'FAIL','error':f'{type(exc).__name__}: {exc}'}
    info['checks']=checks
    info['status']='PASS' if all(v['status']=='PASS' for v in checks.values()) else 'FAIL'
    return info
