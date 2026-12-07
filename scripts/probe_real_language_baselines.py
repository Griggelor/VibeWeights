"""Actual frozen CPU language baselines via existing BootstrapExpert / Application.

Only public, synthetic prompts; no private data, no training or production promotion.
Run separately for each model, retain negative results. No target labels in model calls.
"""
import argparse
import copy
import hashlib
import json
from pathlib import Path
import tempfile
import threading
import time
from http.server import BaseHTTPRequestHandler, HTTPServer
from contextlib import contextmanager

from vibeweights.application import Application
from vibeweights.bootstrap import BootstrapExpert, BootstrapSpec
from vibeweights.abi import ContractError

ROOT = Path(__file__).resolve().parents[1]
MODELS = {
    "qwen": ("Qwen/Qwen3-0.6B", "4aaff58b290d29a4bedaa6dc2a60f87b16e3da30"),
    "smol": ("HuggingFaceTB/SmolLM2-360M-Instruct", "a10cc1512eabd3dde888204e902eca88bddb4951"),
}
# Fixed before any model result; model sees one text at a time through the
# existing extraction contract. Host only adopts a correctly extracted pair.
CASES = (
    {"name":"english", "premises":[("Item 11 must occur before item 17.", [11,17]),
       ("Item 23 cannot start until item 17 has finished.", [17,23])],
     "question":"Does item 11 precede item 23?", "query":[11,23],
     "recall":"Was item 23 scheduled after item 11?",
     "correction":"Correction: item 29, not 23, follows item 17.", "new_edge":[17,29],
     "new_query":[11,29], "new_question":"Is item 11 earlier than item 29?"},
    {"name":"german", "premises":[("Schritt 4 muss vor Schritt 9 erfolgen.", [4,9]),
       ("Erst nach Schritt 9 darf Schritt 15 stattfinden.", [9,15])],
     "question":"Kommt Schritt 4 vor Schritt 15?", "query":[4,15],
     "recall":"Erfolgt Schritt 15 zeitlich nach Schritt 4?",
     "correction":"Korrektur: Nach Schritt 9 kommt Schritt 21 statt Schritt 15.", "new_edge":[9,21],
     "new_query":[4,21], "new_question":"Liegt Schritt 4 vor Schritt 21?"},
)
NEGATIVES = ("The weather is pleasant today.", "Die Farben 3 und 5 sind verschieden.")


def sha_file(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024*1024), b""):
            h.update(chunk)
    return h.hexdigest()


def tensor_hash(t):
    return hashlib.sha256(t.detach().cpu().contiguous().view(-1).numpy().tobytes()).hexdigest()


def state_hash(module):
    h = hashlib.sha256()
    for name, value in sorted(module.state_dict().items()):
        h.update(name.encode())
        h.update(str(tuple(value.shape)).encode())
        h.update(str(value.dtype).encode())
        h.update(tensor_hash(value).encode())
    return h.hexdigest()


def structural_probe(model, tokenizer, torch):
    """First executable decoder block, independent tensor copy, exact interface replay.

    Original prefix inputs/position state are supplied. NOT native VibeWeights
    cooperation or capability without the original prefix. Retain all errors.
    """
    layer = model.model.layers[0]
    clone = copy.deepcopy(layer).eval()
    before = state_hash(layer)
    cloned = state_hash(clone)
    separate = all(a.data_ptr() != b.data_ptr() for a,b in zip(layer.parameters(),clone.parameters()))
    rows = []
    for text in ("A lighthouse by the sea.", "Zwei Wege führen zum Ziel."):
        captured = []
        def hook(_module, args, kwargs, output):
            captured.append((args, kwargs, output))
        handle = layer.register_forward_hook(hook, with_kwargs=True)
        try:
            with torch.inference_mode():
                model(**tokenizer(text, return_tensors="pt"), use_cache=False)
        finally:
            handle.remove()
        if len(captured) != 1:
            raise RuntimeError("expected exactly one original decoder block invocation")
        args, kwargs, expected = captured[0]
        if kwargs.get("past_key_values") is not None or kwargs.get("past_key_value") is not None:
            raise RuntimeError("unexpected mutable cache in no-cache replay")
        with torch.inference_mode():
            actual = clone(*args, **kwargs)
        expected = expected[0] if isinstance(expected, tuple) else expected
        actual = actual[0] if isinstance(actual, tuple) else actual
        rows.append({"text":text, "shape":list(actual.shape),
                     "max_abs_error":float((actual-expected).abs().max()),
                     "exact":bool(torch.equal(actual,expected)),
                     "reference_hash":tensor_hash(expected),"clone_hash":tensor_hash(actual)})
    return {"layer":0,"parameter_count":sum(p.numel() for p in clone.parameters()),
            "owned_storage_bytes":sum(p.numel()*p.element_size() for p in clone.parameters()),
            "source_hash":before,"clone_hash":cloned,"storage_separate":separate,
            "source_unchanged":state_hash(layer)==before,"clone_unchanged":state_hash(clone)==cloned,
            "cases":rows,"pass":separate and before==cloned and state_hash(layer)==before
              and state_hash(clone)==cloned and all(r["exact"] for r in rows)}


