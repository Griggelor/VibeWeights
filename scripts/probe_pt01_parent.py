"""Native development-only reference. A second process reloads the clone from disk."""
import argparse
import hashlib
import json
import tempfile
from pathlib import Path

from persistence_lab_01 import open_app, propose_adopt
from probe_native_bootstrap_comparison import load_candidate, model_hash
from probe_native_private_observation_reception import PARENT, setup
from probe_scoped_causal_learning import generate
from vibeweights.dialogue_learning import require
from vibeweights.knowledge06 import current_rule
from pt01_inputs import WORLDS, OTHER, prompts

RULES = {
    "dorin": "In dorin, scarves with a sun symbol are wool and scarves with a moon symbol are linen.",
    "pelan": "In pelan, scarves with a sun symbol are linen and scarves with a moon symbol are wool.",
    "rensa": "In rensa, lamps with a leaf symbol use oil and lamps with a ring symbol use gas.",
    "votin": "In votin, lamps with a leaf symbol use gas and lamps with a ring symbol use oil.",
}


def run(family, expected=None):
    key = dict(subject=family, relation="rule")
    with tempfile.TemporaryDirectory() as tmp:
        with open_app(Path(tmp)) as app:
            for w in WORLDS[family]:
                propose_adopt(app, w, dict(**key, value=RULES[w]))
        with open_app(Path(tmp)) as app:
            snapshot = {w: current_rule(app, world=w, **key)
                        for w in (*WORLDS[family], OTHER[family])}
    require(all(value == RULES.get(w) for w, value in snapshot.items()), "exact scope")
    model, tokenizer, info = load_candidate("phi", offline=True, expected=expected)
    require(model_hash(model) == PARENT == info["state_sha256"], "parent identity")
    rows, cache = [], {}
    for row in prompts(Path("cohort"), family, snapshot.__getitem__):
        text = row["prompt"]
        if text not in cache:
            cache[text] = generate(model, tokenizer, info, text, limit=24)
        rows.append(dict(**row, answer=cache[text]))
    require(model_hash(model) == PARENT, "no update")
    return dict(contract="pt01-parent-v1", family=family, source=info, rows=rows,
                native_calls=len(cache), training_steps=0, admission=False)


def dump(path, obj):
    path.write_text(json.dumps(obj, indent=2, sort_keys=True, allow_nan=False) + "\n",
                    encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--phase", choices=("download-model", "run", "cold"), required=True)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--family", choices=WORLDS)
    args = parser.parse_args()
    setup()
    if args.phase == "download-model":
        load_candidate("phi")
    elif args.phase == "run":
        args.output.mkdir(parents=True, exist_ok=False)
        dump(args.output / "report.json", run(args.family))
    else:
        f = args.output / "report.json"
        old = json.loads(f.read_bytes())
        new = run(args.family, old["source"])
        require(new == old, "exact independent replay")
        dump(args.output / "cold.json", dict(status="COLD_EXACT", native_calls=new["native_calls"],
             report_sha256=hashlib.sha256(f.read_bytes()).hexdigest(),
             native_outputs_regenerated=True, admission=False))
