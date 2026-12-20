"""PT02 research only. Two matched final-projection updates on the same approved lessons."""
from hashlib import sha256
from pathlib import Path
import math
import time
from pt02_data import check, encode

STEPS, LR, CAP = 16, 0.02, 0.03
ARMS = ("ce", "contrast")
SEED = 525


def training_rows(sets, family, loader=None):
    """Controller only. No test cases or scoped controls enter the fit payload."""
    from pt02_data import load, FAMILIES
    read_data = loader or load
    questions = read_data(sets, family+"-practice-questions")
    goals = read_data(sets, family+"-practice-targets")
    negatives = read_data(sets, family+"-lessons")
    classes = FAMILIES[family][3]
    rows = []
    for pair in sorted({q["pair"] for q in questions if q["pair"]}):
        matched = sorted([q for q in questions if q["pair"]==pair], key=lambda q:q["world"])
        check(sorted(goals[q["key"]]["initial"] for q in matched)==sorted(classes), "opposite classes")
        for q in matched:
            y = goals[q["key"]]["initial"]
            rows.append(dict(key=q["key"], question=q["question"], answer=y,
                             other=classes[1-classes.index(y)]))
    check(len(rows)==8 and len(negatives)==3, "balanced lessons")
    return rows, [dict(**q, key=family+"-negative-"+str(i)) for i,q in enumerate(negatives)]


def payload(sets, loader=None):
    from pt02_data import FAMILIES
    a,b = zip(*(training_rows(sets,f,loader) for f in FAMILIES))
    return sum(a,[]) + sum(b,[])


def examples(rows,tok,info):
    import torch
    check(len(rows)==22 and all(("other" in r)==(i<16) for i,r in enumerate(rows)), "lesson layout")
    result=[]
    for i,r in enumerate(rows+rows[:16]):
        ids=tok.apply_chat_template([dict(role="user",content=r["question"])],
                                    tokenize=True,add_generation_prompt=True)
        word=r["answer" if i<22 else "other"]
        target=tok.encode(word,add_special_tokens=False)+[info["eos"][0]]
        check(1<len(target)<=8 and len(ids)<=256 and tok.decode(target[:-1])==word, "target or prompt")
        result.append(dict(lesson_id=r["key"], input_ids=torch.tensor([ids+target[:-1]]),
                           target_ids=torch.tensor(target)))
    return result


def dual(x):
    """Each correct-answer training site gets its own minimum-norm right inverse column."""
    import torch
    u,s,vh=torch.linalg.svd(x.double(),full_matrices=False)
    check(len(s)==len(x) and bool(s[-1]>s[0]*1e-6) and s[-1]>0, "activation rank")
    a=((vh.T/s)@u.T).float().contiguous()
    error=float((x.float()@a-torch.eye(len(x))).abs().max())
    check(math.isfinite(error) and error<=1e-3,"dual identity")
    return a,dict(sites=len(x), condition=float(s[0]/s[-1]), inverse_error=error)


def objective(scores, tokens, contrast):
    """Complete sequence log probabilities ordered as 16 applications, 6 negatives, 16 foils."""
    import torch.nn.functional as F
    check(scores.shape==(38,) and tokens>=22, "sequence layout")
    ce=-scores[:22].sum()/tokens
    odds=scores[:16]-scores[22:]
    within=F.softplus(-odds).mean()
    flip=F.softplus(-odds.reshape(8,2).sum(1)).mean()
    loss=ce+float(contrast)*(within+flip)*0.5
    return loss,dict(loss=float(loss.detach()),ce=float(ce.detach()),within=float(within.detach()),
                     flip=float(flip.detach()),odds=odds.detach().tolist())


class Sites:
    """Frozen training positions only. Native upstream and head forward, FP32 head backward."""
    def __init__(self,model,items):
        import torch
        from vibeweights.native_target_tail_replay import TargetTailReplay
        from probe_native_bootstrap_comparison import tensor_hash
        self.norm,self.head=model.model.norm,model.lm_head
        self.module=model.model.layers[-1].mlp.down_proj
        self.splits=[len(r["target_ids"]) for r in items]
        self.targets=torch.cat([r["target_ids"] for r in items])
        self.gold=sum(self.splits[:22])
        self.inputs=sum(r["input_ids"].numel() for r in items)
        x,y,h,native=[],[],[],[]
        caches=[]
        with torch.no_grad():
            for i in range(0,len(items),16):
                cache=TargetTailReplay(model,items[i:i+16])
                caches.append(cache.cache_sha)
                for row in cache.rows:
                    n=len(row["targets"])
                    xi=row["projection_input"]
                    x.append(xi[0,-n:].clone())
                    y.append(self.module(xi)[0,-n:].clone())
                    h.append(row["residual"][0,-n:].clone())
                    native.append(tensor_hash(cache._logits(row)[0,-n:].contiguous()))
            self.x,self.y,self.h=map(torch.cat,(x,y,h))
            self.a,info=dual(self.x[:self.gold])
            self.coords=self.x.float()@self.a
            base=self.logits(torch.zeros(self.gold,self.y.shape[1]),False)
            check([tensor_hash(z.contiguous()) for z in base.split(self.splits)]==native,
                  "packed native logits")
            self.info=dict(**info, cache_hashes=caches, basis_sha256=tensor_hash(self.a),
                           exact_initial_logits=True, targets=self.splits, input_tokens=self.inputs)

    def logits(self,b,fast):
        from vibeweights.native_target_tail_replay import FrozenHeadFP32
        proj=(self.y.float()+self.coords@b).to(self.y.dtype)
        h=self.norm(self.h+proj)
        if fast:
            return FrozenHeadFP32.apply(h,self.head.weight,self.head.bias)
        return self.head(h)

    def evaluate(self,b,contrast,fast=True):
        import torch
        logits=self.logits(b,fast)
        scores=logits.float().log_softmax(1).gather(1,self.targets[:,None]).flatten()
        full=torch.stack([r.sum() for r in scores.split(self.splits)])
        loss,stats=objective(full,self.gold,contrast)
        check(bool(torch.isfinite(loss)), "finite objective")
        return loss,stats,logits

    def verify(self):
        import torch
        from vibeweights.native_approximate_trajectory import RELATIVE_GRADIENT_LIMIT, COSINE_MIN
        gen=torch.Generator().manual_seed(SEED)
        cases=[]
        for scale in (0.,0.001):
            b=(scale*torch.randn(self.gold,self.y.shape[1],generator=gen)).requires_grad_()
            for contrast in (False,True):
                n,_,a=self.evaluate(b,contrast,False)
                ng=torch.autograd.grad(n,b)[0].double().flatten()
                f,_,z=self.evaluate(b,contrast)
                fg=torch.autograd.grad(f,b)[0].double().flatten()
                rel=float((ng-fg).norm()/ng.norm())
                cos=float(torch.nn.functional.cosine_similarity(ng,fg,dim=0))
                exact=torch.equal(a,z) and torch.equal(n,f)
                check(exact and rel<=RELATIVE_GRADIENT_LIMIT and cos>=COSINE_MIN, "local gradient probe")
                cases.append(dict(scale=scale,contrast=contrast,exact_logits_loss=exact,relative_l2=rel,
                                  cosine=cos,gradient_exact=torch.equal(ng,fg)))
                del n,f,a,z
                print("Verified local gradient",cases[-1],flush=True)
        return cases


