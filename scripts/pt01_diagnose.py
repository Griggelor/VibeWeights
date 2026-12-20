"""Frozen PT01 post-mortem. No target files, fit, journal or reserved model inputs."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re

from pt01_inputs import WORLDS, read_file

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / "docs/evidence"
PREV = ARCHIVE / "round06/pt01-native"
INPUT = Path("cohort")
LABELS = {"fabric": ("linen", "wool"), "lamp": ("gas", "oil")}
TAGS = {"fabric": ("sun", "moon"), "lamp": ("leaf", "ring")}
ARMS = ("parent", "child", "granite")


def check(ok, label):
    if not ok:
        raise ValueError(label)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def design(folder):
    by_cell = {}
    for split in ("practice", "development"):
        for q in read_file(folder, split+"-questions.json"):
            family = q["family"]
            words = re.findall("[a-z]+", q["question"].lower())
            world, = [w for w in WORLDS[family] if w in words]
            tag, = [s for s in TAGS[family] if s in words]
            cell = by_cell.setdefault((family, world, tag), {})
            check(split not in cell and q["question"].count(q["object"]) == 1, "unique cell")
            cell[split] = q
    rows = []
    for (family, world, tag), pair in sorted(by_cell.items()):
        a, b = pair["practice"], pair["development"]
        for split, template, name in (("practice", a, a), ("name", a, b),
                                      ("template", b, a), ("development", b, b)):
            text = template["question"].replace(template["object"], name["object"])
            rows.append(dict(group=split, family=family, key=a["object"], dev=b["object"],
                             world=world, tag=tag, prompt=text))
    # Capital and addition are shared across both PT01 families. Count them once.
    seen = set()
    for q in read_file(folder, "development-controls.json"):
        if q["question"] in seen:
            continue
        seen.add(q["question"])
        family, kind = q["key"].split("-")
        rows.append(dict(group="anchor" if kind in ("capital", "sum") else "control",
                         family=family, key=q["key"], prompt=q["question"]))
    check(len(rows) == len({x["prompt"] for x in rows}) == 40, "fixed factorial design")
    return rows


def granite_design():
    # Use only the exact frozen texts already presented to Phi. No previous outputs as context.
    rows = []
    for family in WORLDS:
        raw = ARCHIVE / "pt01" / family / "report.json"
        cold = json.loads(raw.with_name("cold.json").read_bytes())
        check(digest(raw) == cold["report_sha256"] and cold["status"] == "COLD_EXACT", "frozen prompts")
        for r in json.loads(raw.read_bytes())["rows"]:
            if r["arm"] in ("blind", "scoped", "both", "reverse"):
                rows.append(dict(family=family, group=r["arm"], key=r["key"], prompt=r["prompt"]))
    check(len(rows) == 72, "four reference arms")
    return rows


def restore(model, meta, delta_path):
    import torch
    from safetensors.torch import load_file
    from probe_qualified_ledger_native_offspring import projection
    from probe_native_bootstrap_comparison import tensor_hash
    name, module = projection(model)
    check(name == meta["projection"] and digest(delta_path) == meta["delta_sha256"], "PT01 delta")
    data = load_file(str(delta_path), device="cpu")
    check(set(data) == {"delta"}, "single delta")
    d = data["delta"]
    check(d.dtype == torch.float32 and d.shape == module.weight.shape, "delta shape")
    with torch.no_grad():
        module.weight.copy_((module.weight.float()+d).to(module.weight.dtype))
    check(tensor_hash(module.weight) == meta["weight_tensor_sha256"], "reconstructed tensor")
    return module, d


def measure(m, tok, info, row, trace, *, labels=None):
    import torch
    from probe_scoped_causal_learning import prompt
    from probe_native_bootstrap_comparison import tensor_hash
    x = prompt(tok, row["prompt"])
    ids, mask = x["input_ids"], x["attention_mask"]
    n = ids.shape[1]
    check(0 < n <= 384 and bool(mask.all()), "prefix")
    vectors = []
    if trace:
        module, delta = trace

        def observe(_module, args):
            if not vectors:
                vectors.append(delta @ args[0][0, -1].float())

        hook = module.register_forward_pre_hook(observe)
    try:
        out = m.generate(input_ids=ids, attention_mask=mask, max_new_tokens=24, do_sample=False,
                         num_beams=1, use_cache=True, eos_token_id=info["eos"], pad_token_id=info["pad"],
                         return_dict_in_generate=True, output_logits=True)
    finally:
        if trace:
            hook.remove()
    check(torch.equal(out.sequences[:, :n], ids), "unchanged prefix")
    tail = out.sequences[0, n:].tolist()
    a = dict(prefix_sha256=tensor_hash(ids), prefix_tokens=n, tokens=tail,
             text=tok.decode(tail, skip_special_tokens=True), terminated=tail[-1] in info["eos"])
    first = out.logits[0][0].float().log_softmax(0)
    top = first.topk(5)
    result = dict(answer=a, top5=[dict(token=i, text=tok.decode([i]), logp=v)
                                   for i, v in zip(top.indices.tolist(), top.values.tolist())])
    if row["group"] == "anchor":
        return result, None
    cache = getattr(out, "past_key_values", None)
    use_prefix = callable(getattr(cache, "crop", None)) and cache.get_seq_length() >= n
    choices = (LABELS if labels is None else labels)[row["family"]]
    result["options"] = {}
    for word in (*choices, *(w.capitalize() for w in choices), "Unknown"):
        tokens = tok.encode(word, add_special_tokens=False)
        check(0 < len(tokens) <= 7, "candidate length")
        z = torch.tensor([tokens], dtype=torch.long)
        if use_prefix:
            cache.crop(n)
            check(cache.get_seq_length() == n, "prefix reuse")
            logits = m(input_ids=z, attention_mask=torch.ones((1, n+len(tokens)), dtype=mask.dtype),
                       past_key_values=cache, use_cache=True).logits[0]
        else:
            logits = m(input_ids=torch.cat([ids, z], dim=1), use_cache=False).logits[0, n:]
        following = tokens[1:] + [info["eos"][0]]
        check(len(logits) == len(following), "suffix")
        rest = logits.float().log_softmax(-1)[torch.arange(len(following)), following].tolist()
        scores = [float(first[tokens[0]]), *rest]
        result["options"][word] = dict(ids=tokens+[info["eos"][0]], logp=scores,
                                      rank=1+int((first > first[tokens[0]]).sum()), total=sum(scores))
    result["prefix_reused"] = use_prefix
    return result, vectors[0] if trace else None


def run(arm, delta_path):
    import torch
    from probe_native_bootstrap_comparison import load_candidate, model_hash
    from probe_native_private_observation_reception import PARENT
    from probe_scoped_causal_learning import generate
    meta = json.loads((PREV/"training.json").read_bytes())
    is_phi = arm != "granite"
    m, tok, info = load_candidate("phi" if is_phi else arm, offline=True,
                                  expected=meta["source"] if is_phi else None)
    if is_phi:
        check(info["state_sha256"] == PARENT == meta["parent"], "parent")
    trace = restore(m, meta["result"], delta_path) if arm == "child" else None
    state = meta["result"]["state_sha256"] if trace else info["state_sha256"]
    check(model_hash(m) == state, "state before")
    rows = design(INPUT) if is_phi else granite_design()
    cache, residuals = {}, {}
    with torch.inference_mode():
        for i, row in enumerate(rows):
            text = row["prompt"]
            if text not in cache:
                if is_phi:
                    cache[text], vec = measure(m, tok, info, row, trace)
                    if vec is not None:
                        residuals[i] = vec
                else:
                    cache[text] = dict(answer=generate(m, tok, info, text, limit=24))
            row.update(cache[text])
            print(arm, i+1, len(rows), flush=True)
        if residuals:
            v = torch.stack(list(residuals.values())).double()
            u = torch.nn.functional.normalize(v, dim=1)
            geometry = dict(indices=list(residuals), norms=v.norm(dim=1).tolist(), cosine=(u @ u.T).tolist())
        else:
            geometry = None
    check(model_hash(m) == state, "state after")
    return dict(arm=arm, source=info, state=state, rows=rows, native_calls=len(cache),
                training_steps=0, admission=False, geometry=geometry)


def main():
    from probe_native_private_observation_reception import setup
    from probe_native_bootstrap_comparison import load_candidate
    setup()
    p = argparse.ArgumentParser()
    p.add_argument("arm", choices=ARMS)
    p.add_argument("phase", choices=("download", "measure", "cold"))
    a = p.parse_args()
    if a.phase == "download":
        load_candidate("granite" if a.arm == "granite" else "phi")
        return
    folder = Path("output")
    folder.mkdir(exist_ok=True)
    file = folder/"report.json"
    r = run(a.arm, Path("received/delta.safetensors"))
    if a.phase == "measure":
        file.write_bytes((json.dumps(r, sort_keys=True, allow_nan=False)+"\n").encode())
    else:
        check(json.loads(file.read_bytes()) == r, "cold reproduction")
        receipt = dict(report_sha256=digest(file), native_calls=r["native_calls"], status="COLD_EXACT")
        (folder/"cold.json").write_bytes((json.dumps(receipt, sort_keys=True)+"\n").encode())


if __name__ == "__main__":
    main()
