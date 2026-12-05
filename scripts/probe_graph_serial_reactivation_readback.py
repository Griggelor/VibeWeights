"""Cold recomputation from actual dev191 audit artifacts (no model construction)."""
import argparse,json
from pathlib import Path
from unittest.mock import patch
from vibeweights.coalition import Cooperation
from vibeweights.qwen3_fragments import _hash,_write
from vibeweights.serial_reactivation_readback import read_reactivation_evidence
from vibeweights import managed_serial_application as managed
from probe_graph_serial_reactivation_utility import PINS,RESTORE_DATA,RESTORE_RECORDS,cases_for
from probe_graph_serial_selection_readback import SOURCE_DATA,SOURCE_RECORDS,DATA,RECORDS,refusal,dbpin,require
from probe_graph_serial_archive import VERIFIER


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for n in ("source","selection","restored","reactivation","output"):
        p.add_argument("--"+n,type=Path,required=True)
    p.add_argument("--expected-dataset",required=True);p.add_argument("--expected-records",required=True)
    a=p.parse_args();root=a.output.resolve();root.mkdir(parents=True,exist_ok=False)
    learning=a.source/"serial-new-owner";selection=a.selection
    def load(directory,name):return json.loads((directory/name).read_text())
    old=load(learning,"fixtures.json");oldpins=load(learning,"records.json")
    sel=load(selection,"fixtures.json");selpins=load(selection,"records.json")
    restored=load(a.restored,"fixtures.json");rpins=load(a.restored,"records.json")
    data=load(a.reactivation,"fixtures.json");records=load(a.reactivation,"records.json")
    report=load(a.reactivation,"report.json")
    require(_hash(old)==SOURCE_DATA and _hash(oldpins)==SOURCE_RECORDS
        and _hash(sel)==DATA and _hash(selpins)==RECORDS and _hash(restored)==RESTORE_DATA
        and _hash(rpins)==RESTORE_RECORDS and _hash(data)==report["dataset_sha256"]==a.expected_dataset
        and _hash(records)==report["records_sha256"]==a.expected_records and report["status"]=="COMPLETED"
        and report["contract"]=="serial-reactivation-utility-probe-v1" and report["episodes"]==640,
        "reactivation readback exact actual artifacts")
    cases=cases_for(data);selection_cases=cases_for(sel)
    cohort=_hash([{k:c[k] for k in ("family","payload")} for c in cases]);gates={};results={}
    for session,owners in PINS.items():
        source=Cooperation(learning/f"{session}-inactive.sqlite");sa=Cooperation(selection/f"{session}-inactive.sqlite")
        wrong=Cooperation(learning/f"{session}-empty.sqlite")
        try:
            for owner,checkpoint in owners.items():
                key=f"{session}-archive-{owner}";print("reactivation readback",key,flush=True)
                q=report["results"][key];pin=q["sha256"]
                require(q["report"]["checkpoint_sha256"]==checkpoint and q["report"]["dataset_sha256"]==cohort,
                    "reactivation readback external source/cohort pin")
                live=Cooperation(a.restored/f"{key}.sqlite")
                aa=Cooperation(a.reactivation/f"{key}-retained.sqlite");fa=Cooperation(a.reactivation/f"{key}-full.sqlite")
                try:
                    hosts=(live,source,sa,aa,fa,wrong);before=tuple(dbpin(h) for h in hosts)
                    opts={"checkpoint_sha256":checkpoint,"dataset_sha256":cohort,"selection_cases":selection_cases,
                        "evidence_oracle_id":"selection187","oracle_id":"reactivation191","verifier_sha256":VERIFIER}
                    def run(*,cohort_cases=cases,original=source,archive_audit=aa,full_audit=fa,**kw):
                        return read_reactivation_evidence(live,original,sa,archive_audit,full_audit,session,pin,cohort_cases,
                            **{**opts,**kw})
                    with patch.object(managed,"GraphNativeCore",side_effect=AssertionError("unexpected graph construction")), patch.object(managed,"LoopedParityCore",side_effect=AssertionError("unexpected receiver construction")), patch.object(managed,"Stitch",side_effect=AssertionError("unexpected bridge construction")):
                        got=run();r=q["report"]
                        require(all(got[k]==r[k] for k in ("source","records_sha256","owner","unavailable","actual",
                            "families","total","gates","conditional_resilience_pass","reactivation_authorized","additional_owned_bytes"))
                            and got["records_sha256"]==_hash(records[key]),"reactivation readback exact recomputation")
                        # A negative scientific utility result may also be read back faithfully.
                        cg={"exact_decision":True,"no_authority":not got["reactivation_authorized"],
                            "wrong_checkpoint_refused":refusal(lambda:run(checkpoint_sha256="0"*64),"pinned report"),
                            "wrong_cohort_pin_refused":refusal(lambda:run(dataset_sha256="0"*64),"pinned report"),
                            "reordered_cohort_refused":refusal(lambda:run(cohort_cases=list(reversed(cases))),"independent cohort"),
                            "wrong_source_refused":refusal(lambda:run(original=wrong),"stale source")}
                        altered=list(cases);i=next(i for i,c in enumerate(cases) if c["payload"][0]!=98)
                        altered[i]={**cases[i],"oracle":lambda _: (False,-1.)}
                        cg["wrong_oracle_refused"]=refusal(lambda:run(cohort_cases=altered),"independent assessment")
                        for arm,h,kw in (("archived",aa,"archive_audit"),("restored-normal",fa,"full_audit")):
                            tamper=Cooperation()
                            try:
                                h.db.backup(tamper.db)
                                ep=records[key][0]["arms"][arm]["episode"]
                                tamper.db.execute("UPDATE social_episodes_v1 SET receipt='{}' WHERE session=? AND episode=?",(session,ep))
                                tamper.db.commit()
                                cg[arm+"_tamper_refused"]=refusal(lambda:run(**{kw:tamper}),"episode pin")
                            finally:tamper.close()
                    cg["sources_immutable"]=before==tuple(dbpin(h) for h in hosts)
                    cg["no_native_construction"]=True;gates[key]=cg;results[key]=got
                finally:fa.close();aa.close();live.close()
        finally:wrong.close();sa.close();source.close()
    out={"status":"COMPLETED","contract":"serial-reactivation-readback-probe-v1","sources":4,
        "revalidated_episodes":640,"new_native_episodes":0,"dataset_sha256":cohort,
        "source_records_sha256":a.expected_records,"results":results,"gates":gates,
        "readback_pass":all(all(g.values()) for g in gates.values()),
        "scope":"readback of actual matched utility diagnostics; no new residency transition"}
    _write(root/"report.json",out);print(json.dumps(out,indent=2))


if __name__=="__main__":main()
