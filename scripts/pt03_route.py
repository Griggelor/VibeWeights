"""Persist a two-turn confirmed conversation and plan each response before generation."""
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import sys
from persistence_lab_01 import open_app,propose_adopt
from vibeweights.scoped_selection import parse_rule
from vibeweights.scoped_answer import respond
from pt03_material import check,encode,load,ORDERS,STATES


def adopt(app,text,expected=None):
    world,subject,_=parse_rule(text)
    return propose_adopt(app,world,dict(subject=subject,relation="rule",value=text),expected=expected)


def snapshot(folder,questions):
    trace=[]
    with open_app(folder) as app:
        for question in questions:
            records=[]
            request=respond(app,question,lambda text:dict(prompt=text),records.append)
            check(len(records)==1,"one selection before response")
            trace.append(dict(question=question,choice=records[0],request=request))
    return trace


def order(dialogue,reverse):
    rules=list(dialogue["rules"])
    if reverse:
        rules.reverse()
    change=dialogue["correction"]
    world,subject,_=parse_rule(change)
    key=dict(subject=subject,relation="rule")
    with TemporaryDirectory(prefix="pt03-") as tmp:
        folder=Path(tmp)
        with open_app(folder) as app:
            ids={}
            for text in rules:
                k=parse_rule(text)[:2]
                check(k not in ids,"duplicate scope")
                ids[k]=adopt(app,text)
            prior=ids[world,subject]
            # Pending contradictory value and a distractor under a different relation.
            pending=app.semantic_fact(change,action="propose",world=world,
                                      fact=dict(**key,value=change),expected=prior,session="pending")
            check(pending["status"]=="HYPOTHESIS" and not pending["verified"],"proposal")
            propose_adopt(app,world,dict(subject=subject,relation="noise",value=change))
        initial=snapshot(folder,dialogue["questions"])
        with open_app(folder) as app:
            approved=app.semantic_fact("I confirm this correction.",action="adopt",world=world,
                                      proposal_id=pending["record"],expected=prior,session="pending")
            check(approved["status"]=="SCOPED_ASSUMPTION","confirmed correction")
            current=approved["record"]
        corrected=snapshot(folder,dialogue["questions"])
        with open_app(folder) as app:
            response=app.semantic_fact("Withdraw the corrected rule.",action="withdraw",world=world,
                                       query=key,expected=current,session="withdraw")
            check(response["status"]=="WITHDRAWN","withdrawal")
        withdrawn=snapshot(folder,dialogue["questions"])
    return dict(zip(STATES,(initial,corrected,withdrawn),strict=True))


def plan(dialogue):
    return {key:order(dialogue,key=="ba") for key in ORDERS}


if __name__=="__main__":
    f=sys.argv[1]
    result=Path("result")
    result.mkdir(exist_ok=False)
    (result/"routes.json").write_bytes(encode(plan(load(Path("cohort"),f+"-dialogue"))))
