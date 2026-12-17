"""Actual frozen Phi local public-evidence capability experiment.
Same public records and initial responses; no central final selector, no fit.
"""
import argparse,json,hashlib
from pathlib import Path
from vibeweights.dialogue_learning import pin,require
from probe_native_bootstrap_comparison import load_candidate,model_hash
from probe_native_private_observation_reception import PARENT,setup
from probe_scoped_causal_learning import generate
from cohort_public_evidence_reconsideration import CONTRACT,OWNERS,WORLDS,ARMS,LIMIT,cohort,first_prompt,second_prompt,readout,summarize

def run(world,expected=None):
    m,t,info=load_candidate("phi",offline=True,expected=expected)
    require(model_hash(m)==PARENT==info["state_sha256"],"exact frozen Phi parent")
    tasks=cohort(world);rows=[]
    for q in tasks:
        first={o:generate(m,t,info,first_prompt(q,o),limit=LIMIT) for o in OWNERS}
        arms={"initial":dict(answers=first,readout=readout(q,first))}
        for arm in ARMS:
            prompts={o:second_prompt(q,o,first,arm) for o in OWNERS}
            answers={o:generate(m,t,info,prompts[o],limit=LIMIT) for o in OWNERS}
            arms[arm]=dict(answers=answers,readout=readout(q,answers),prompt_sha256={o:pin(p) for o,p in prompts.items()})
        rows.append(dict(id=q["id"],kind=q["kind"],arms=arms))
    require(model_hash(m)==PARENT,"unchanged native parent")
    calls=6*len(tasks)
    return dict(contract=CONTRACT,status="COMPLETED",world=world,source=info,cohort_sha256=pin(tasks),rows=rows,
        totals=summarize(rows),native_calls=calls,training_steps=0,
        same_public_records_and_initial_responses=True,equal_output_token_cap=LIMIT,
        actual_prompt_compute_matched=False,synthetic_provenance_not_cryptographic=True,
        no_private_material=True,no_central_assignment=True,no_final_answer_selector=True,
        learned_policy=False,admission=False)

def dump(p,v):p.write_bytes((json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--phase",choices=("download-model","run","cold"),required=True)
    p.add_argument("--world",choices=WORLDS);p.add_argument("--output",type=Path);a=p.parse_args()
    setup()
    if a.phase=="download-model":load_candidate("phi")
    elif a.phase=="run":
        a.output.mkdir(parents=True,exist_ok=False)
        dump(a.output/"report.json",run(a.world))
    else:
        f=a.output/"report.json";old=json.loads(f.read_bytes());new=run(a.world,old["source"])
        require(new==old,"independent actual native cold")
        dump(a.output/"cold.json",dict(status="COLD_EXACT",report_sha256=hashlib.sha256(f.read_bytes()).hexdigest(),
            native_calls=new["native_calls"],native_outputs_regenerated=True,admission=False))
