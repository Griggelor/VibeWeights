"""Descriptive decomposition only. Never changes the decision in pt02_score."""
from collections import Counter
from pt02_data import FAMILIES, check, encode
from pt02_preflight import ARMS
from check_pt02 import DIRECTORY, read, verify


def summarize(directory,f):
    scores=read(directory,"evaluation")["scores"]
    rows=read(directory,"report")["rows"]
    unique={}
    counts={}
    for arm in ARMS:
        rec=scores[arm]
        c=Counter()
        for row in rows:
            if "scope" in row or row["arm"]!=arm:
                continue
            key=row["key"]
            d=rec["details"][key]
            if not d["terminated"]:
                kind="unfinished"
            elif d["ok"]:
                kind="exact"
            elif d["actual"].strip().casefold()==d["expected"].casefold()+".":
                kind="period"
            else:
                kind="other"
            c[kind]+=1
            prev=unique.setdefault(encode(row["messages"]),kind)
            check(prev==kind, "ambiguous expected value")
        counts[arm]=dict(c)
    return dict(by_arm=counts, unique=dict(Counter(unique.values())))


if __name__=="__main__":
    verify()
    for f in FAMILIES:
        print(f,summarize(DIRECTORY/("pt02_preflight-"+f),f))
