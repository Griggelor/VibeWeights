"""PT03. Independent fresh objects, old rule texts and unchanged PT02-v2 instructions."""
from hashlib import sha256
import json
from pathlib import Path
import random
import sys
from pt02_data import ROOT, check, encode, manifest, FAMILIES
from scope_pt02 import revised, NAMES

PIN=ROOT/"docs/pt03_manifest.json"
NEW={"kite":"Hemu Hovu Hatu Hibu Hodu Henu Hefu".split(),
     "chest":"Zinu Zaku Zemu Zotu Zefu Zivu Zanu".split()}
STATES=("initial","corrected","withdrawn")
ORDERS=("ab","ba")


def material():
    data=revised()
    result={}
    for f in FAMILIES:
        mapping=dict(zip(NAMES[f],NEW[f],strict=True))
        check(all(n not in str(data) for n in mapping.values()),"fresh names")
        old=data[f+"-preflight-questions"]
        old_targets=data[f+"-preflight-targets"]
        book=data[f+"-rules"]
        rows,targets=[],{}
        for q in old:
            text=q["question"]
            for a,b in mapping.items():
                text=text.replace(a,b)
            k=q["key"]
            pair=mapping.get(q["pair"])
            key=pair+"-"+q["world"] if pair else k
            goal=old_targets[k]
            if k=="capital":
                text="What is the capital of Japan? Give the city name only."
                goal=dict.fromkeys(STATES,"Tokyo")
            if k=="sum":
                text="Add eight and four. Write only the result in English words."
                goal=dict.fromkeys(STATES,"twelve")
            rows.append(dict(q,key=key,pair=pair,question=text))
            targets[key]=goal
        random.Random("pt03/"+f).shuffle(rows)
        check(len({q["question"] for q in rows})==len(rows)==len(targets)==13,"rows")
        # No family, target, type, world metadata or hidden pair key in the selector input.
        result[f+"-dialogue"]=dict(rules=[book["rules"][w] for w in book["worlds"]],
                                  correction=book["correction"],questions=[q["question"] for q in rows])
        result[f+"-oracle"]=dict(rows=rows,targets=targets,book=book)
    return result


def load(folder,key):
    raw=(folder/(key+".json")).read_bytes()
    check(sha256(raw).hexdigest()==json.loads(PIN.read_bytes())[key],"input hash "+key)
    return json.loads(raw)


def prepare(folder):
    files=material()
    check(manifest(files)==json.loads(PIN.read_bytes()),"fixed new material")
    folder.mkdir(exist_ok=False)
    for k,data in files.items():
        (folder/(k+".json")).write_bytes(encode(data))


if __name__=="__main__":
    prepare(Path(sys.argv[1]))