def fit(sites,arm):
    import torch
    check(arm in ARMS,"arm")
    w=sites.module.weight.detach()
    size=float(w.float().norm())
    check(size>0 and math.isfinite(size),"projection norm")
    b=torch.zeros(sites.gold,w.shape[0],requires_grad=True)
    opt=torch.optim.Adam([b],lr=LR)
    started=time.monotonic()
    history=[]
    # ||A B||_F^2 = tr(B^T A^T A B). Impose the same cap on both trajectories.
    gram=sites.a.double().T@sites.a.double()
    for _ in range(STEPS):
        opt.zero_grad(set_to_none=True)
        loss,stats,logits=sites.evaluate(b,arm=="contrast")
        loss.backward()
        check(bool(torch.isfinite(b.grad).all()),"gradient")
        opt.step()
        with torch.no_grad():
            norm=float(((gram@b.double())*b.double()).sum().sqrt())
            check(math.isfinite(norm) and norm>0,"update norm")
            scale=min(1.,CAP*size/norm)
            b.mul_(scale)
            history.append(dict(**stats,step_scale=scale,gradient=float(b.grad.norm())))
        del loss,logits
    with torch.no_grad():
        _,end,_=sites.evaluate(b,arm=="contrast")
        delta=b.T@sites.a.T
        # Round once for the saved matrix, contracting only if the rounding crosses the bound.
        for j in range(64):
            weight=(w.float()+delta*(0.975**j)).to(w.dtype)
            relative=float((weight.float()-w.float()).norm())/size
            if 0<relative<=CAP:
                break
        check(0<relative<=CAP,"rounded change bound")
    return weight,dict(arm=arm,steps=STEPS,lr=LR,relative_cap=CAP,relative_change=relative,
                       rounding_contractions=j,trajectory=history,local_final=end,
                       input_exposures=sites.inputs*STEPS,token_exposures=len(sites.targets)*STEPS,
                       seconds=time.monotonic()-started,formal_qualification=False,admission=False)


def train(model,tok,info,rows,out):
    import torch
    from probe_qualified_ledger_native_offspring import projection,state_parts
    from probe_native_bootstrap_comparison import model_hash
    from probe_native_answer_competition import merge_receipt
    from pt02_score import PARENT
    from safetensors.torch import save_file
    check(model_hash(model)==PARENT,"initial parent")
    name,module=projection(model)
    before=state_parts(model)
    items=examples(rows,tok,info)
    sites=Sites(model,items)
    probes=sites.verify()
    record=dict(contract="pt02-dual-1",source=info,sites=sites.info,probes=probes,arms={},
                lesson_hash=sha256(encode(rows)).hexdigest(),admission=False)
    for arm in ARMS:
        check(model_hash(model)==PARENT,"identical starting point")
        weight,receipt=fit(sites,arm)
        file=out/(arm+".safetensors")
        merge_receipt(model,module,name,before,PARENT,items[:22],weight,file,receipt)
        delta=weight.float()-module.weight.detach().float()
        check(torch.equal((module.weight.detach().float()+delta).to(weight.dtype),weight),"delta roundtrip")
        path=out/(arm+"-delta.safetensors")
        save_file({"delta":delta.contiguous()},str(path))
        receipt["delta_sha256"]=sha256(path.read_bytes()).hexdigest()
        record["arms"][arm]=receipt
        print("Native CE",arm,receipt["merged_native_ce"],flush=True)
        del weight, delta
    check(model_hash(model)==PARENT,"restored parent")
    left,right=record["arms"].values()
    for key in ("token_exposures","input_exposures","lr","steps","relative_cap","projection"):
        check(left[key]==right[key],"matching budget")
    check(left["trajectory"][0]["ce"]==right["trajectory"][0]["ce"],"starting loss")
    (out/"training.json").write_bytes(encode(record))
