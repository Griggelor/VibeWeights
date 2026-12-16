"""First-answer full-vocabulary diagnostics, not a held qualification."""
import torch

def metrics(logits,ids,correct):
    if (logits.ndim!=1 or logits.dtype not in (torch.float32,torch.bfloat16)
        or not bool(torch.isfinite(logits).all()) or not 1<=len(ids)<=3
        or len(set(ids))!=len(ids) or any(type(i) is not int or not 0<=i<logits.numel() for i in ids)
        or type(correct) is not int or not 0<=correct<len(ids)):
        raise ValueError("finite actual logits and distinct candidate token IDs")
    v=logits.float();scores=v[ids];lp=torch.log_softmax(v,dim=0);p=v[ids[correct]]
    other=[float(scores[i]) for i in range(len(ids)) if i!=correct]
    return dict(candidate_logits=scores.tolist(),candidate_logprob=lp[ids].tolist(),
        candidate_correct_margin=float(p)-max(other) if other else None,
        expected_token_rank_min=1+int((v>p).sum()),
        expected_token_rank_max=int((v>=p).sum()),
        global_top_id=int(v.argmax()),global_top_logit=float(v.max()),
        top_minus_expected=float(v.max()-p),candidate_best_id=ids[int(scores.argmax())])
