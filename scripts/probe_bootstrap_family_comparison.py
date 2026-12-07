"""Fresh matched language cohort for an additional size and MoE family.

Model checkpoints are resolved from fixed published Git revision prefixes and
then loaded by exact immutable SHA. All model calls are local synthetic data.
BF16 is a matched resource decision, not a comparison with previous FP32 runs.
"""
import argparse
import copy
import hashlib
import json
from pathlib import Path
import torch
from huggingface_hub import HfApi, snapshot_download
from transformers import AutoModelForCausalLM, AutoTokenizer
from probe_real_language_baselines import dialogue_probe, local_peer, sha_file, ROOT
from vibeweights.application import Application

MODELS={
    "qwen-small":("Qwen/Qwen3-0.6B","4aaff58b290d29a4bedaa6dc2a60f87b16e3da30"),
    "qwen-larger":("Qwen/Qwen3-1.7B","70d244c"),
    "granite-moe":("ibm-granite/granite-3.1-1b-a400m-instruct","0da7a48"),
}
CASES=(
 {"name":"delivery-en","premises":[("Delivery 14 has to happen ahead of delivery 37.",[14,37]),
    ("Delivery 56 can happen only once delivery 37 is finished.",[37,56])],
  "question":"Is delivery 14 scheduled before delivery 56?","query":[14,56],
  "recall":"Does delivery 56 come later than delivery 14?",
  "correction":"Update: delivery 62, not delivery 56, is to follow delivery 37.",
  "new_edge":[37,62],"new_query":[14,62],"new_question":"Is delivery 62 after delivery 14?"},
 {"name":"pruefung-de","premises":[("Prüfung 18 darf erst nach Prüfung 3 stattfinden.",[3,18]),
    ("Prüfung 18 geht der Prüfung 46 voraus.",[18,46])],
  "question":"Kommt Prüfung 46 nach Prüfung 3?","query":[3,46],
  "recall":"Ist Prüfung 3 früher angesetzt als Prüfung 46?",
  "correction":"Berichtigung: Auf Prüfung 18 folgt jetzt Prüfung 57 und nicht Prüfung 46.",
  "new_edge":[18,57],"new_query":[3,57],"new_question":"Liegt Prüfung 3 vor Prüfung 57?"},
 {"name":"installation-en","premises":[("Installation 25 precedes installation 41.",[25,41]),
    ("Installation 9 takes place later than installation 41.",[41,9])],
  "question":"Does installation 9 follow installation 25?","query":[25,9],
  "recall":"Is installation 25 to occur prior to installation 9?",
  "correction":"Change of plan: installation 63 replaces installation 9 after installation 41.",
  "new_edge":[41,63],"new_query":[25,63],"new_question":"Does installation 25 precede installation 63?"},
 {"name":"versuch-de","premises":[("Versuch 7 muss abgeschlossen sein, bevor Versuch 31 beginnt.",[7,31]),
    ("Versuch 31 findet vor Versuch 50 statt.",[31,50])],
  "question":"Ist Versuch 7 zeitlich vor Versuch 50?","query":[7,50],
  "recall":"Folgt Versuch 50 auf Versuch 7?",
  "correction":"Korrektur: Versuch 64 statt Versuch 50 soll auf Versuch 31 folgen.",
  "new_edge":[31,64],"new_query":[7,64],"new_question":"Findet Versuch 64 nach Versuch 7 statt?"},
)
NEGATIVES=("Labels 12 and 39 have equal width.","Die Werkstücke 22 und 45 sind aus Stahl.",
           "Step 13 may take place either before or after step 48.",
           "Für Aufgabe 21 und Aufgabe 58 ist keine Reihenfolge vorgegeben.",
           "Stations 16 and 35 are scheduled at exactly the same time.",
           "Für Position 28 wird keine Vergleichsposition genannt.")


def write(path,obj):
    path.write_text(json.dumps(obj,indent=2,ensure_ascii=False,allow_nan=False),encoding="utf-8")


def tensor_hash(t):
    return hashlib.sha256(t.detach().cpu().contiguous().reshape(-1).view(torch.uint8).numpy().tobytes()).hexdigest()


def model_hash(m):
    h=hashlib.sha256()
    for name,value in sorted(m.state_dict().items()):
        h.update(name.encode());h.update(str(tuple(value.shape)).encode())
        h.update(str(value.dtype).encode());h.update(tensor_hash(value).encode())
    return h.hexdigest()


