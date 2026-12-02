"""Paired frozen classifier diagnostic, not population or promotion policy."""
import math
from .abi import ContractError

def paired_retention(expected,fp32_scores,q8_scores,*,minimum_correct):
    if (type(expected) is not list or not 1<=len(expected)<=128 or
        any(type(y) is not int or y not in (0,1) for y in expected) or
        set(expected)!={0,1} or type(minimum_correct) is not int or not len(expected)//2<minimum_correct<=len(expected)):
        raise ContractError("retention label or baseline contract")
    for scores in (fp32_scores,q8_scores):
        if type(scores) is not list or len(scores)!=len(expected) or any(
                type(x) not in (int,float) or not math.isfinite(x) for x in scores):
            raise ContractError("retention paired score contract")
    fp=[int(x>0) for x in fp32_scores];q=[int(x>0) for x in q8_scores]
    old=[x==y for x,y in zip(fp,expected)];new=[x==y for x,y in zip(q,expected)]
    lost=[i for i,(a,b) in enumerate(zip(old,new)) if a and not b]
    gained=[i for i,(a,b) in enumerate(zip(old,new)) if b and not a]
    status=("INSUFFICIENT_BASELINE" if sum(old)<minimum_correct else
            "RETENTION_LOSS" if lost else "BOUNDED_RETENTION_PASS")
    return {"status":status,"cases":len(expected),"minimum_fp32_correct":minimum_correct,
            "fp32_correct":sum(old),"q8_correct":sum(new),"lost_indices":lost,"gained_indices":gained,
            "prediction_changes":sum(a!=b for a,b in zip(fp,q)),
            "expected":expected,"fp32_scores":fp32_scores,"q8_scores":q8_scores,
            "fp32_predictions":fp,"q8_predictions":q,
            "fp32_min_signed_margin":min((2*y-1)*x for y,x in zip(expected,fp32_scores)),
            "q8_min_signed_margin":min((2*y-1)*x for y,x in zip(expected,q8_scores))}