@contextmanager
def local_peer(model, tokenizer, model_id, torch, traces):
    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):
            try:
                if self.path != "/v1/chat/completions":
                    raise ValueError("unexpected endpoint")
                n = int(self.headers["Content-Length"])
                if not 0 < n <= 65536:
                    raise ValueError("request length")
                body = json.loads(self.rfile.read(n))
                if body["model"] != model_id or len(body["messages"]) != 1:
                    raise ValueError("model/request mismatch")
                prompt = body["messages"][0]["content"]
                kwargs = {"enable_thinking": False} if model_id.startswith("Qwen/") else {}
                encoded = tokenizer.apply_chat_template(body["messages"], tokenize=True,
                    add_generation_prompt=True, return_dict=True, return_tensors="pt", **kwargs)
                start = time.monotonic()
                with torch.inference_mode():
                    generated = model.generate(**encoded, max_new_tokens=min(96,body["max_tokens"]),
                                               do_sample=False, use_cache=True)
                tail = generated[0,encoded["input_ids"].shape[-1]:]
                answer = tokenizer.decode(tail, skip_special_tokens=True)
                traces.append({"prompt":prompt,"raw_output":answer,"input_tokens":encoded["input_ids"].shape[-1],
                               "output_tokens":len(tail),"seconds":time.monotonic()-start})
                result = json.dumps({"choices":[{"message":{"content":answer}}]}).encode()
                self.send_response(200)
                self.send_header("Content-Length",str(len(result)))
                self.end_headers()
                self.wfile.write(result)
            except Exception as exc:
                traces.append({"error":type(exc).__name__+": "+str(exc)})
                self.send_error(500)
        def log_message(self, *_):
            pass
    with HTTPServer(("127.0.0.1",0),Handler) as server:
        t = threading.Thread(target=server.serve_forever,daemon=True)
        t.start()
        try:
            yield BootstrapExpert(BootstrapSpec("actual-model",model_id,port=server.server_port,
                                               max_tokens=96,timeout=240))
        finally:
            server.shutdown()
            t.join()


