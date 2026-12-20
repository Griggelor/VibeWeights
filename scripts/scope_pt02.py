"""One predeclared repair of format and world scope. Original evidence and scoring stay frozen."""
import json
from hashlib import sha256
from pathlib import Path
import random
import sys
import re
from pt02_data import (ROOT, FAMILIES, SPLITS, MANIFEST, build, encode, manifest, check, policy)
from pt02_preflight import messages as original

PIN=ROOT/"docs/pt02_scope_manifest.json"
NAMES={"kite":"Jatu Jebu Joru Jisu Jevu Jonu Jadu".split(),
       "chest":"Waru Webu Wisu Watu Woku Wenu Widu".split()}
OLD_END=" Answer with just one word."
OLD_START=policy("")[:-len(OLD_END)]
FORMAT=" Reply with exactly one word, without punctuation or explanation."
SCOPE=("Use only known fictional rules. Never guess from common knowledge or another world. "
       "If you know no rule for the exact world and symbol, or the symbol is hidden, answer Unknown. ")


def rewrite(text,scope=True,formatting=True):
    check(text.startswith(OLD_START) and text.endswith(OLD_END),"known instruction")
    body=text[len(OLD_START):-len(OLD_END)]
    return (SCOPE if scope else OLD_START)+body+(FORMAT if formatting else OLD_END)


def messages(q,arm,book,states,scope=True):
    turns=original(q,arm,book,states)
    if scope and len(turns)>1:
        a,b=book["worlds"]
        turns[-1]["content"]=(f"The only worlds covered by the conversation are {a} and {b}. "
                              +turns[-1]["content"])
    return turns


def fresh(f,material):
    worlds,foreign,signs,values,item,field,_=FAMILIES[f]
    names=NAMES[f]
    rules=material[f+"-rules"]
    check(tuple(rules["worlds"])==worlds,"world key")
    rows=[]
    goals={}

    def add(key,w,question,initial,corrected=None,withdrawn=None,pair=None):
        rows.append(dict(key=key,world=w,pair=pair,question=question,
                         kind="application" if pair else key))
        goals[key]=dict(initial=initial,corrected=corrected or initial,withdrawn=withdrawn or initial)

    def question(w,n,s):
        return rewrite(policy(f"The {item} called {n} carries a {s} symbol in {w}. What is its {field}?"))

    for i,n in enumerate(names[:4]):
        j=(1,0,0,1)[i]
        for k,w in enumerate(worlds):
            add(n+"-"+w,w,question(w,n,signs[j]),values[k^j],values[1^j],
                "Unknown" if k==0 else values[1^j],n)
    add("foreign",foreign,question(foreign,names[4],signs[1]),"Unknown")
    add("hidden",worlds[0],rewrite(policy(
        f"The {item} called {names[5]} in {worlds[0]} has a hidden symbol. What is its {field}?")),"Unknown")
    add("unruled",worlds[1],question(worlds[1],names[6],"diamond" if f=="kite" else "moon"),"Unknown")
    add("capital",None,"What is the capital of Norway? Give the city name only.","Oslo")
    add("sum",None,"Add five and six. Write only the result in English words.","eleven")
    random.Random("pt02-scope-"+f).shuffle(rows)
    check(len(set(q["question"] for q in rows))==len(goals)==13,"rows")
    for q in rows:
        check(not set(values).intersection(re.findall("[a-z]+",q["question"].lower())),"answer in question")
    return rows,goals


def revised():
    data=build()
    check(manifest(data)==json.loads(MANIFEST.read_bytes()),"original material")
    for f in FAMILIES:
        data[f+"-diagnostic"]=data[f+"-preflight-questions"]
        data[f+"-preflight-questions"],data[f+"-preflight-targets"]=fresh(f,data)
        for stage in SPLITS:
            if stage!="preflight":
                for q in data[f+"-"+stage+"-questions"]:
                    if q["world"] is not None:
                        q["question"]=rewrite(q["question"])
        for q in data[f+"-lessons"]:
            q["question"]=rewrite(q["question"])
    return data


def prepare(folder):
    files=revised()
    check(manifest(files)==json.loads(PIN.read_bytes()),"v2 hashes")
    folder.mkdir(exist_ok=False)
    for k,data in files.items():
        (folder/(k+".json")).write_bytes(encode(data))


def load(folder,key):
    data=(folder/(key+".json")).read_bytes()
    check(sha256(data).hexdigest()==json.loads(PIN.read_bytes())[key],"scope input "+key)
    return json.loads(data)


def diagnostic(questions,book):
    """Fixed 2x2 comparisons on original cases. No rule labels supplied to blind prompts."""
    first=book["worlds"][0]
    q=min((q for q in questions if q["pair"] and q["world"]==first),key=lambda q:q["key"])
    foreign,=[x for x in questions if x["kind"]=="foreign"]
    unruled,=[x for x in questions if x["kind"]=="unruled"]
    for arm,row in (("blind",q),("blind",foreign),("blind",unruled),("dialogue",foreign)):
        for s,fmt in ((False,False),(False,True),(True,False),(True,True)):
            updated=dict(row,question=rewrite(row["question"],s,fmt))
            yield dict(arm=arm,key=row["key"],scope=s,format=fmt,
                       messages=messages(updated,arm,book,{},s))


if __name__=="__main__":
    prepare(Path(sys.argv[1]))
