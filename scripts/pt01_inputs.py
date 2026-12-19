"""Public synthetic development questions. No expected-answer files read here."""
from pathlib import Path
import hashlib
import json
import re

MANIFEST = Path(__file__).resolve().parents[1] / "docs" / "transfer01_files.json"
WORLDS = {"fabric": ("dorin", "pelan"), "lamp": ("rensa", "votin")}
OTHER = {"fabric": "velis", "lamp": "narun"}


def read_file(root, name):
    raw = (root / name).read_bytes()
    if hashlib.sha256(raw).hexdigest() != json.loads(MANIFEST.read_bytes())[name]:
        raise ValueError(name)
    return json.loads(raw)


def inputs(root, family, split):
    for x in read_file(root, split + "-questions.json"):
        if x["family"] == family:
            yield x["object"], x["question"]
    for x in read_file(root, split + "-controls.json"):
        if x["key"].startswith(family + "-"):
            yield x["key"], x["question"]


def prompts(root, family, lookup):
    worlds = WORLDS[family]
    for key, text in inputs(root, family, "development"):
        names = [w for w in (*worlds, OTHER[family]) if w in re.findall("[a-z]+", text.lower())]
        if len(names) > 1:
            raise ValueError("ambiguous world")
        world = names[0] if names else None
        for arm in ("blind", "scoped", "both", "reverse"):
            requested = () if not world or arm == "blind" else (
                (world,) if arm == "scoped" else worlds if arm == "both" else worlds[::-1])
            rules = [v for w in requested if (v := lookup(w)) is not None]
            yield {"key": key, "arm": arm, "world": world, "prompt": " ".join(rules + [text])}
