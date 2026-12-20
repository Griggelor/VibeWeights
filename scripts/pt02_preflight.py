"""One frozen Phi run. The native worker receives preflight questions and approved rules only."""
from hashlib import sha256
import json
from pathlib import Path
import sys
from pt02_data import check, encode, load

ARMS = ("blind", "dialogue", "explicit", "journal", "corrected", "withdrawn")


def messages(q, arm, book, snapshots):
    w = q["world"]
    words = q["question"]
    # A full conversation contains both worlds. Controls with no topic are independent.
    turns = []
    if arm == "dialogue" and w is not None:
        for i, world in enumerate(book["worlds"]):
            intro = ("Here are the only rules in our fictional setting. " if i == 0 else
                     "Here is the rule in the other world. ")
            turns.extend([dict(role="user", content=intro+book["rules"][world]),
                          dict(role="assistant", content="Understood.")])
    if arm == "explicit":
        rule = book["rules"].get(w)
    elif arm in ("journal", "corrected", "withdrawn"):
        rule = snapshots["initial" if arm == "journal" else arm].get(w)
    else:
        rule = None
    if rule:
        words = rule+" "+words
    return turns+[dict(role="user", content=words)]


def ask(model, tok, info, history):
    import torch
    from probe_native_bootstrap_comparison import tensor_hash
    x = tok.apply_chat_template(history, tokenize=True, add_generation_prompt=True,
                                return_dict=True, return_tensors="pt")
    ids, mask = x["input_ids"], x["attention_mask"]
    n = ids.shape[1]
    check(0 < n <= 384 and bool(mask.all()), "bounded question")
    with torch.inference_mode():
        out = model.generate(input_ids=ids, attention_mask=mask, do_sample=False, num_beams=1,
                             use_cache=True, max_new_tokens=24, eos_token_id=info["eos"],
                             pad_token_id=info["pad"])
    check(torch.equal(out[:, :n], ids), "prefix")
    answer = out[0, n:].tolist()
    return dict(prefix_sha256=tensor_hash(ids), prefix_tokens=n, tokens=answer,
                text=tok.decode(answer, skip_special_tokens=True), terminated=answer[-1] in info["eos"])


def run(family, expected=None):
    from pt02_journal import snapshots
    from probe_native_bootstrap_comparison import load_candidate, model_hash
    from probe_native_private_observation_reception import PARENT
    root = Path("cohort")
    questions = load(root, family+"-preflight-questions")
    book = load(root, family+"-rules")
    states = snapshots(family, book["worlds"], book["rules"], book["correction"], book["foreign"])
    model, tok, info = load_candidate("phi", offline=True, expected=expected)
    check(model_hash(model) == PARENT == info["state_sha256"], "parent identity")
    rows, cache = [], {}
    for arm in ARMS:
        for q in questions:
            history = messages(q, arm, book, states)
            key = encode(history)
            if key not in cache:
                cache[key] = ask(model, tok, info, history)
            rows.append(dict(key=q["key"], arm=arm, messages=history, answer=cache[key]))
        print(family, arm, len(cache), flush=True)
    check(model_hash(model) == PARENT, "no parent update")
    return dict(contract="pt02-preflight-v1", source=info, family=family, states=states,
                rows=rows, native_calls=len(cache), training_steps=0, admission=False)


if __name__ == "__main__":
    from probe_native_private_observation_reception import setup
    from probe_native_bootstrap_comparison import load_candidate
    setup()
    family, phase = sys.argv[1:]
    check(family in ("kite", "chest"), "family")
    output = Path("result")
    file = output/"report.json"
    if phase == "download":
        load_candidate("phi")
    elif phase == "measure":
        output.mkdir(exist_ok=False)
        file.write_bytes(encode(run(family)))
    else:
        check(phase == "cold", "phase")
        prior = json.loads(file.read_bytes())
        replay = run(family, prior["source"])
        check(replay == prior, "independent reconstruction")
        (output/"cold.json").write_bytes(encode(dict(status="COLD_EXACT",
            native_calls=replay["native_calls"], report_sha256=sha256(file.read_bytes()).hexdigest())))
