"""Seal/stage real dev189 archive snapshots without allocating native tensors."""
import argparse,json
from pathlib import Path
from unittest.mock import patch
from vibeweights.coalition import Cooperation
from vibeweights.evolution_checkpoint import read_checkpoint,write_checkpoint
from vibeweights.serial_archive_bundle import seal_archive_bundle,stage_archive_bundle,DBS
from vibeweights.qwen3_fragments import _hash,_write
from vibeweights import managed_serial_application as managed
from probe_graph_serial_selection_readback import SOURCE_DATA,SOURCE_RECORDS,DATA,RECORDS,COHORT,oracle_for,refusal,dbpin,require
from probe_graph_serial_archive_restore import ARCHIVE_DATA,ARCHIVE_RECORDS,PINS


def oracle(payload):return oracle_for(payload)[0]


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--source",type=Path,required=True)
    p.add_argument("--selection",type=Path,required=True);p.add_argument("--archive",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    root=a.output.resolve();root.mkdir(parents=True,exist_ok=False)
    learning=a.source/"serial-new-owner";admission=a.source/"serial-admission";sel=a.selection
    old=json.loads((learning/"fixtures.json").read_text());oldpins=json.loads((learning/"records.json").read_text())
    data=json.loads((sel/"fixtures.json").read_text());pins=json.loads((sel/"records.json").read_text())
    af=json.loads((a.archive/"fixtures.json").read_text());ar=json.loads((a.archive/"records.json").read_text())
    report=json.loads((a.archive/"report.json").read_text())
    require(_hash(old)==SOURCE_DATA and _hash(oldpins)==SOURCE_RECORDS and _hash(data)==DATA and _hash(pins)==RECORDS
        and _hash(af)==ARCHIVE_DATA and _hash(ar)==ARCHIVE_RECORDS and report["archive_pass"],"portable exact upstream evidence")
    cases=[]
    for r in data:
        v,x=oracle_for(r["payload"]);require(x==r["expected"],"portable independent oracle")
        cases.append({"family":r["family"],"payload":r["payload"],"oracle":v})
    gates={};results={}
    for session,owners in PINS.items():
        source=Cooperation(learning/f"{session}-inactive.sqlite");audit=Cooperation(sel/f"{session}-inactive.sqlite")
        try:
            for owner,pin in owners.items():
                key=f"{session}-archive-{owner}";print("portable",key,flush=True)
                require(report["results"][session]["owners"][owner]["checkpoint"]==pin,"portable exact checkpoint")
                pop=Cooperation(a.archive/f"{key}.sqlite")
                try:
                    before=[dbpin(x) for x in (pop,source,audit)]
                    out=root/f"{key}.zip";stage=root/f"{key}-staged"
                    with patch.object(managed,"GraphNativeCore",side_effect=AssertionError("unexpected graph construction")),                         patch.object(managed,"LoopedParityCore",side_effect=AssertionError("unexpected receiver construction")),                         patch.object(managed,"Stitch",side_effect=AssertionError("unexpected bridge construction")):
                        sealed=seal_archive_bundle(pop,session,pin,out,source=source,audit=audit,cases=cases,
                            evidence_oracle_id="selection187",material_root=admission)
                        sha=sealed["sha256"];m=stage_archive_bundle(out,sha,stage,oracle_factory=oracle)
                        g={"exact_staged_metadata":m==sealed["metadata"],"original_checkpoint":m["checkpoint_sha256"]==pin,
                           "wrong_outer_pin_refused":refusal(lambda:stage_archive_bundle(out,"0"*64,root/"bad",oracle_factory=oracle),"digest"),
                           "wrong_oracle_refused":refusal(lambda:stage_archive_bundle(out,sha,root/"bad",oracle_factory=lambda p:lambda x:(False,-1.)),"independent assessment")}
                        require(not (root/"bad").exists(),"portable failed stage not published")
                        mf,files=read_checkpoint(out,expected_sha256=sha)
                        chosen=next(x for x in m["materials"] if x["id"]==owner)
                        name="material/"+chosen["bridge_root"]+"/weights.safetensors"
                        changed=bytearray(files[name]);changed[-1]^=1;files[name]=bytes(changed)
                        tamper=root/f"{key}-tamper.zip";tp=write_checkpoint(tamper,files,mf["metadata"])
                        try:g["repinned_material_tamper_refused"]=refusal(lambda:stage_archive_bundle(tamper,tp,root/"bad",oracle_factory=oracle),"archived bridge pin")
                        finally:tamper.unlink()
                    copies=[Cooperation(stage/n) for n in DBS]
                    try:g["database_contents_exact"]=[dbpin(x) for x in copies]==before
                    finally:
                        for x in copies:x.close()
                    g["source_immutable"]=[dbpin(x) for x in (pop,source,audit)]==before
                    g["no_native_construction"]=True;g["failed_stages_not_published"]=not (root/"bad").exists()
                    import shutil
                    shutil.rmtree(stage)
                    results[key]={"bundle_sha256":sha,"bytes":out.stat().st_size,"checkpoint":pin}
                    gates[key]=g
                finally:pop.close()
        finally:source.close();audit.close()
    out={"status":"COMPLETED","contract":"serial-portable-probe-v1","sources":4,"new_native_episodes":0,
        "results":results,"gates":gates,"portable_pass":all(all(g.values()) for g in gates.values()),
        "scope":"portable actual evidence, no native restore or new selection authority"}
    _write(root/"report.json",out);print(json.dumps(out,indent=2))


if __name__=="__main__":main()
