"""Rebuild ZIP layout temporarily and validate the archived synthetic evidence."""
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from audit_lab04 import velocity, journal, episode, scope, intervention, arithmetic

ROOT = Path(__file__).resolve().parents[1] / "docs" / "evidence" / "2026-12-19"


def main():
    manifest = json.loads((ROOT / "manifest.json").read_bytes())
    with TemporaryDirectory() as work:
        directory = Path(work)
        for name, metadata in manifest.items():
            if not name.replace("-", "").replace("_", "").isalnum():
                raise ValueError(name)
            with ZipFile(directory / (name + ".zip"), "w") as archive:
                for path, digest in metadata["files"].items():
                    if path not in ("report.json", "cold.json", "host.json",
                                    "result/report.json", "result/cold.json"):
                        raise ValueError(path)
                    content = (ROOT / name / path).read_bytes()
                    if sha256(content).hexdigest() != digest:
                        raise ValueError(name + "/" + path)
                    archive.writestr(path, content)
        for verify in (velocity, journal, episode, scope, intervention, arithmetic):
            verify(directory)


if __name__ == "__main__":
    main()
