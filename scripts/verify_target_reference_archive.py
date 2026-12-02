"""Verify the exact original native reference and CPU suite ZIPs; no extraction."""
import argparse
import json
from pathlib import Path
from verify_research_archive import LIMIT,members,sha

STAGES=("operators","wsp","qwen","olmicro","mixed")

def verify(path,pin):
    with path.open("rb") as f:raw=f.read(LIMIT+1)
    if len(raw)!=pin["bytes"] or len(raw)>LIMIT or sha(raw)!=pin["outer_sha256"]:
        raise ValueError("target reference outer digest mismatch")
    if pin["kind"]=="olmicro-reference":
        files=members(raw,{"reference.json","reference.safetensors"})
        meta=json.loads(files["reference.json"])
        if (sha(files["reference.safetensors"])!=pin["reference_sha256"]
            or meta["reference_sha256"]!=pin["reference_sha256"]
            or meta["cases"]!=[5,31] or meta["atol"]!=2e-5 or meta["rtol"]!=2e-5):
            raise ValueError("original numerical reference identity")
    elif pin["kind"]=="cpu-suite":
        reports={s:("operators.json" if s=="operators" else s+"/report.json") for s in STAGES}
        files=members(raw,{"suite.json",*reports.values(),*(s+".log" for s in STAGES)})
        suite=json.loads(files["suite.json"])
        if (suite["contract"]!="target-device-suite-v1" or suite["status"]!="PASS" or suite["device"]!="cpu"
            or suite["reference_sha256"]!=pin["reference_sha256"] or suite["budget_bytes"]!=2147483648
            or [r["name"] for r in suite["stages"]]!=list(STAGES)):
            raise ValueError("CPU suite identity")
        for r in suite["stages"]:
            name=r["name"]
            if (r["status"]!="PASS" or r["returncode"]!=0 or r["report"]!=reports[name]
                or r["log"]!=name+".log" or sha(files[r["report"]])!=r["report_sha256"]
                or sha(files[r["log"]])!=r["log_sha256"]):
                raise ValueError("CPU suite report/log identity")
        if json.loads(files["olmicro/report.json"])["reference_sha256"]!=pin["reference_sha256"]:
            raise ValueError("CPU suite reference identity")
    else:raise ValueError("unknown archive kind")
    return {"name":path.name,"sha256":sha(raw),"bytes":len(raw),"artifact_id":pin["id"],
            "run":pin["run"],"kind":pin["kind"],"reference_sha256":pin["reference_sha256"]}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--pins",type=Path,required=True);p.add_argument("--directory",type=Path,required=True)
    a=p.parse_args();pins=json.loads(a.pins.read_text(encoding="utf-8"))
    if pins["contract"]!="target-reference-archive-v1" or pins["draft"] is not True:
        raise ValueError("target reference archive contract")
    results=[verify(a.directory/pin["name"],pin) for pin in pins["artifacts"]]
    report={"contract":pins["contract"],"tag":pins["tag"],"target":pins["target"],"assets":results}
    (a.directory/"archive-manifest.json").write_text(json.dumps(report,indent=2,sort_keys=True)+"\n",encoding="utf-8")
    print(json.dumps(report,indent=2));return 0

if __name__=="__main__":raise SystemExit(main())