def dialogue_probe(teacher, folder, *, cases=CASES, negatives=NEGATIVES):
    rows = []
    def attempt(app, text, **kwargs):
        try:
            return app.dialogue(text, **kwargs)
        except ContractError as exc:
            return {"error":str(exc)}
    for case in cases:
        db = folder / (case["name"]+".sqlite")
        row = {"case":case["name"],"initial":[]}
        with Application(ROOT,journal_path=db,dialogue_owner="research",
                         dialogue_teacher=teacher,allow_dialogue_text=True) as app:
            adopted = []
            for i,(text,expected) in enumerate(case["premises"]):
                h = attempt(app,text,action="propose",slot="p"+str(i))
                ok = h.get("query")==expected and h.get("status")=="HYPOTHESIS"
                row["initial"].append({"result":h,"expected":expected,"correct":ok})
                if ok:
                    a = attempt(app,"I explicitly adopt this formal premise.",action="adopt",
                                slot="a"+str(i),proposal_id=h["record"])
                    adopted.append(a)
            if len(adopted)==2 and all(a.get("status")=="ASSUMPTION" for a in adopted):
                result = attempt(app,case["question"],action="derive")
                row["derive"] = result
                row["derive_correct"] = result.get("query")==case["query"] and result.get("conditional_verified") is True
            else:
                row["derive_correct"] = False
        # Reopen SQLite with no teacher for typed cold retrieval.
        with Application(ROOT,journal_path=db,dialogue_owner="research") as app:
            row["cold_typed"] = attempt(app,"typed cold recall",action="recall",query=case["query"])
        with Application(ROOT,journal_path=db,dialogue_owner="research",
                         dialogue_teacher=teacher,allow_dialogue_text=True) as app:
            row["cold_language"] = attempt(app,case["recall"],action="recall")
            h = attempt(app,case["correction"],action="propose",slot="correction")
            row["correction"] = h
            row["correction_correct"] = h.get("query")==case["new_edge"] and h.get("status")=="HYPOTHESIS"
            if row["correction_correct"] and len(adopted)==2 and adopted[1].get("status")=="ASSUMPTION":
                row["adoption"] = attempt(app,"I adopt this replacement premise.",action="adopt",
                    slot="a1",proposal_id=h["record"],expected=adopted[1]["record"])
                if row["adoption"].get("status")=="ASSUMPTION":
                    row["new_derive"] = attempt(app,case["new_question"],action="derive")
        with Application(ROOT,journal_path=db,dialogue_owner="research") as app:
            row["old_after_correction"] = attempt(app,"typed old recall",action="recall",query=case["query"])
            row["new_cold"] = attempt(app,"typed new recall",action="recall",query=case["new_query"])
        rows.append(row)
    with Application(ROOT,dialogue_owner="research",dialogue_teacher=teacher,allow_dialogue_text=True) as app:
        negative = [attempt(app,text,action="propose",slot="n"+str(i)) for i,text in enumerate(negatives)]
    with Application(ROOT,dialogue_owner="research") as app:
        frozen = [attempt(app,"frozen typed recall",action="recall",query=c["query"]) for c in cases]
    return {"cases":rows,"negative_controls":negative,"frozen_empty_ledger":frozen,
            "full_dl1_pass":False, "chatlog_reasoner_control":"not yet implemented"}


def main(*, cases=CASES, negatives=NEGATIVES, contract='dev246-frozen-language-baseline-v1'):
    parser = argparse.ArgumentParser()
    parser.add_argument("--model",choices=MODELS,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=False)
    report = {"contract":contract,"model":args.model,
              "actual_llm_calls":0,"weight_updates":0,"assimilation_pass":False,"full_dl1_pass":False}
    traces = []
    try:
        import torch
        import transformers
        from huggingface_hub import snapshot_download
        from transformers import AutoTokenizer, AutoModelForCausalLM
        torch.set_num_threads(2)
        torch.manual_seed(0)
        model_id, revision = MODELS[args.model]
        report.update(model_id=model_id,revision=revision,torch=torch.__version__,transformers=transformers.__version__)
        path = Path(snapshot_download(model_id,revision=revision,allow_patterns=[
            "*.json","*.safetensors","*.txt","*.model","*.jinja","README.md","LICENSE*"]))
        if path.name != revision:
            raise RuntimeError("snapshot revision mismatch")
        report["source_files"] = {str(f.relative_to(path)):sha_file(f) for f in sorted(path.rglob("*")) if f.is_file()}
        if not any(k.endswith(".safetensors") for k in report["source_files"]):
            raise RuntimeError("missing safetensors")
        tokenizer = AutoTokenizer.from_pretrained(path,local_files_only=True,trust_remote_code=False)
        model = AutoModelForCausalLM.from_pretrained(path,local_files_only=True,trust_remote_code=False,
                    use_safetensors=True,dtype=torch.float32,attn_implementation="eager").eval()
        model.requires_grad_(False)
        report["parameters"] = sum(p.numel() for p in model.parameters())
        report["source_state_before"] = state_hash(model)
        try:
            report["structural"] = structural_probe(model,tokenizer,torch)
        except Exception as exc:
            report["structural"] = {"pass":False,"error":type(exc).__name__+": "+str(exc)}
        with local_peer(model,tokenizer,model_id,torch,traces) as teacher:
            report["dialogue"] = dialogue_probe(teacher,args.output,cases=cases,negatives=negatives)
        report["source_state_after"] = state_hash(model)
        report["source_unchanged"] = report["source_state_before"]==report["source_state_after"]
        report["status"] = "COMPLETED"
    except Exception as exc:
        report["status"] = "FAILED"
        report["error"] = type(exc).__name__+": "+str(exc)
        raise
    finally:
        report["actual_llm_calls"] = sum("raw_output" in t for t in traces)
        report["http_attempts"] = len(traces)
        (args.output/"traces.json").write_text(json.dumps(traces,indent=2,ensure_ascii=False),encoding="utf-8")
        (args.output/"report.json").write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding="utf-8")


if __name__ == "__main__":
    main()
