"""One independent frozen run. Input contains only chat messages and the checkpoint receipt."""
from pathlib import Path
from hashlib import sha256
import json
import sys
from pt02_preflight import ask
from pt02_score import PARENT
from pt02_data import check,encode


def measure():
    from probe_native_bootstrap_comparison import load_candidate,model_hash
    path=Path("result/prompts.json")
    prompts=json.loads(path.read_bytes())
    source=json.loads(Path("cohort/source.json").read_bytes())
    model,tok,info=load_candidate("phi",offline=True,expected=source)
    check(model_hash(model)==PARENT==info["state_sha256"],"fixed Phi")
    answers=[]
    for i,history in enumerate(prompts):
        answers.append(ask(model,tok,info,history))
        if (i+1)%10==0:
            print(i+1,"of",len(prompts),flush=True)
    check(model_hash(model)==PARENT,"unchanged checkpoint")
    report=dict(contract="pt03-frozen-v1",source=info,prompt_sha256=sha256(path.read_bytes()).hexdigest(),
                answers=answers,native_calls=len(answers),training_steps=0,admission=False)
    Path("result/report.json").write_bytes(encode(report))


if __name__=="__main__":
    from probe_native_bootstrap_comparison import load_candidate
    from probe_native_private_observation_reception import setup
    setup()
    if sys.argv[1:]==["download"]:
        load_candidate("phi")
    else:
        check(sys.argv[1:]==["measure"],"phase")
        measure()
