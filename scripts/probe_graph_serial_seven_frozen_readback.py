"""Full application readback candidate: separate seven-owner frozen diagnostic.

Restore the real six-owner source using the existing readback chain. Require
the exact original qualified seventh material, no substitute training.
No writes to population history, no social-head learning, no admission.
"""
import json,tempfile,zipfile
from pathlib import Path
from vibeweights.factory import digest
from vibeweights.qwen3_fragments import _hash
from vibeweights.serial_persistent_runtime import _head_pin
from vibeweights.serial_temporal_readout import TemporalCandidate
from vibeweights.serial_temporal_peer import (TemporalSkillPeer,NEW_OWNER,SELECTED,SEAL,QUALIFICATION,
                                              plan,expanded_heads)
from vibeweights.serial_seven_frozen_diagnostic import CONTRACT,BUDGET,inspect_groups
from vibeweights.serial_frozen_shortest_baseline import assess
from probe_graph_serial_temporal_peer_local import MATERIAL,TOPOLOGY,ROWS,refusal
from probe_graph_serial_frozen_shortest_baseline import diagnose
from probe_graph_serial_shortest_ingress import restore_readback
from probe_graph_serial_six_continuation import main
from probe_graph_serial_selection_readback import require

HEAD_PIN="617466b0f827b4c6660794c9d92fc132e5efba1d9a828613329ba0e8073098d5"
PROJECTED="23216c66e73163db1db47e5a51e9bf1f73661fea0ef4a70e9594528807584e5d"
PEER="30ab501658da6e6678e673bf5cdd170896ea7a9af86a47aacabfc0bbeb436949"

