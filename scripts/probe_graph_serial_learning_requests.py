"""Actual local learning bids from the measured dev197 exposure receipts."""
import argparse,json
from pathlib import Path
from unittest.mock import patch

from vibeweights.coalition import Cooperation
from vibeweights.qwen3_fragments import _hash,_write
from vibeweights.serial_learning_requests import plan_learning_requests
from vibeweights.reachability_protocol import decode,bfs_distances
from vibeweights import managed_serial_application as managed
from probe_graph_serial_selection_readback import dbpin,refusal,require
from probe_graph_serial_reactivation_restore import AUTH

DATA="0b79153df72609617c002d1269e3e2c4e7406334f720295895392ac0b25105f4"
RECORDS="2704fd1dda838fdc22c47b82bda4d54eb8377aec2dfc2ca456faeba106900ed0"
PINS={
"paired-redundant-archive-a":("5b2c7d95b226abeec7b1904e400eaf3f4407353f6a5390fa01a109b1e2010bd2","4d0806a921339badce5d2f64ab5694e3d7408d142c33a1afb15ec59a0422ebeb"),
"paired-redundant-archive-b":("899ae62295fe349a31ce6dcc3fe20a1cb8f75a98d56f29446bc8964724b7e892","c4c338b8ffa2f72add79666b93e291d8ee0383faef325bc1f21ab4924ba75cbd"),
"swapped-redundant-archive-a":("7b620660def4954c1da91e1922bdacbed14360c65bb194a0a62042fdfc9f3773","cc07c320251dfc5fc9e711fa7e621d8fd4d470aaf58ce66deacef9e51575ef71"),
"swapped-redundant-archive-b":("c277c7790e0fcba7db7b2b780ee193b589ce510b1e871c65379f86c5243c200e","76cb2524b7e67db88b981dced86fb2b88a29952e69c99aec89236ab56e6ecba4")}
TEACHER=_hash(["reference-teacher-bfs-majority-v1",23])
CHECKER=_hash(["reference-checker-fixed-point-majority-v1",23])


def teach(p):
    # External teaching service, not a population/task-to-owner router.
    if p[0]!=23:return None
    n,e,s,_=decode(p[1:]);return int(2*len(bfs_distances(n,e,s))>n)


def check(p,y):
    if p[0]!=23:return False
    n,e,s,_=decode(p[1:]);seen={s}
    for _ in range(n):
        nxt=seen|{v for u,v in e if u in seen}
        if nxt==seen:break
        seen=nxt
    return y==int(2*len(seen)>n)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--opportunities",type=Path,required=True);p.add_argument("--output",type=Path,required=True)
    a=p.parse_args();root=a.output.resolve();root.mkdir(parents=True,exist_ok=False)
    def load(name):return json.loads((a.opportunities/name).read_text())
    report=load("report.json");fixtures=load("fixtures.json");records=load("records.json")
    require(report["opportunity_pass"] and report["dataset_sha256"]==_hash(fixtures)==DATA
        and report["records_sha256"]==_hash(records)==RECORDS and set(report["results"])==set(PINS),
        "learning exact actual exposure evidence")
    gates={};results={}
    for key,(pin,planpin) in PINS.items():
        print("learning request",key,flush=True)
        op=load(f"{key}-plan.json")
        require(op["checkpoint"]==pin and op["authorization_sha256"]==AUTH[key] and _hash(op)==planpin
            and report["results"][key]["plan_sha256"]==planpin,"learning exact measured opportunity")
        host=Cooperation(a.opportunities/f"{key}.sqlite")
        try:
            before=dbpin(host)
            seen=[]
            def teacher(payload):seen.append(payload);return teach(payload)
            opts={"opportunity_sha256":planpin,"teacher":teacher,"checker":check,"teacher_id":"teacher198-bfs",
                "checker_id":"checker198-closure","teacher_sha256":TEACHER,"checker_sha256":CHECKER,
                "seed":198101,"max_requests":1,"max_teacher_cases":48,"max_child_weight_bytes":99232}
            def run(plan=op,**kw):return plan_learning_requests(host,plan,**{**opts,**kw})
            with patch.object(managed,"GraphNativeCore",side_effect=AssertionError("unexpected native graph construction")),patch.object(managed,"LoopedParityCore",side_effect=AssertionError("unexpected native receiver construction")),patch.object(managed,"Stitch",side_effect=AssertionError("unexpected bridge construction")):
                q=run();actual_calls=list(seen);seen.clear()
                assessments={x["context"]:x for x in q["assessments"]}
                require(len(q["bids"])==1,"learning one compatible bid")
                b=q["bids"][0]
                zero=run(max_requests=0);low=run(max_child_weight_bytes=99231);short=run(max_teacher_cases=47)
                none=run(teacher=lambda p:None)
                forged={**op,"chosen":[]}
                cg={"current_exact_determinism":q==run(),
                    "opaque_never_sent":len(actual_calls)==16 and all(p[0]==23 for p in actual_calls)
                        and assessments[98]["compatible_structures"]==0 and not assessments[98]["teaching_available"],
                    "verified_balanced_teaching":assessments[23]["compatible_structures"]==16
                        and assessments[23]["verified_demonstrations"]==16 and assessments[23]["class_counts"]=={"0":8,"1":8}
                        and assessments[23]["teaching_available"],
                    "own_experience":len(b["own_experience"])>=8 and b["parent"]["kind"]=="graph",
                    "local_request":b["context"]==23 and q["chosen"]==[b["id"]] and b["required_child_bytes"]==99232
                        and b["requested_teacher_cases"]==48 and b["requested_held_cases"]==32,
                    "capacity_refused":not zero["chosen"] and not low["chosen"] and not short["chosen"]
                        and zero["bids"]==low["bids"]==short["bids"]==q["bids"],
                    "no_teaching_no_bid":not none["bids"] and not none["chosen"],
                    "disagreement_refused":refusal(lambda:run(teacher=lambda p:1-teach(p)),"independent teacher disagreement"),
                    "forged_pin_refused":refusal(lambda:run(forged),"opportunity pin"),
                    "repinned_forgery_refused":refusal(lambda:run(forged,opportunity_sha256=_hash(forged)),"exact opportunity"),
                    "stale_refused":refusal(lambda:run({**op,"checkpoint":report["results"][key]["prior_checkpoint"]},
                        opportunity_sha256=_hash({**op,"checkpoint":report["results"][key]["prior_checkpoint"]})),"stale checkpoint"),
                    "no_authority":not q["learning_authorized"] and not q["admission_authorized"]
                        and not b["learning_authorized"] and not b["admission_authorized"],
                    "source_immutable":before==dbpin(host)}
            _write(root/f"{key}-learning.json",q)
            results[key]={"plan_sha256":_hash(q),"checkpoint":pin,"opportunity_sha256":planpin,
                "bid":b,"chosen":q["chosen"],"assessments":q["assessments"]}
            gates[key]=cg
        finally:host.close()
    out={"status":"COMPLETED","contract":"serial-learning-request-probe-v1","sources":4,
        "requests":sum(len(r["chosen"]) for r in results.values()),"new_native_episodes":0,
        "source_records_sha256":RECORDS,"results":results,"gates":gates,
        "learning_request_pass":all(all(g.values()) for g in gates.values()),
        "scope":"service-assisted local experimental bids, no training or production admission"}
    _write(root/"report.json",out);print(json.dumps(out,indent=2))


if __name__=="__main__":main()
