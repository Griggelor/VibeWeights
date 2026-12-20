"""Reproducible, dependency-free German lesson CLI. The live journal requires the repository."""
import argparse
from pathlib import Path
from zipfile import ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]


def build(dest):
    files = {"__main__.py": b"from vibeweights.lesson_chat import main\nmain()\n",
             "vibeweights/__init__.py": b""}
    files["START.txt"] = (ROOT / "docs/PT04_START.txt").read_bytes()
    files["LICENSE"] = (ROOT / "LICENSE").read_bytes()
    for name in ("lesson_chat", "lesson_de", "lesson_weights"):
        path = "vibeweights/" + name + ".py"
        files[path] = (ROOT / "src" / path).read_bytes()
    with ZipFile(dest, "x") as archive:
        for name, data in files.items():
            archive.writestr(ZipInfo(name), data)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dest", type=Path)
    build(parser.parse_args().dest)
