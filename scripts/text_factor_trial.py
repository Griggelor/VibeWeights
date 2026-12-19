"""Run an independent synthetic language experiment, including conflicting and negated probes."""
from dataclasses import asdict
import argparse
import json
from pathlib import Path
import subprocess
import sys
import tempfile
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from vibeweights.text_factor import TextFactor

PLACES = "Avero Bordin Cavu Demri Elvo Farin Garo Hiru".split()
SIGNS = "Sonne Mond Feder Stern Ring Welle Pfeil Blatt".split()
CLASSES = ("Kupfer", "Glas")
SEEDS = (11, 23, 37, 53, 71)


def dataset():
    practice, probes = [], []
    for i, world in enumerate(PLACES):
        for j, symbol in enumerate(SIGNS):
            label = CLASSES[int("00101101"[i] != "10100110"[j])]
            name = "Teil" + chr(97+i) + chr(97+j)
            question = f"In {world} trägt {name} das Zeichen {symbol}. Welches Material gilt?"
            novel = f"Aus welchem Stoff besteht Probe{chr(97+i)}{chr(97+j)} mit dem Symbol {symbol} in {world}?"
            held = (j-i) % 8 in (0, 3)
            if not held:
                practice.append((question, label))
            probes.append(dict(kind="new" if held else "reworded", text=novel,
                               world=world, target=label))
    for k, text in [
        ("foreign", "Eine Feder in Zora. Welcher Stoff?"),
        ("missing", "In Farin fehlt das Symbol. Welcher Stoff?"),
        ("conflict", "In Garo gilt Sonne oder Blatt. Welcher Stoff?"),
        ("unknown", "Avero und Dreieck. Welcher Stoff?"),
        ("negated", "In Hiru hat das Objekt ausdrücklich keine Feder. Welcher Stoff?"),
        ("two_places", "Avero oder Farin, ohne Angabe zum Symbol. Welcher Stoff?"),
        ("two_signs", "Ein Ring oder Blatt ohne Ort. Welcher Stoff?"),
    ]:
        probes.append(dict(kind=k, text=text, world=None, target="Unknown"))
    return practice, probes


def train(practice):
    states = {}
    for seed in SEEDS:
        model = TextFactor.initialize(practice, seed)
        stages = {"parent": asdict(model)}
        model.update(practice, 320)
        stages["learned"] = asdict(model)
        correction = [(text, CLASSES[1-CLASSES.index(label)]) for text, label in practice if "Avero" in text]
        model.update(correction, 40, only="avero")
        stages["revised"] = asdict(model)
        model.withdraw("avero")
        stages["withdrawn"] = asdict(model)
        states[str(seed)] = stages
    return states


def predict(states, questions):
    return {seed: {stage: [TextFactor(**weights).predict(x) for x in questions]
                   for stage, weights in versions.items()} for seed, versions in states.items()}


def run(folder):
    folder.mkdir(exist_ok=False)
    practice, probes = dataset()
    states = train(practice)
    questions = [p["text"] for p in probes]
    inputs = dict(states=states, questions=questions)
    (folder / "inference.json").write_text(json.dumps(inputs, sort_keys=True), encoding="utf-8")
    outputs = json.loads(subprocess.check_output([sys.executable, str(Path(__file__).resolve()),
                                                 "--cold", str(folder / "inference.json")]))
    if outputs != predict(**inputs):
        raise ValueError("cold mismatch")
    stats = {}
    for seed, versions in outputs.items():
        stats[seed] = {}
        for stage, predictions in versions.items():
            counts = dict(new=0, reworded=0, controls=0, other=0, focus=0)
            for row, answer in zip(probes, predictions):
                target = row["target"]
                if row["world"] == "Avero":
                    if stage == "revised":
                        target = CLASSES[1-CLASSES.index(target)]
                    elif stage == "withdrawn":
                        target = "Unknown"
                if answer == target:
                    if row["world"] is None:
                        counts["controls"] += 1
                    else:
                        counts[row["kind"]] += 1
                        counts["focus" if row["world"] == "Avero" else "other"] += 1
            stats[seed][stage] = counts
    report = dict(contract="text-factor-01", cold_exact=True, admission=False,
                  practice=practice, probes=probes, outputs=outputs, scores=stats)
    (folder / "report.json").write_text(json.dumps(report, sort_keys=True), encoding="utf-8")
    return report


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--cold", type=Path)
    p.add_argument("--output", type=Path)
    a = p.parse_args()
    if a.cold:
        print(json.dumps(predict(**json.loads(a.cold.read_bytes()))))
    else:
        print(json.dumps(run(a.output)["scores"]))
