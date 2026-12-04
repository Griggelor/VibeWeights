"""Public, fixed text fixtures for a functional transfer screen.

Each labeled pair shares the same premise and query word multiset. The
semantic ordering is generated independently of tokenizers and models.
Anchors are separate unlabeled texts. No private-final claim.
"""
import random
from collections import Counter
from .abi import ContractError
from .qwen3_fragments import _hash
SEED=156001
CONTRACT="semantic-order-transfer-v1"
SPLITS={"practice":24,"holdout":16,"lexical_ood":16,"template_ood":16}
VOCAB=("amber","birch","cedar","daisy","elm","fir","granite","hazel","iris","jade","kelp","lily","maple","nutmeg","olive","pine")
LEXICAL=("anchor","barrel","candle","drum","envelope","flute","goblet","hammer","ingot","jar","kettle","ladder")
ANCHOR_WORDS=("acorn","bead","coral","dune","eagle","feather","globe","harp","island","jewel","kite","lantern")

def _text(a,b,mode,qmode,truth,ood):
    # a precedes b; query wording and surface order both vary.
    if not ood:
        premise=f"In the sequence, {a} comes before {b}." if mode==0 else f"In the sequence, {b} comes after {a}."
        x,y=(a,b) if bool(truth)!=(qmode==1) else (b,a)
        query=f"Does {x} come before {y}?" if qmode==0 else f"Does {x} come after {y}?"
    else:
        premise=f"The list has {a} followed by {b}." if mode==0 else f"The list has {b} following {a}."
        x,y=(a,b) if bool(truth)!=(qmode==1) else (b,a)
        query=f"Is {x} followed by {y}?" if qmode==0 else f"Is {x} following {y}?"
    return premise+" "+query

def independent_truth(text):
    """Parse the closed English fixture grammar separately from generation."""
    p,q=text.split(". ")
    if p.startswith("In the sequence, "):
        v=p.removeprefix("In the sequence, ").split()
        if len(v)!=4 or v[1]!="comes" or v[2] not in ("before","after"):raise ContractError("semantic premise grammar")
        a,b=(v[0],v[3]) if v[2]=="before" else (v[3],v[0])
        v=q.removesuffix("?").split()
        if len(v)!=5 or v[0]!="Does" or v[2]!="come" or v[3] not in ("before","after"):raise ContractError("semantic query grammar")
        x,y=(v[1],v[4]) if v[3]=="before" else (v[4],v[1])
    elif p.startswith("The list has "):
        v=p.removeprefix("The list has ").split()
        if len(v)==4 and v[1:3]==["followed","by"]:a,b=v[0],v[3]
        elif len(v)==3 and v[1]=="following":a,b=v[2],v[0]
        else:raise ContractError("semantic OOD premise grammar")
        v=q.removesuffix("?").split()
        if len(v)==5 and v[0]=="Is" and v[2:4]==["followed","by"]:x,y=v[1],v[4]
        elif len(v)==4 and v[0]=="Is" and v[2]=="following":x,y=v[3],v[1]
        else:raise ContractError("semantic OOD query grammar")
    else:raise ContractError("semantic premise grammar")
    if a==b or {a,b}!={x,y}:raise ContractError("semantic entity mismatch")
    return int((a,b)==(x,y))

def generate():
    return generate_with(SEED,VOCAB,LEXICAL,ANCHOR_WORDS)

def generate_with(seed,vocab,lexical,anchor_words):
    rng=random.Random(seed);used=set();rows=[];anchors=[]
    def pairs(words,count,split):
        candidates=[(a,b) for i,a in enumerate(words) for b in words[i+1:] if frozenset((a,b)) not in used]
        rng.shuffle(candidates)
        if len(candidates)<count:raise ContractError("semantic pair exhaustion")
        for i,(a,b) in enumerate(candidates[:count]):
            used.add(frozenset((a,b)))
            if rng.randrange(2):a,b=b,a
            mode=i%2;qmode=(i//2)%2
            key=_hash(sorted((a,b)))
            two=[{"text":_text(a,b,mode,qmode,y,split=="template_ood"),"expected":y,
                  "pair_id":key,"split":split} for y in (0,1)]
            if rng.randrange(2):two.reverse()
            if any(independent_truth(r["text"])!=r["expected"] for r in two):raise ContractError("semantic oracle mismatch")
            if Counter(two[0]["text"].split())!=Counter(two[1]["text"].split()):
                # Punctuation is attached to swapped words; compare word tokens.
                import re
                if Counter(re.findall(r"[A-Za-z]+",two[0]["text"]))!=Counter(re.findall(r"[A-Za-z]+",two[1]["text"])):
                    raise ContractError("semantic pair lexical mismatch")
            yield from two
    anchors=[r["text"] for r in pairs(anchor_words,32,"anchors")]
    for sp,n in SPLITS.items():rows.extend(pairs(lexical if sp=="lexical_ood" else vocab,n,sp))
    all_text=anchors+[r["text"] for r in rows]
    if len(anchors)!=64 or len(rows)!=144 or len(set(all_text))!=len(all_text):
        raise ContractError("semantic fixture coverage")
    return {"contract":CONTRACT,"seed":seed,"anchors":anchors,"rows":rows}