def block_replay(model,tok):
    layer=model.model.layers[0]
    clone=copy.deepcopy(layer).eval()
    pin=model_hash(layer)
    separate=all(a.data_ptr()!=b.data_ptr() for a,b in zip(layer.parameters(),clone.parameters()))
    cases=[]
    for text in ("The river bends around the village.","Ein Kran steht neben der Werkstatt."):
        captured=[]
        def hook(_m,args,kwargs,out):
            captured.append((args,kwargs,out))
        handle=layer.register_forward_hook(hook,with_kwargs=True)
        try:
            with torch.inference_mode():
                model(**tok(text,return_tensors="pt"),use_cache=False)
        finally:
            handle.remove()
        if len(captured)!=1:raise RuntimeError("expected single decoder block call")
        args,kwargs,expected=captured[0]
        if kwargs.get("past_key_values") is not None or kwargs.get("past_key_value") is not None:
            raise RuntimeError("unexpected mutable cache")
        with torch.inference_mode():
            actual=clone(*args,**kwargs)
        expected=expected[0] if isinstance(expected,tuple) else expected
        actual=actual[0] if isinstance(actual,tuple) else actual
        cases.append({"text":text,"exact":bool(torch.equal(expected,actual)),
                      "max_abs_error":float((expected.float()-actual.float()).abs().max()),
                      "reference_sha256":tensor_hash(expected),"clone_sha256":tensor_hash(actual)})
    return {"layer":0,"parameters":sum(p.numel() for p in clone.parameters()),
            "storage_separate":separate,"source_hash":pin,"clone_hash":model_hash(clone),
            "source_unchanged":model_hash(layer)==pin,"cases":cases,
            "pass":separate and model_hash(layer)==pin and model_hash(clone)==pin and all(c["exact"] for c in cases)}


def run(name,folder):
    folder.mkdir(parents=True,exist_ok=False)
    report={"contract":"dev254-fresh-bootstrap-size-family-v1","candidate":name,
            "precision":"BF16","full_dl1_pass":False,"promotion":False,"weight_updates":0}
    traces=[]
    try:
        model_id,short=MODELS[name]
        revision=HfApi().model_info(model_id,revision=short).sha
        if not revision or len(revision)!=40 or not revision.startswith(short):
            raise RuntimeError("immutable checkpoint resolution mismatch")
        report.update(model_id=model_id,requested_revision=short,revision=revision)
        path=Path(snapshot_download(model_id,revision=revision,allow_patterns=[
            "*.json","*.safetensors","*.txt","*.model","*.jinja","README.md","LICENSE*"]))
        if path.name!=revision:raise RuntimeError("snapshot revision mismatch")
        report["source_files"]={str(f.relative_to(path)):sha_file(f) for f in sorted(path.rglob("*")) if f.is_file()}
        if not any(k.endswith(".safetensors") for k in report["source_files"]):raise RuntimeError("missing model tensors")
        tok=AutoTokenizer.from_pretrained(path,local_files_only=True,trust_remote_code=False)
        model=AutoModelForCausalLM.from_pretrained(path,local_files_only=True,trust_remote_code=False,
            use_safetensors=True,dtype=torch.bfloat16,attn_implementation="eager").eval()
        model.requires_grad_(False)
        report.update(model_type=model.config.model_type,parameters=sum(p.numel() for p in model.parameters()),
                      state_sha256=model_hash(model))
        if any(p.dtype!=torch.bfloat16 for p in model.parameters() if p.is_floating_point()):
            raise RuntimeError("matched BF16 precision required")
        try:
            report["structural"]=block_replay(model,tok)
        except Exception as exc:
            report["structural"]={"pass":False,"error":type(exc).__name__+": "+str(exc)}
        with local_peer(model,tok,model_id,torch,traces) as teacher:
            report["dialogue"]=dialogue_probe(teacher,folder,cases=CASES,negatives=NEGATIVES)
        report["source_unchanged"]=model_hash(model)==report["state_sha256"]
        if not report["source_unchanged"]:raise RuntimeError("source changed")
        report["status"]="COMPLETED"
    except Exception as exc:
        report.update(status="FAILED",error=type(exc).__name__+": "+str(exc))
        raise
    finally:
        report["actual_llm_calls"]=sum("raw_output" in t for t in traces)
        write(folder/"report.json",report)
        write(folder/"traces.json",traces)


def cold(folder):
    """Separate process, no teacher, no model load, no original text in query."""
    report=json.loads((folder/"report.json").read_text(encoding="utf-8"))
    rows=[]
    for case,prior in zip(CASES,report["dialogue"]["cases"]):
        with Application(ROOT,journal_path=folder/(case["name"]+".sqlite"),dialogue_owner="research") as app:
            old=app.dialogue("cold typed query",action="recall",query=case["query"])
            new=app.dialogue("cold typed query",action="recall",query=case["new_query"])
            rows.append({"case":case["name"],"old":old,"new":new,
                         "old_matches_prior":old["record"]==prior["old_after_correction"]["record"],
                         "new_matches_prior":new["record"]==prior["new_cold"]["record"],
                         "quick_check":app.journal.db.execute("PRAGMA quick_check").fetchone()[0]})
    write(folder/"cold.json",{"teacher_loaded":False,"model_loaded":False,"rows":rows})


def main():
    p=argparse.ArgumentParser()
    p.add_argument("--model",choices=MODELS,required=True)
    p.add_argument("--phase",choices=("run","cold"),required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    torch.set_num_threads(2);torch.manual_seed(254)
    if a.phase=="run":run(a.model,a.output)
    else:cold(a.output)

if __name__=="__main__":
    main()
