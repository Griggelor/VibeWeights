#!/usr/bin/env python3
"""Build the self-contained PT06 Windows x64 ZIP using only the stdlib."""
from __future__ import annotations

import argparse
import hashlib
import shutil
import tempfile
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PYTHON_URL = "https://www.python.org/ftp/python/3.14.11/python-3.14.11-embed-amd64.zip"
# https://www.python.org/downloads/release/python-31411/ (Windows embeddable package 64-bit)
PYTHON_SHA256 = "52b9775fe08eb7344068fb2ea161482cd78fdccbbe921603271cd60aaaec5964"
MODULES = ("lesson_de", "lesson_weights", "lesson_chat", "link_de", "link_weights", "link_chat",
           "phrasing06", "dialogue06")


def build(output: Path, python_zip: Path | None = None) -> None:
    inputs = [ROOT / "scripts/portable05.py", ROOT / "docs/PT06_START.txt", ROOT / "LICENSE"]
    inputs += [ROOT / "src/vibeweights" / f"{name}.py" for name in MODULES]
    missing = [str(path) for path in inputs if not path.is_file()]
    if missing:
        raise FileNotFoundError("Missing PT05 input(s): " + ", ".join(missing))
    output = output.resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="vibeweights-pt05-") as temp:
        tmp = Path(temp)
        archive = tmp / "python.zip"
        if python_zip is None:
            with urllib.request.urlopen(PYTHON_URL, timeout=120) as response, archive.open("wb") as out:
                shutil.copyfileobj(response, out)
        else:
            shutil.copyfile(python_zip, archive)
        actual = hashlib.sha256(archive.read_bytes()).hexdigest()
        if actual != PYTHON_SHA256:
            raise ValueError(f"Python archive SHA256 mismatch: expected {PYTHON_SHA256}, got {actual}")
        stage = tmp / "stage"
        runtime = stage / "python"
        runtime.mkdir(parents=True)
        with zipfile.ZipFile(archive) as source:
            for info in source.infolist():
                # The official embeddable ZIP is flat. Reject unexpected paths.
                if info.is_dir() or Path(info.filename).name != info.filename or "\\" in info.filename:
                    raise ValueError(f"Unexpected Python archive entry: {info.filename}")
                with source.open(info) as src, (runtime / info.filename).open("wb") as dst:
                    shutil.copyfileobj(src, dst)
        for required in ("python.exe", "python314.zip", "python314._pth", "LICENSE.txt"):
            if not (runtime / required).is_file():
                raise ValueError(f"Python archive missing {required}")
        (runtime / "python314._pth").write_bytes(b"python314.zip\n.\n../src\n")
        package = stage / "src/vibeweights"
        package.mkdir(parents=True)
        (package / "__init__.py").write_bytes(b"")
        for name in MODULES:
            (package / f"{name}.py").write_bytes((ROOT / "src/vibeweights" / f"{name}.py").read_text(encoding="utf-8").encode("utf-8"))
        for path in inputs[:3]:
            (stage / path.name).write_bytes(path.read_text(encoding="utf-8").encode("utf-8"))
        for filename, target in (("START.cmd", '"%~dp0portable05.py" --dialogue'),
                                 ("DEMO.cmd", '"%~dp0portable05.py" --dialogue --demo'),
                                 ("SELBSTTEST.cmd", '"%~dp0portable05.py" --dialogue --self-test'),
                                 ("PT05.cmd", "-m vibeweights.link_chat"),
                                 ("PT04.cmd", "-m vibeweights.lesson_chat")):
            cmd = ("@echo off\r\nsetlocal DisableDelayedExpansion\r\ncd /d \"%~dp0\"\r\n"
                   "chcp 65001 >nul\r\n"
                   f'"%~dp0python\\python.exe" -I -B -X utf8 {target}\r\n'
                   "set \"VW_EXIT=%ERRORLEVEL%\"\r\n"
                   'if not "%VW_TEST%"=="1" pause\r\n'
                   "exit /b %VW_EXIT%\r\n")
            (stage / filename).write_bytes(cmd.encode("ascii"))
        with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as result:
            for path in sorted(stage.rglob("*")):
                if path.is_file():
                    entry = zipfile.ZipInfo(path.relative_to(stage).as_posix())
                    entry.create_system = 0
                    entry.external_attr = 0x20
                    result.writestr(entry, path.read_bytes(), zipfile.ZIP_DEFLATED, 9)
    print(f"Built {output}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "dist/VibeWeights-PT06-Windows-x64.zip")
    parser.add_argument("--python-zip", type=Path, help="Use a local copy of the pinned Python.org ZIP")
    args = parser.parse_args()
    build(args.output, args.python_zip)


if __name__ == "__main__":
    main()
