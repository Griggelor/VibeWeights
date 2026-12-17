"""Native local-status prompt comparison on fresh authorized synthetic evidence."""
import argparse,hashlib,json
from pathlib import Path
from vibeweights.dialogue_learning import pin,require
from probe_native_bootstrap_comparison import load_candidate,model_hash
from probe_native_private_observation_reception import PARENT,setup
from probe_scoped_causal_learning import generate
from cohort_local_evidence_state import CONTRACT,OWNERS,WORLDS,ARMS,LIMIT,cohort,inputs,prompt,readout,summarize

def run(world,expected=None):
    m,t,info=load_candidate("phi",offline=True,expected=expected)
    require(model_hash(m)==PARENT==info["state_sha256"],"exact frozen Phi parent")
    tasks=cohort(world);rows=[]
    for q in tasks:
        states={o:inputs(q,o)[0] for o in OWNERS}
        require(states[OWNERS[0]]==states[OWNERS[1]],"local order invariance")
        arms={}
        for arm in ARMS:
            prompts={o:prompt(q,o,arm) for o in OWNERS}
            answers={o:generate(m,t,info,prompts[o],limit=LIMIT) for o in OWNERS}
            arms[arm]=dict(answers=answers,readout=readout(q,answers),prompt_sha256={o:pin(p) for o,p in prompts.items()})
        rows.append(dict(id=q["id"],kind=q["kind"],local_states=states,arms=arms))
    require(model_hash(m)==PARENT,"unchanged native parent")
    return dict(contract=CONTRACT,status="COMPLETED",world=world,source=info,cohort_sha256=pin(tasks),rows=rows,
        totals=summarize(rows),native_calls=4*len(tasks),training_steps=0,equal_output_token_cap=LIMIT,
        same_public_records=True,actual_prompt_compute_matched=False,synthetic_tiers_not_authenticated=True,
        no_private_material=True,no_central_assignment=True,no_final_answer_selector=True,
        learned_policy=False,admission=False)

def dump(p,v):p.write_bytes((json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--phase",choices=("download-model","run","cold"),required=True)
    p.add_argument("--world",choices=WORLDS);p.add_argument("--output",type=Path);a=p.parse_args()
    setup()
    if a.phase=="download-model":load_candidate("phi")
    elif a.phase=="run":
        a.output.mkdir(parents=True,exist_ok=False);dump(a.output/"report.json",run(a.world))
    else:
        f=a.output/"report.json";old=json.loads(f.read_bytes());new=run(a.world,old["source"])
        require(new==old,"independent actual native cold")
        dump(a.output/"cold.json",dict(status="COLD_EXACT",report_sha256=hashlib.sha256(f.read_bytes()).hexdigest(),
            native_calls=new["native_calls"],native_outputs_regenerated=True,admission=False))
