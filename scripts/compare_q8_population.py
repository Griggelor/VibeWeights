"""Matched diagnostic comparison; never promotes a Q8 candidate."""
import argparse
import json
from pathlib import Path

def compare(fp,q):
    if fp["precision"]!="FP32" or q["precision"]!="Q8" or fp["device"]!=q["device"]:
        raise ValueError("matched precision and device required")
    if not q["required_bytes"]<fp["required_bytes"]:raise ValueError("Q8 persistent reduction missing")
    a,b=fp["retention_diagnostic"],q["retention_diagnostic"]
    if len(a)!=12 or len(b)!=12:raise ValueError("missing predeclared cases")
    rows=[]
    for x,y in zip(a,b):
        if any(x[k]!=y[k] for k in ("case","bits","expected")):raise ValueError("unmatched cases")
        if set(x["contributions"])!=set(y["contributions"]):raise ValueError("unmatched owners")
        if any(x["contributions"][k]!=y["contributions"][k] for k in ("w0","o0")):
            raise ValueError("unmodified experts changed")
        for z in (x,y):
            r=z["response"]
            if r["verified"] and r["output"]!=z["expected"]:raise ValueError("wrong verified release")
        rows.append({"case":x["case"],"fp32_verified":x["response"]["verified"],
                     "q8_verified":y["response"]["verified"],
                     "qwen_contribution_equal":{k:x["contributions"][k]==y["contributions"][k] for k in ("q0","q1")}})
    return {"status":"COMPLETED","scope":"fixed all-active parity diagnostic; not learned Qwen competence or production admission",
            "fp32_bytes":fp["required_bytes"],"q8_bytes":q["required_bytes"],
            "fp32_verified":sum(r["fp32_verified"] for r in rows),"q8_verified":sum(r["q8_verified"] for r in rows),
            "lost_verified":sum(r["fp32_verified"] and not r["q8_verified"] for r in rows),
            "gained_verified":sum(r["q8_verified"] and not r["fp32_verified"] for r in rows),
            "rows":rows}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("fp32",type=Path);p.add_argument("q8",type=Path);p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    result=compare(json.loads(a.fp32.read_text()),json.loads(a.q8.read_text()))
    a.output.write_text(json.dumps(result,indent=2,sort_keys=True)+"\n",encoding="utf-8")
    print(json.dumps(result,indent=2))
if __name__=="__main__":main()