def measure(a,prior,view,old,data,baseline,*,after=None):
    require(digest(a.temporal_material_zip)==MATERIAL and digest(a.topology_evidence_zip)==TOPOLOGY,
            "seven exact local material and topology evidence")
    with zipfile.ZipFile(a.topology_evidence_zip) as z:
        proof=json.loads(z.read("qualified/report.json"));rows=json.loads(z.read("cohort/held.json"))
    require(_hash(proof)==QUALIFICATION and _hash(rows)==ROWS and len(rows)==158,
            "seven exact actual qualification cases")
    with tempfile.TemporaryDirectory(prefix="dev232-seven-") as tmp:
        path=Path(tmp)
        with zipfile.ZipFile(a.temporal_material_zip) as z:
            seal=json.loads(z.read("staged/seal.json"))
            for f in ("manifest.json","weights.safetensors"):
                (path/f).write_bytes(z.read("staged/candidates/227001-trained/"+f))
        require(_hash(seal)==SEAL,"seven exact original material seal")
        child=TemporalCandidate(path,expected_sha256=SELECTED)
        try:
            peer=TemporalSkillPeer(NEW_OWNER,child,proof,seal)
            require(peer.artifact_sha256==PEER and len(old)==6 and NEW_OWNER not in old
                    and {o:p.artifact_sha256 for o,p in old.items()}==baseline["owners"]
                    and _head_pin(prior.current_heads)==HEAD_PIN,"seven exact source identities")
            # Full source preparation is already verified by diagnose(), which
            # loaded all six actual materials and verified owned weight bytes.
            require(891496+sum(t.numel()*t.element_size() for t in child.t.values())==991072<=1048576,
                    "seven actual independent material bytes")
            original=old["g"].core._kernel.t
            require(all(child.t[k].data_ptr()!=v.data_ptr() for k,v in original.items()),
                    "seven actual independent storage")
            peers={**old,NEW_OWNER:peer};heads=expanded_heads(prior.current_heads,old)
            require(_head_pin(heads)==PROJECTED,"seven exact projected neutral heads")
            registry=view.event["registry"];payloads=[r["payload"] for r in rows]+[r["payload"] for r in prior.rows]
            args={"old_owners":baseline["owners"],"old_heads_sha256":HEAD_PIN,"weight_budget_bytes":1048576}
            refused=refusal(lambda:plan(peers,prior.current_heads,registry,payloads,
                                  episode_budget=baseline["budget"],**args),"diagnostic budget insufficient")
            staging=plan(peers,prior.current_heads,registry,payloads,episode_budget=BUDGET,**args)
            # Fixed prior paired diagnostic, no held-driven choice or new skill claim.
            pair=min(r["pair_id"] for r in rows if r["pair_id"] is not None)
            cases=[r for r in rows if r["pair_id"]==pair]
            require(len(cases)==2 and len(prior.rows)==8,"seven repeated diagnostics")
            schedule={**{f"new-{i}":_hash(r["payload"]) for i,r in enumerate(cases)},
                      **{f"old-{i}":_hash(r["payload"]) for i,r in enumerate(prior.rows)}}
            grant={"contract":CONTRACT,"owners":staging["owners"],"heads_sha256":PROJECTED,
                   "revision_sha256":view.pin,"prior_checkpoint_sha256":baseline["prior_checkpoint_sha256"],
                   "encoder_sha256":view.event["impulse_sha256"],"budget":BUDGET,"schedule":schedule,
                   "experiment_population_sha256":_hash([CONTRACT,baseline["population_sha256"],view.pin,staging["owners"],PROJECTED]),
                   "staging_sha256":_hash(staging),"learning_authorized":False,
                   "population_episode_authorized":False,"admission_authorized":False}
            records=[];controls=[]
            for i,r in enumerate(cases):
                y=float(2*r["expected"]-1)
                result=inspect_groups(peers,heads,registry,r["payload"],episode=f"new-{i}",grant=grant)
                records.append(assess(result,lambda v,y=y:(v==(y,),float(v[0]==y))))
            for i,r in enumerate(prior.rows):
                result=inspect_groups(peers,heads,registry,r["payload"],episode=f"old-{i}",grant=grant)
                controls.append(assess(result,prior.verifier(r["episode"],r["payload"])))
            # The new peer must be the causal difference under every forced
            # new-input intervention, and must not affect old coalitions.
            new_ok=all(all(a["verified"] and a["candidate"] in (-1.,1.) if NEW_OWNER in a["members"]
                           else a["candidate"]==0. and not a["verified"] for a in r["attempts"])
                       and not r["self_activated"] and r["actual"]["native_forwards"]==704 for r in records)
            def same_old(r):
                base={tuple(a["members"]):a for a in r["attempts"] if NEW_OWNER not in a["members"]}
                for a in r["attempts"]:
                    if NEW_OWNER not in a["members"]:continue
                    b=base[tuple(o for o in a["members"] if o!=NEW_OWNER)]
                    if not (a["contributions"][NEW_OWNER]==0. and a["candidate"]==b["candidate"]
                            and a["verified"]==b["verified"] and all(a["usage"][k]==b["usage"][k]
                            for k in ("native_forwards","buffer_bytes","activation_bytes","events"))):return False
                return True
            gates={"inherited_budget_refused":refused,"new_exact_forced_causal":new_ok,
                   "old_coalitions_unchanged":all(same_old(r) for r in controls),
                   "positive_old_native_control":any(r["actual"]["native_forwards"]>0 for r in controls),
                   "all_groups":all(len(r["attempts"])==128 for r in records+controls),
                   "all_heads_unchanged":_head_pin(heads)==PROJECTED and _head_pin(prior.current_heads)==HEAD_PIN}
            require(all(gates.values()),"seven actual frozen diagnostic gates")
            peer.ready()
            evidence={"new":records,"old":controls}
            report={"contract":"actual-seven-frozen-readback-v1","status":"COMPLETED","measurement_pass":True,
                    "gates":gates,"grant":grant,"grant_sha256":_hash(grant),"staging":staging,
                    "records_sha256":_hash(evidence),"repeated_new_cases":2,"repeated_old_cases":8,
                    "subset_attempts":1280,"actual_population_episodes":0,
                    "learning_authorized":False,"admission_authorized":False,
                    "full_application_readback":True,"natural_assimilation_established":False}
            if after is not None:return after(a,prior,view,peers,heads,report,evidence)
            return report,evidence
        finally:child.t.clear()

if __name__=="__main__":
    main(readback=lambda a,p,d:restore_readback(a,p,d,
         after=lambda a,p,c,t,r:diagnose(a,p,c,t,r,after=measure)))
