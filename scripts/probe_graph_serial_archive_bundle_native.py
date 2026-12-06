"""Native restart from only the four actual sealed bundles; repeat dev190 cohort."""
import argparse,hashlib,json
from pathlib import Path
from unittest.mock import patch
import torch

from vibeweights.evolution_checkpoint import read_checkpoint
from vibeweights.serial_archive_bundle import restore_portable_archive
from vibeweights.serial_archive_restore import restore_archived
from vibeweights.social_serial_context import ArchivedContextWspPeer
from vibeweights.coalition import Cooperation
from vibeweights import managed_serial_application as managed
from vibeweights.qwen3_fragments import _hash,_write
from probe_graph_serial_archive_restore import PINS,retained_constructor_match
from probe_graph_serial_archive import VERIFIER,metric
from probe_graph_serial_selection_readback import oracle_for,dbpin,require

DATA="3613bf5fe0fe2cebaa6a86c756bc902e7e1980c7c634f009d4bb708964696f1e"
BUNDLES={
    "paired-redundant-archive-a":"8cbce44b5eb5db9b601e53cdbc4d7017364011224c801c799f0df556012881f0",
    "paired-redundant-archive-b":"f0fb14a806752f74b6793e338351532e831b99d5b4d152e430d9ebbea6b73164",
    "swapped-redundant-archive-a":"c86be27cb30c43061e0b92133dd2ee6df7ae5b10bacd056207bfdf4f28788cdf",
    "swapped-redundant-archive-b":"2e447823e76f692e4dd93d45924da5b6e48941a8b4bf44f38b6a24e8823bc960"}


def oracle(payload):return oracle_for(payload)[0]


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--bundles",type=Path,required=True)
    p.add_argument("--fixtures",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    root=a.output.resolve();root.mkdir(parents=True,exist_ok=False);torch.set_num_threads(2)
    data=json.loads(a.fixtures.read_text());prior=json.loads((a.bundles/"report.json").read_text())
    require(_hash(data)==DATA and len(data)==40 and prior["portable_pass"] and prior["sources"]==4,
        "portable native exact registered cohort and sealed evidence")
    _write(root/"fixtures.json",data);results={};records={};gates={}
    for session,owners in PINS.items():
        for owner,pin in owners.items():
            key=f"{session}-archive-{owner}";print("portable native",key,flush=True)
            path=a.bundles/f"{key}.zip";sha=BUNDLES[key];mf,_=read_checkpoint(path,expected_sha256=sha)
            meta=mf["metadata"];require(meta["checkpoint_sha256"]==pin and meta["state"]["archived"]==[owner]
                and prior["results"][key]["bundle_sha256"]==sha,"portable native original pin")
            output=root/key;retained=[r for r in meta["materials"] if r["id"]!=owner]
            cap=sum(r["bytes"] for r in retained);material=(output/"material").resolve()
            gp=[];ws=[];bs=[];os=[]
            G,W,B=managed.GraphNativeCore,managed.LoopedParityCore,managed.Stitch
            P=managed.ContextWspPeer.__init__
            def graph(path,*args,**kw):gp.append(Path(path).resolve());return G(path,*args,**kw)
            def receiver(path,*args,**kw):
                result=W(path,*args,**kw);ws.append((Path(path).resolve(),result));return result
            def bridge(path,*args,**kw):
                result=B(path,*args,**kw);bs.append((Path(path).resolve(),result));return result
            def peer(self,id,receiver,bridge):
                P(self,id,receiver,bridge);os.append((id,receiver,bridge))
            app=None
            try:
                with patch.object(managed,"GraphNativeCore",graph),patch.object(managed,"LoopedParityCore",receiver),patch.object(managed,"Stitch",bridge),patch.object(managed.ContextWspPeer,"__init__",peer):
                    app=restore_portable_archive(path,sha,output,oracle_factory=oracle,oracle_id="archive189",
                        verifier_sha256=VERIFIER,weight_budget_bytes=cap)
                resource=app.resources()
                require(gp==[(material/r["root"]).resolve() for r in retained if r["kind"]=="graph"]
                    and retained_constructor_match(material,retained,owner,ws,bs,os)
                    and all(app.pop.cores[k].receiver is w and app.pop.cores[k].bridge is b for k,w,b in os),
                    "portable native retained-only constructors")
                require(type(app.pop.cores[owner]) is ArchivedContextWspPeer and resource["resident_bytes"]==cap
                    and resource["owners"][owner]==0,"portable native residency")
                source=Cooperation(output/"source.sqlite");audit=Cooperation(output/"audit.sqlite")
                try:before=(dbpin(source),dbpin(audit))
                finally:source.close();audit.close()
                g={"retained_only":True,"original_checkpoint":app.checkpoint()==pin,
                    "historical_replay":app.replay("archive189-0")["historical"]}
                rows=[]
                for i,row in enumerate(data):
                    v,x=oracle_for(row["payload"]);require(x==row["expected"],"portable native independent label")
                    out=app.run(f"restore190-{i}",row["payload"],v,seed=i);rr=out["receipt"]
                    require(owner not in rr["members"] and not rr.get("selection_exclusions")
                        and app.resources()["owners"][owner]==0,"portable native actual eligibility")
                    rows.append({**metric(rr,row),"receipt_sha256":out["receipt_sha256"]})
                newpin=app.checkpoint();g["fresh_retention"]=all(x["correct"] for x in rows)
                g["fresh_work"]=sum(x["native_forwards"] for x in rows)==128 and sum(x["owner_steps"] for x in rows)==128
                g["advanced_checkpoint"]=newpin!=pin;g["release"]=app.release()["resident_bytes"]==0
                source=Cooperation(output/"source.sqlite");audit=Cooperation(output/"audit.sqlite")
                try:g["evidence_immutable"]=before==(dbpin(source),dbpin(audit))
                finally:source.close();audit.close()
                g["bundle_immutable"]=hashlib.sha256(path.read_bytes()).hexdigest()==sha
                results[key]={"checkpoint":newpin,"prior_checkpoint":pin,"resources":resource,
                    "correct":sum(x["correct"] for x in rows),"native_forwards":sum(x["native_forwards"] for x in rows),
                    "owner_steps":sum(x["owner_steps"] for x in rows),"constructed":{"graph":len(gp),"receiver":len(ws),"bridge":len(bs)}}
                records[key]=rows;gates[key]=g
            finally:
                if app is not None:
                    if not app.closed:app.release()
                    app.cooperation.close()
    out={"status":"COMPLETED","contract":"serial-portable-native-probe-v1","sources":4,"cases":40,"episodes":160,
        "dataset_sha256":DATA,"records_sha256":_hash(records),"results":results,"gates":gates,
        "portable_native_pass":all(all(g.values()) for g in gates.values()),
        "scope":"exact dev190 cohort reproduction from actual sealed bundles, not fresh independent structures or new selection authority"}
    _write(root/"records.json",records);_write(root/"report.json",out);print(json.dumps(out,indent=2))


if __name__=="__main__":main()
