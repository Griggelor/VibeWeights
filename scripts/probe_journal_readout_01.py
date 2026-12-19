"""Frozen-Phi control. Public synthetic inputs only, no teacher or fitting."""
import argparse
import hashlib
import json
from pathlib import Path
import tempfile

from persistence_lab_01 import KEY, OTHER, open_app, read, phase, EXPECTED
from probe_native_bootstrap_comparison import load_candidate, model_hash
from probe_native_private_observation_reception import PARENT, setup
from probe_scoped_causal_learning import generate
from vibeweights.dialogue_learning import require

TASKS = (
    ("blue", KEY, "How does Mira travel?"),
    ("red", KEY, "How does Mira travel?"),
    ("blue", OTHER, "What does Mira drink?"),
    ("green", KEY, "How does Mira travel?"),
)


def make_prompt(world, query, question, value):
    evidence = "" if value is None else f"Mira's {query['relation']} is {value}. "
    return (f"In fictional world {world}, use only the information supplied here. "
            + evidence + question + " Return just one word, or Unknown if not given.")


def seen(directory, stage):
    with open_app(directory) as app:
        for i, (world, query, question) in enumerate(TASKS):
            value = read(app, world, query, "test-" + stage)
            target = (("boat", "train", "tea", None) if stage == "before"
                      else ("bicycle", None, "tea", None))[i]
            require(value == target, "exact live journal content")
            yield world, query, question, value


def run(expected=None):
    model, tokenizer, info = load_candidate("phi", offline=True, expected=expected)
    require(model_hash(model) == PARENT == info["state_sha256"], "parent identity")
    rows = []
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp)
        for stage, action in (("before", "seed"), ("after", "change")):
            require(phase(path, action) == EXPECTED[action], "persisted transition")
            snapshot = list(seen(path, stage))
            for world, query, question, value in snapshot:
                for arm in ("blind", "readout"):
                    supplied = value if arm == "readout" else None
                    prompt = make_prompt(world, query, question, supplied)
                    answer = generate(model, tokenizer, info, prompt, limit=32)
                    target = supplied or "Unknown"
                    raw = answer["text"].strip()
                    ok = answer["terminated"] and raw.casefold() == target.casefold()
                    rows.append(dict(stage=stage, world=world, relation=query["relation"],
                                     arm=arm, prompt=prompt, answer=answer, target=target,
                                     correct=ok, journal_value=value))
    require(model_hash(model) == PARENT, "no model update")
    return dict(contract="journal-readout-01", source=info, rows=rows,
                training_steps=0, native_calls=len(rows), admission=False)


def dump(path, obj):
    path.write_text(json.dumps(obj, indent=2, sort_keys=True, allow_nan=False) + "\n",
                    encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--phase", choices=("download-model", "run", "cold"), required=True)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    setup()
    if args.phase == "download-model":
        load_candidate("phi")
    elif args.phase == "run":
        args.output.mkdir(parents=True, exist_ok=False)
        dump(args.output / "report.json", run())
    else:
        f = args.output / "report.json"
        old = json.loads(f.read_bytes())
        new = run(old["source"])
        require(new == old, "exact independent replay")
        dump(args.output / "cold.json", dict(status="COLD_EXACT", native_calls=len(new["rows"]),
             report_sha256=hashlib.sha256(f.read_bytes()).hexdigest(),
             native_outputs_regenerated=True, admission=False))
