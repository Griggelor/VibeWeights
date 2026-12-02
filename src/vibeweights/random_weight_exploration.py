"""Shape-preserving random adapter-weight exploration.

Not native block mutation, not positive experience, not a selection decision.
The source-tail receipt and historical parent manifest bind an immutable
candidate. Only bounded experimental blind adapters are supported here.
"""
import math
import random
from .abi import ContractError
from .environment import identifier
from .qwen3_fragments import _hash
from .experience_boundary import experience_boundary
from .social_selection import _source
from .social_learning import SocialPopulation
from .blind_fragment import BlindFragmentCore,_stage
from . import social_revisions
import torch

CONTRACT="random-weight-exploration-v1"
RATE=.05
CREATIONS={0.:"IDENTICAL_WEIGHT_CLONE",RATE:"RANDOM_WEIGHT_MUTATION"}

def relative_mutation(tensor,seed,rate=RATE):
    """CPU FP64 construction, round once to source dtype; report realized RMS."""
    if (not isinstance(tensor,torch.Tensor) or tensor.dtype!=torch.float32
        or not tensor.numel() or tensor.numel()>8*65536 or not torch.isfinite(tensor).all()
        or type(seed) is not int or not 0<=seed<2**63
        or type(rate) not in (int,float) or rate not in CREATIONS):
        raise ContractError("random weight tensor contract")
    x=tensor.detach().cpu().double()
    rms=float(x.square().mean().sqrt())
    if not rms or not rate:y=tensor.detach().cpu().clone()
    else:
        noise=torch.randn(x.shape,dtype=torch.float64,generator=torch.Generator().manual_seed(seed))
        delta=noise*(rate*rms/float(noise.square().mean().sqrt()))
        y=(x+delta).float()
    if not torch.isfinite(y).all():raise ContractError("random weight nonfinite")
    actual=float((y.double()-x).square().mean().sqrt())/rms if rms else 0.
    if abs(actual-(rate if rms else 0.))>1e-6:
        raise ContractError("random weight rounding exceeds tolerance")
    return y,{"rms":rms,"relative_delta":actual,"elements":tensor.numel(),
              "changed":int(torch.count_nonzero(y!=tensor.detach().cpu()))}

def _seed(seed,key):
    return int(_hash([seed,key])[:16],16)%2**63

def choose_parent(pop,session,*,seed):
    """Neutral lottery among resident eligible cores; no tasks or score input."""
    if (not isinstance(pop,SocialPopulation) or pop.experimental_policy!="blind-fragment-v1"
        or pop.db.in_transaction or type(seed) is not int or not 0<=seed<2**63):
        raise ContractError("random exploration population")
    source=_source(pop,session);archived=set((source["residency"] or {}).get("archived",[]))
    eligible=sorted(k for k,c in pop.cores.items() if isinstance(c,BlindFragmentCore) and not getattr(c,'full_materialized',False) and not getattr(c.pool,'q8_experimental',False) and k not in archived)
    return random.Random(seed).choice(eligible) if eligible and len(pop.cores)<32 else None

def stage_random_exploration(pop,session,output,*,id,seed,rate=RATE):
    """Stage chosen parent with exact same native plan and new neutral identity.

    Rate 0 is matched identical clone control. Rate .05 is first experiment.
    No experience requirement is implied; this is independent exploration.
    """
    identifier(id)
    if type(rate) not in (int,float) or rate not in CREATIONS or id in pop.cores:
        raise ContractError("random exploration candidate")
    owner=choose_parent(pop,session,seed=seed)
    if owner is None:return None
    source=_source(pop,session);tail=source["episode_tail"]
    if tail is None:raise ContractError("random exploration source tail")
    _,boundary=experience_boundary(pop._cooperation,session,tail[0],scope="random exploration")
    parent=pop.cores[owner];parent.assert_live()
    tensors={};metrics={}
    for k in ("w","b"):
        tensors[k],metrics[k]=relative_mutation(parent.t[k],_seed(seed,k),rate)
    proof={"contract":CONTRACT,"session":session,"owner":owner,"artifact_sha256":parent.artifact_sha256,
           "population_sha256":source["population_sha256"],"after":boundary,
           "parent_manifest":parent.m,"seed":seed,"rate":rate,"metrics":metrics,
           "scope":"ADAPTER_ONLY"}
    m=_stage(parent.pool,output,id=id,count=parent.output_width,plan=parent.m["plan"],
             seed=seed,w=tensors["w"],b=tensors["b"],parents=[proof],
             creation=CREATIONS[rate],scale=rate,feature_mode=parent.feature_mode)
    parent.assert_live()
    if _source(pop,session)!=source:raise ContractError("random exploration source changed")
    return m

def validate_exploration(cooperation,manifest,tensors):
    """Validate historical parent identity and recorded mutation metadata.

    The exact child tensor bytes are checked by the existing artifact loader.
    The original parent bytes are not embedded in this child: independent
    reproducibility requires retaining the referenced parent's artifact.
    """
    from .coalition import Cooperation
    if not isinstance(cooperation,Cooperation):raise ContractError("random exploration evidence store")
    try:
        p=manifest["parents"][0];parent=p["parent_manifest"];rate=p["rate"]
        if (set(p)!={"contract","session","owner","artifact_sha256","population_sha256","after",
                    "parent_manifest","seed","rate","metrics","scope"} or p["contract"]!=CONTRACT
            or p["scope"]!="ADAPTER_ONLY" or type(rate) not in (int,float) or rate not in CREATIONS
            or manifest["creation"]!=CREATIONS[rate] or manifest["mutation_scale"]!=rate
            or manifest["seed"]!=p["seed"] or parent["id"]!=p["owner"]
            or _hash(parent)!=p["artifact_sha256"] or manifest["id"]==p["owner"]
            or any(manifest[k]!=parent[k] for k in ("source","plan","output_width","threshold"))):
            raise ContractError("random exploration parent identity")
        _,boundary=experience_boundary(cooperation,p["session"],p["after"]["episode"],scope="random exploration")
        if boundary!=p["after"]:raise ContractError("random exploration boundary changed")
        chain=social_revisions.history(cooperation.db,p["session"])
        raw=cooperation.db.execute("SELECT receipt FROM social_episodes_v1 WHERE session=? AND episode=?",
                                   (p["session"],boundary["episode"])).fetchone()
        import json
        spec,sha=social_revisions.historical(chain,json.loads(raw[0]))
        if sha!=p["population_sha256"] or spec["cores"].get(p["owner"])!=p["artifact_sha256"]:
            raise ContractError("random exploration historical parent")
        if set(p["metrics"])!={"w","b"}:raise ContractError("random exploration metrics")
        for k,r in p["metrics"].items():
            if (set(r)!={"rms","relative_delta","elements","changed"}
                or type(r["rms"]) not in (float,int) or not math.isfinite(r["rms"]) or r["rms"]<0
                or type(r["relative_delta"]) not in (float,int) or not math.isfinite(r["relative_delta"])
                or abs(r["relative_delta"]-(rate if r["rms"] else 0.))>1e-6
                or r["elements"]!=tensors[k].numel() or type(r["changed"]) is not int
                or not 0<=r["changed"]<=r["elements"]
                or ((not rate or not r["rms"]) and r["changed"]!=0)):
                raise ContractError("random exploration metrics")
    except ContractError:raise
    except (KeyError,ValueError,TypeError,IndexError) as e:
        raise ContractError("random exploration evidence integrity") from e
