"""PT05 supplement. Intersect ambiguous examples and probe untouched names cold."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from vibeweights.link_chat import Classroom, UNKNOWN

WORLDS = ("Nord", "Süd")
SUBJECTS = "Alma Bero Cleo Dina Edda Finn Greta Hanna Ilse Jona Kira Leo".split()
# Answers are deliberately permuted across worlds and domains. The fact sets
# below are invariant to the world. Only the two example answers change.
CONTEXTS = (("Nord", "Paket", 0), ("Süd", "Paket", 3),
            ("Nord", "Tier", 2), ("Süd", "Tier", 1))
TEACHERS = ("Mira", "Nora")


def terms(i):
    code = chr(97 + i)
    return "Anker" + code, "Bogen" + code, tuple(p + code for p in ("Tal", "Burg", "See", "Dorf"))


def facts(world, domain, name, i):
    a, b, targets = terms(i)
    if i == 0:
        targets = ("Kiel", "Kiel", "Bonn", "Bonn")
    elif i == 1:
        targets = ("Gera", "Mainz", "Gera", "Mainz")
    if domain == "Paket":
        yield f"In {world} trägt Paket {name} das Zeichen {a}."
        yield f"In {world} hat Paket {name} die Farbe {b}."
        for mid, x, y in ((a, targets[0], targets[1]), (b, targets[2], targets[3])):
            yield f"In {world} führt {mid} im Standardversand nach {x}."
            yield f"In {world} führt {mid} im Expressversand nach {y}."
    else:
        yield f"In {world} hat Tier {name} das Futter {a}."
        yield f"In {world} hat Tier {name} das Spielzeug {b}."
        for mid, x, y in ((a, targets[0], targets[1]), (b, targets[2], targets[3])):
            yield f"In {world} führt {mid} am Morgen zu {x}."
            yield f"In {world} führt {mid} am Abend zu {y}."


def example(world, domain, k, i):
    target = (("Kiel", "Bonn")[k // 2], ("Gera", "Mainz")[k % 2])[i]
    if domain == "Paket":
        return f"Beispiel: In {world} geht Paket {TEACHERS[i]} nach {target}."
    return f"Beispiel: In {world} betreut {target} das Tier {TEACHERS[i]}."


def question(world, domain, name):
    if domain == "Paket":
        return f"Wohin geht Paket {name} in {world}?"
    return f"Wer betreut Tier {name} in {world}?"


def teach(chat, sentence):
    proposal = chat.reply(sentence)
    action = "Widerrufen." if sentence.startswith("Vergiss") else "Gelernt."
    if not proposal.endswith("Ja/Nein") or chat.reply("Ja") != action:
        raise ValueError((sentence, proposal))


def cold(chat, expected):
    questions = [question(w, d, name) for w, d, _ in CONTEXTS for name in SUBJECTS]
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "snapshot.json"
        path.write_bytes(chat.model.dumps())
        run = subprocess.run(
            [sys.executable, "-I", "-S", "-X", "utf8", "-c",
             "import sys; sys.path.insert(0,sys.argv.pop(1)); "
             "from vibeweights.link_chat import main; main()",
             str(ROOT / "src"), "--model", str(path)], cwd=tmp, encoding="utf-8",
            input="\n".join(questions + ["Ende", ""]), capture_output=True,
            check=True, timeout=60)
    got = run.stdout.splitlines()
    if run.stderr or len(got) != len(expected):
        raise ValueError((len(got), run.stderr))
    for prompt, truth, value in zip(questions, expected, got, strict=True):
        if truth != value:
            raise ValueError((prompt, truth, value))
    return dict(correct=len(got), abstained=got.count(UNKNOWN),
                answers_sha256=hashlib.sha256("\n".join(got).encode()).hexdigest())


def experiment(reverse):
    chat = Classroom()
    rows = [line for world, domain, _ in CONTEXTS
            for i, name in enumerate((*TEACHERS, *SUBJECTS))
            for line in facts(world, domain, name, i)]
    for sentence in reversed(rows) if reverse else rows:
        teach(chat, sentence)
    steps = {}
    truth = [terms(i)[2][k] for _, _, k in CONTEXTS for i in range(2, 2 + len(SUBJECTS))]
    block = [UNKNOWN] * len(SUBJECTS) + truth[len(SUBJECTS):]
    first, second = (1, 0) if reverse else (0, 1)
    for context in CONTEXTS:
        teach(chat, example(*context, first))
    steps["one"] = cold(chat, [UNKNOWN] * len(truth))
    for context in CONTEXTS:
        teach(chat, example(*context, second))
    steps["intersection"] = cold(chat, truth)
    teach(chat, f"Vergiss das Beispiel für Paket {TEACHERS[first]} in Nord.")
    steps["withdraw"] = cold(chat, block)
    teach(chat, example(*CONTEXTS[0], first))
    # Contradict the first context using a third teacher. No probe name is taught.
    for sentence in facts("Nord", "Paket", "Zora", 14):
        teach(chat, sentence)
    teach(chat, f"Beispiel: In Nord geht Paket Zora nach {terms(14)[2][3]}.")
    steps["conflict"] = cold(chat, block)
    teach(chat, "Vergiss das Beispiel für Paket Zora in Nord.")
    steps["recovered"] = cold(chat, truth)
    teach(chat, f"Vergiss den Standardversand für {terms(2)[0]} in Nord.")
    steps["missing"] = cold(chat, [UNKNOWN] + truth[1:])
    return steps


def run():
    forward, reverse = experiment(False), experiment(True)
    if forward != reverse:
        raise ValueError("Reihenfolge verändert die Vorhersage")
    return dict(contexts=CONTEXTS, new_names=SUBJECTS, objects_per_context=len(SUBJECTS),
                facts_before_examples=336, cold_processes=12, forward=forward, reverse=reverse)


if __name__ == "__main__":
    print(json.dumps(run(), sort_keys=True, indent=2))
