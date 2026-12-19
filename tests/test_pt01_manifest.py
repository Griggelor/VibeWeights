import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile


def test_all_generated_files_have_pinned_bytes():
    root = Path(__file__).resolve().parents[1]
    expected = json.loads((root / "docs" / "transfer01_files.json").read_bytes())
    with tempfile.TemporaryDirectory() as work:
        out = Path(work) / "data"
        subprocess.run([sys.executable, str(root / "scripts" / "prepare_transfer_01.py"), str(out)], check=True)
        assert len(expected) == 16
        assert {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in out.iterdir()} == expected
        assert all(b"\r" not in p.read_bytes() for p in out.iterdir())
