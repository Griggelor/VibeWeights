"""One fixed native aligned update. Only training data ever enters the fit path."""
from pathlib import Path
import argparse
import json
from hashlib import sha256

from probe_native_bootstrap_comparison import load_candidate, model_hash, tensor_hash
from probe_native_private_observation_reception import PARENT, setup
from probe_scoped_causal_learning import prompt, generate
from probe_qualified_ledger_native_offspring import projection, state_parts
from probe_native_answer_competition import merge_receipt
from vibeweights.dialogue_learning import require
from vibeweights.native_target_tail_replay import TargetTailReplay
from vibeweights.native_aligned_offspring import fit
from pt01_inputs import WORLDS, read_file, inputs


def dump(path, obj):
    path.write_text(json.dumps(obj, sort_keys=True, indent=2, allow_nan=False)+"\n", encoding="utf-8")


def train(root, out):
    import torch
    manifest = json.loads((out / "source-check.json").read_bytes())
    require(all(manifest[f]["gate"]["passed"] for f in WORLDS), "stable baseline required")
    model, tok, info = load_candidate("phi", offline=True)
    require(model_hash(model) == PARENT == info["state_sha256"], "parent identity")
    questions = read_file(root, "practice-questions.json")
    labels = read_file(root, "practice-labels.json")
    require(len(questions) == 8 and len(labels) == 8, "eight applications only")
    examples = []
    for q in questions:
        ids = prompt(tok, q["question"])["input_ids"][0].tolist()
        targets = tok.encode(labels[q["object"]], add_special_tokens=False) + [info["eos"][0]]
        require(1 < len(targets) <= 8 and len(ids) <= 256, "target and prefix bounds")
        examples.append(dict(input_ids=torch.tensor([ids+targets[:-1]], dtype=torch.long),
                             target_ids=torch.tensor(targets, dtype=torch.long), lesson_id=q["object"]))
    cache = TargetTailReplay(model, examples)
    name, module = projection(model)
    before = state_parts(model)
    weight, result = fit(cache, "aligned", permit_approximate_research=True)
    if weight is not None:
        merge_receipt(model, module, name, before, PARENT, examples, weight, out/"child.safetensors", result)
        from safetensors.torch import save_file
        delta = weight.float() - module.weight.detach().float()
        require(torch.equal((module.weight.detach().float() + delta).to(weight.dtype), weight),
                "round-trip projection delta")
        save_file({"delta": delta.contiguous()}, str(out / "delta.safetensors"))
        result["delta_sha256"] = sha256((out/"delta.safetensors").read_bytes()).hexdigest()
    require(model_hash(model) == PARENT, "original state restored")
    dump(out / "training.json", dict(source=info, parent=PARENT, result=result, admission=False))


def infer(root, out, arm, split):
    import torch
    from safetensors.torch import load_file
    training = json.loads((out/"training.json").read_bytes())
    model, tok, info = load_candidate("phi", offline=True, expected=training["source"])
    require(model_hash(model) == PARENT, "exact loaded parent")
    record = training["result"]
    state = PARENT
    if arm == "child":
        path = out / "child.safetensors"
        require(sha256(path.read_bytes()).hexdigest() == record["weight_file_sha256"], "child file")
        name, module = projection(model)
        w = load_file(str(path))["weight"]
        require(name == record["projection"] and w.dtype == module.weight.dtype and
                tensor_hash(w) == record["weight_tensor_sha256"], "child tensor")
        with torch.no_grad():
            module.weight.copy_(w)
        state = record["state_sha256"]
    require(model_hash(model) == state, "evaluation state")
    answers, cache = {}, {}
    for family in WORLDS:
        answers[family] = []
        for key, text in inputs(root, family, split):
            if text not in cache:
                cache[text] = generate(model, tok, info, text, limit=24)
            answers[family].append(dict(key=key, prompt=text, answer=cache[text]))
    require(model_hash(model) == state, "frozen evaluation")
    return dict(model_state=state, rows=answers, native_calls=len(cache), admission=False)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("phase", choices=("download", "train", "parent", "child", "replay"))
    p.add_argument("--split", choices=("development", "calibration", "final"), default="development")
    a = p.parse_args()
    setup()
    root, out = Path("cohort"), Path("result")
    if a.phase == "download":
        load_candidate("phi")
    elif a.phase == "train":
        train(root, out)
    else:
        arm = "child" if a.phase == "replay" else a.phase
        result = infer(root, out, arm, a.split)
        file = out / (a.split+"-"+arm+".json")
        if a.phase == "replay":
            require(json.loads(file.read_bytes()) == result, "independent exact child replay")
            dump(out / (a.split+"-cold.json"), dict(status="COLD_EXACT", native_calls=result["native_calls"],
                                                   report_sha256=sha256(file.read_bytes()).hexdigest()))
        else:
            dump(file, result)
