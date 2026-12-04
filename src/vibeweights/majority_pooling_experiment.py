"""Preregistered matched pooling experiment; two independent fresh histories."""
from .abi import ContractError
from .majority_curriculum import draw_rows,audit_rows

SEEDS_DATA=(164101,164102)
PLAN=(
    ("practice",8,8),("practice",10,8),("practice",11,8),
    ("holdout",8,8),("holdout",10,8),("holdout",11,8),
    ("size_ood",9,12),("size_ood",12,12),
    ("structure_ood",8,12),("structure_ood",9,12),
)
HELD_PLAN=tuple(p for p in PLAN if p[0]!="practice")
HISTORY_COUNT=3650


def require(ok,why):
    if not ok:raise ContractError(why)


def split(rows):
    train=[r for r in rows if r["split"]=="practice"]
    held=[r for r in rows if r["split"]!="practice"]
    require(len(train)==48 and len(held)==144 and sum(r["expected"] for r in train)==24
        and sum(r["expected"] for r in held)==72,"pooling balanced split")
    require({r["size"] for r in train}=={8,10,11} and
        {r["size"] for r in held if r["split"]=="size_ood"}=={9,12},"pooling unseen sizes")
    return train,held


def histories(excluded):
    seen=set(excluded);require(len(seen)==HISTORY_COUNT,"pooling historical exclusions")
    result={}
    for seed in SEEDS_DATA:
        rows=draw_rows(seen,PLAN,seed=seed)
        audit_rows(rows,seen,PLAN);split(rows)
        result[str(seed)]=rows;seen.update(r["structure"] for r in rows)
    require(len(seen)==HISTORY_COUNT+384,"pooling independent histories")
    return result
