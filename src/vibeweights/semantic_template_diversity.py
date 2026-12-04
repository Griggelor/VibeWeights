"""Matched semantic exposure with fixed label count and new grammar."""
import random
import re
from collections import Counter
from .abi import ContractError
from .qwen3_fragments import _hash
from .semantic_transfer_protocol import _text,independent_truth,generate
from .semantic_receiver_probe import fixtures as previous

SEED=158001
VOCAB=("acacia","badger","copper","dove","easel","fountain","guitar","helmet","ivory","jasmine","kestrel","larch","magnet","needle","orchid","plum")
LEXICAL=("quartz","raven","saddle","tulip","urn","violin","willow","yacht","zebra","almond","bronze","cobalt")
SPLITS=("holdout","lexical_ood","second_template","unseen_template")

def text(a,b,mode,qmode,y,grammar):
    if grammar in (0,1):return _text(a,b,mode,qmode,y,grammar==1)
    if grammar!=2:raise ContractError("template grammar")
    p=f"The order is {a} then {b}." if mode==0 else f"The order is {b} preceded by {a}."
    x,z=(a,b) if bool(y)!=(qmode==1) else (b,a)
    q=f"Does {x} appear earlier than {z}?" if qmode==0 else f"Does {x} appear later than {z}?"
    return p+" "+q

def oracle(value):
    if not value.startswith("The order is "):return independent_truth(value)
    p,q=value.split(". ")
    v=p.removeprefix("The order is ").split()
    if len(v)==3 and v[1]=="then":a,b=v[0],v[2]
    elif len(v)==4 and v[1:3]==["preceded","by"]:a,b=v[3],v[0]
    else:raise ContractError("new premise grammar")
    v=q.removesuffix("?").split()
    if len(v)!=6 or v[0]!="Does" or v[2]!="appear" or v[3] not in ("earlier","later") or v[4]!="than":
        raise ContractError("new query grammar")
    x,z=(v[1],v[5]) if v[3]=="earlier" else (v[5],v[1])
    if a==b or {a,b}!={x,z}:raise ContractError("new entities")
    return int((a,b)==(x,z))

def fixtures():
    old=generate();prev=previous()
    if _hash(old)!="3ec84b5973b3cb5b79ef62fb676fd49f14b3b1cf2beffae0dbc1f3cc1d846a49" or _hash(prev)!="7426a99cf5d44b5540a775ce542258043d48b820d1314a6416cc34fa78273bad":
        raise ContractError("previous semantic dataset pin")
    used={r["pair_id"] for d in (old,prev) for r in d["rows"]}
    rng=random.Random(SEED);practice=[];held=[]
    def pairs(words,n):
        options=[(a,b) for i,a in enumerate(words) for b in words[i+1:] if _hash(sorted((a,b))) not in used]
        rng.shuffle(options)
        if len(options)<n:raise ContractError("template pair exhaustion")
        for a,b in options[:n]:
            key=_hash(sorted((a,b)));used.add(key)
            if rng.randrange(2):a,b=b,a
            yield a,b,key
    def audit(two):
        if len(two)!=2 or {r["expected"] for r in two}!={0,1} or any(oracle(r["text"])!=r["expected"] for r in two):
            raise ContractError("template oracle mismatch")
        if Counter(re.findall(r"[A-Za-z]+",two[0]["text"]))!=Counter(re.findall(r"[A-Za-z]+",two[1]["text"])):
            raise ContractError("template lexical pair")
    for i,(a,b,key) in enumerate(pairs(VOCAB,24)):
        mode=i%2;qmode=(i//2)%2;g=(i//4)%2
        order=[0,1];rng.shuffle(order)
        arms=[]
        for grammar in (0,g):
            two=[{"text":text(a,b,mode,qmode,y,grammar),"expected":y,"pair_id":key,"grammar":grammar} for y in order]
            audit(two);arms.append(two)
        practice.append({"pair_id":key,"single":arms[0],"mixed":arms[1]})
    for sp,words,grammar in (("holdout",VOCAB,0),("lexical_ood",LEXICAL,0),("second_template",VOCAB,1),("unseen_template",VOCAB,2)):
        for i,(a,b,key) in enumerate(pairs(words,16)):
            two=[{"text":text(a,b,i%2,(i//2)%2,y,grammar),"expected":y,"pair_id":key,"split":sp,"grammar":grammar} for y in (0,1)]
            audit(two);rng.shuffle(two);held.extend(two)
    if len(practice)!=24 or len(held)!=128 or len({r["pair_id"] for r in held})!=64:
        raise ContractError("template fixture count")
    return {"contract":"semantic-template-diversity-v1","seed":SEED,"practice":practice,"held":held}
