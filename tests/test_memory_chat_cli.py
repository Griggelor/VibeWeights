"""Run the documented chat command against a real temporary journal."""
import os
import subprocess
import sys

from vibeweights.paths import project_root


def test_new_process_recalls_only_confirmed_facts(tmp_path):
    def run(session, world, *lines):
        env = dict(os.environ, PYTHONIOENCODING="utf-8",
                   PYTHONPATH=str(project_root() / "src"))
        args = [sys.executable, "-m", "vibeweights.memory_chat",
                "--journal", str(tmp_path / "demo.sqlite"), "--owner", "alice",
                "--world", world, "--session", session]
        result = subprocess.run(args, input="\n".join((*lines, "Ende", "")),
                                capture_output=True, encoding="utf-8", env=env,
                                check=True, timeout=90)
        return result.stdout.splitlines()

    first = run("eins", "nord-fiction", "Die Farbe von Luma ist rot.", "Ja",
                "Der Standort von Luma ist Bonn.", "Ja", "Und die Farbe?",
                "Jetzt Farbe: blau", "Ja", "Jetzt Farbe: grün", "Nein")
    assert "> rot" in first
    second = run("zwei", "nord-fiction", "Welche Farbe hat Luma?", "Und der Standort?")
    assert "> blau" in second and "> Bonn" in second
    assert "> Unbekannt." in run("drei", "sued-fiction", "Welche Farbe hat Luma?")
