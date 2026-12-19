"""Matched S0 comparison on fixed text. Run one frozen native model per process."""
import argparse
import json
from pathlib import Path
import time

from dialogue07 import cases
from pt01_diagnose import check, digest, granite_design

QWEN = {
    "repo": "Qwen/Qwen3-4B-Instruct-2507",
    "revision": "cdbee75f17c01a7cc42f958dc650907174af0554",
    "type": "qwen3", "class": "Qwen3ForCausalLM",
    "parameters": (3900000000, 4200000000), "license": "Apache-2.0",
    "weights": {
        "model-00001-of-00003.safetensors": "75311d91bb08cf0b882913da464a1e722a31fb44db35208663487efb7a3d8ed6",
        "model-00002-of-00003.safetensors": "0b48adbb1f60e901153d91907ba11ce63bd4b8b584482e730f48808d055dfba1",
        "model-00003-of-00003.safetensors": "7dd39ccca5e4de123c74c14af44c9bf2eb75df33b4614382af0134528e060d5d"
    }
}


def load(arm, offline):
    from probe_native_bootstrap_comparison import MODELS, load_candidate
    if arm != "qwen":
        return load_candidate(arm, offline=offline)
    # This standalone, single-model process extends the allowlist only for this call.
    check(arm not in MODELS, "avoid overwriting registered model")
    MODELS[arm] = QWEN
    try:
        return load_candidate(arm, offline=offline)
    finally:
        del MODELS[arm]


def ask(model, tok, info, messages):
    import torch
    from probe_native_bootstrap_comparison import tensor_hash
    x = tok.apply_chat_template(messages, tokenize=True, add_generation_prompt=True,
                                return_dict=True, return_tensors="pt")
    ids, mask = x["input_ids"], x["attention_mask"]
    n = ids.shape[1]
    check(0 < n <= 512 and bool(mask.all()), "bounded question")
    with torch.inference_mode():
        out = model.generate(input_ids=ids, attention_mask=mask, do_sample=False, num_beams=1,
                             use_cache=True, max_new_tokens=64, eos_token_id=info["eos"],
                             pad_token_id=info["pad"])
    check(torch.equal(out[:, :n], ids), "prefix")
    answer = out[0, n:].tolist()
    return dict(prefix_sha256=tensor_hash(ids), prefix_tokens=n, tokens=answer,
                text=tok.decode(answer, skip_special_tokens=True), terminated=answer[-1] in info["eos"])


def run(arm):
    from probe_native_bootstrap_comparison import model_hash
    from probe_scoped_causal_learning import generate
    m, tok, info = load(arm, True)
    rows = cases()
    start = time.monotonic()
    for i, row in enumerate(rows):
        row["answer"] = ask(m, tok, info, row["messages"])
        print(arm, "dialog", i+1, flush=True)
    print("dialog_inference_seconds", time.monotonic()-start, flush=True)
    native, cache = [], {}
    if arm == "qwen":
        native = granite_design()
        for row in native:
            q = row["prompt"]
            if q not in cache:
                cache[q] = generate(m, tok, info, q, limit=24)
                print("matched prompt", len(cache), flush=True)
            row["answer"] = cache[q]
    check(model_hash(m) == info["state_sha256"], "frozen")
    return dict(model=arm, source=info, dialogue=rows, pt01=native,
                native_calls=len(rows)+len(cache), training_steps=0, admission=False)


def main():
    from probe_native_private_observation_reception import setup
    setup()
    p = argparse.ArgumentParser()
    p.add_argument("arm", choices=("phi", "granite", "qwen"))
    p.add_argument("phase", choices=("download", "measure", "cold"))
    a = p.parse_args()
    if a.phase == "download":
        load(a.arm, False)
        return
    folder = Path("output")
    folder.mkdir(exist_ok=True)
    file = folder/"report.json"
    r = run(a.arm)
    if a.phase == "measure":
        file.write_bytes((json.dumps(r, sort_keys=True, allow_nan=False)+"\n").encode())
    else:
        check(json.loads(file.read_bytes()) == r, "cold reproduction")
        receipt = dict(report_sha256=digest(file), native_calls=r["native_calls"], status="COLD_EXACT")
        (folder/"cold.json").write_bytes((json.dumps(receipt, sort_keys=True)+"\n").encode())


if __name__ == "__main__":
    main()
