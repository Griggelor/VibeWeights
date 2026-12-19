"""Compare readout policies on freshly generated fictional laws."""
import argparse
import hashlib
import json
from pathlib import Path
import tempfile

from probe_native_bootstrap_comparison import load_candidate, model_hash
from probe_native_private_observation_reception import PARENT, setup
from probe_scoped_causal_learning import generate
from world06 import WORLDS, experiment
from vibeweights.dialogue_learning import require

CONTRACT = "world06-v1"


def run(world, expected=None):
    model, tokenizer, info = load_candidate("phi", offline=True, expected=expected)
    require(model_hash(model) == PARENT == info["state_sha256"], "parent identity")
    result = experiment(world, lambda text: generate(model, tokenizer, info, text, limit=256))
    require(model_hash(model) == PARENT, "no update")
    return dict(contract=CONTRACT, world=world, source=info, **result)


def dump(path, obj):
    path.write_text(json.dumps(obj, indent=2, sort_keys=True, allow_nan=False) + "\n",
                    encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--phase", choices=("download-model", "run", "cold"), required=True)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--world", choices=WORLDS)
    args = parser.parse_args()
    setup()
    if args.phase == "download-model":
        load_candidate("phi")
    elif args.phase == "run":
        args.output.mkdir(parents=True, exist_ok=False)
        dump(args.output / "report.json", run(args.world))
    else:
        f = args.output / "report.json"
        old = json.loads(f.read_bytes())
        new = run(args.world, old["source"])
        require(new == old, "exact independent replay")
        dump(args.output / "cold.json", dict(status="COLD_EXACT", native_calls=new["native_calls"],
             report_sha256=hashlib.sha256(f.read_bytes()).hexdigest(),
             native_outputs_regenerated=True, admission=False))
