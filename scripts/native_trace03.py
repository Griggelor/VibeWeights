"""Frozen first-token and full-sequence diagnosis on the 16 already practised prompts."""
import argparse
from pathlib import Path

from check_transfer03 import ARCHIVE, ARMS, audit, digest, read
from diagnose_transfer03 import CLASSES
from pt02_data import check, encode
from pt02_score import PARENT


def run(arm):
    import torch
    from pt01_diagnose import measure, restore
    from probe_native_bootstrap_comparison import load_candidate, model_hash

    training = read(ARCHIVE / "training.json")
    original = read(ARCHIVE / f"practice-{arm}.json")
    model, tok, info = load_candidate("phi", offline=True, expected=training["source"])
    check(model_hash(model) == PARENT, "base identity")
    trace = None
    if arm != "parent":
        trace = restore(model, training["arms"][arm], Path("received") / f"{arm}-delta.safetensors")
    check(model_hash(model) == original["state"], "reconstructed model")
    rows, vectors = [], []
    with torch.inference_mode():
        for family in CLASSES:
            for question in original["rows"][family]:
                if "-" not in question["key"]:
                    continue
                row = dict(family=family, key=question["key"], group="practice", prompt=question["question"])
                report, vec = measure(model, tok, info, row, trace, labels=CLASSES)
                check(report["answer"] == question["answer"], "original free answer and prefix")
                rows.append(dict(**row, **report))
                if vec is not None:
                    vectors.append(vec)
                print(arm, len(rows), row["key"], report["answer"]["text"], flush=True)
    check(len(rows) == 16 and model_hash(model) == original["state"], "frozen practice only")
    geometry = None
    if vectors:
        check(len(vectors) == len(rows), "all residual vectors")
        v = torch.stack(vectors).double()
        unit = torch.nn.functional.normalize(v, dim=1)
        geometry = dict(norms=v.norm(dim=1).tolist(), cosine=(unit @ unit.T).tolist())
    return dict(arm=arm, state=original["state"], rows=rows, geometry=geometry,
                native_calls=len(rows), training_steps=0, admission=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("arm", choices=ARMS)
    parser.add_argument("phase", choices=("download", "measure", "cold"))
    args = parser.parse_args()
    from probe_native_private_observation_reception import setup
    from probe_native_bootstrap_comparison import load_candidate
    setup()
    if args.phase == "download":
        audit()
        load_candidate("phi")
        return
    folder = Path("output")
    folder.mkdir(exist_ok=True)
    path = folder / "report.json"
    raw = encode(run(args.arm))
    if args.phase == "measure":
        check(not path.exists(), "fresh output")
        path.write_bytes(raw)
    else:
        check(path.read_bytes() == raw, "cold reproduction")
        (folder / "cold.json").write_bytes(encode(dict(status="COLD_EXACT", report_sha256=digest(path))))


if __name__ == "__main__":
    main()
