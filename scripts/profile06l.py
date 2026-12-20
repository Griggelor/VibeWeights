"""Post-trial integration. Mix all sixteen new patterns in a single profile."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from vibeweights.apprentice06l import Apprentice
from vibeweights.link_de import parse
from vibeweights.link_weights import Links

DATA = ROOT / "docs/evidence/pt06l/context.json"


def expect(condition, message):
    if not condition:
        raise ValueError(message)


def execute(directory, argv, lines):
    proc = subprocess.run(
        [sys.executable, "-I", "-S", "-X", "utf8", "-c",
         "import sys; sys.path.insert(0,sys.argv.pop(1)); "
         "from vibeweights.apprentice06l import main; main()",
         str(ROOT / "src"), *argv], input="\n".join([*lines, "Ende", ""]), cwd=directory,
        encoding="utf-8", capture_output=True, check=True, timeout=60)
    outputs = proc.stdout.splitlines()
    expect(len(outputs) == len(lines) and not proc.stderr, "incomplete turns")
    return outputs


def cycle(directory, reverse):
    families = json.loads(DATA.read_bytes())
    if reverse:
        families.reverse()
    examples = list(dict.fromkeys(r["fact"] for f in families for r in f["demonstrations"]))
    tests = [r for f in families for r in f["tests"]]
    facts = [r for r in tests if parse(r["meaning"]).action == "teach"]
    questions = [r for r in tests if parse(r["meaning"]).action == "ask"]
    expect(len(examples) == len(facts) == len(questions) == 16, "coverage")
    expect({r["fact"] for r in facts} == {r["fact"] for r in questions}, "unpaired tasks")
    lines = [turn for sentence in examples for turn in (sentence, "Ja")]
    for family in families:
        for record in family["demonstrations"]:
            text = record["text"]
            answer = parse(record["fact"]).value
            prefix = f"Beobachtung mit Antwort {answer}: " if text.endswith("?") else "Beobachtung: "
            lines.append(prefix + text)
        lines.append("Ja")
    out = execute(directory, ["--save", "profile.json"], lines)
    expect(out.count("Gelernt.") == 32, "learning confirmations")
    initial = Apprentice.loads((directory / "profile.json").read_bytes())
    expected = Links()
    for sentence in examples:
        expected = expected.revise(parse(sentence))
    expect(len(initial.grammar.forms) == 16 and initial.model == expected, "profile isolation")
    prompts = [r["text"] for r in questions]
    answers = [parse(r["fact"]).value for r in questions]
    runs = lambda n: execute(directory, ["--model", n + ".json"], prompts)
    expect(runs("profile") == ["Unbekannt."] * 16, "premature knowledge")
    lines = [turn for record in facts for turn in (record["text"], "Ja")]
    out = execute(directory, ["--resume", "profile.json", "--save", "taught.json"], lines)
    expect(out[1::2] == ["Gelernt."] * 16, "fact confirmations")
    for record in facts:
        expected = expected.revise(parse(record["fact"]))
    actual = Apprentice.loads((directory / "taught.json").read_bytes())
    expect(actual.model == expected and actual.grammar.dumps() == initial.grammar.dumps(), "exact state")
    expect(runs("taught") == answers, "cold answers")
    to_remove = "Vergiss Formulierung: " + prompts[0]
    outcome = execute(directory, ["--resume", "taught.json", "--save", "edited.json"],
                      [to_remove, "Ja"])
    expect(outcome[-1] == "Widerrufen.", "withdrawal")
    kind = parse(questions[0]["meaning"]).kind
    output = runs("edited")
    removed = [i for i, record in enumerate(questions) if parse(record["meaning"]).kind == kind]
    expect(len(removed) == 2, "wrong family size")
    for i, value in enumerate(output):
        if i in removed:
            expect("eindeutig" in value and answers[i] not in value, "still active")
        else:
            expect(value == answers[i], "unrelated loss")
    check = execute(directory, ["--model", "edited.json"], [r["meaning"] for r in questions])
    expect(check == answers, "facts lost")
    expect(runs("taught") == answers, "old snapshot changed")
    return dict(processes=8, confirmed_forms=16, seen_facts=16, initial_unknown=16,
                new_facts=16, cold_answers=16, removed_kind=kind, revoked_questions=2,
                unaffected=14, canonical_retained=16, earlier_snapshot_retained=16,
                grammar_sha256=sha256(initial.grammar.dumps()).hexdigest())


def run():
    report = []
    for reverse in (False, True):
        with tempfile.TemporaryDirectory() as tmp:
            report.append(cycle(Path(tmp), reverse))
    expect(report[0]["grammar_sha256"] == report[1]["grammar_sha256"], "order dependence")
    return report


if __name__ == "__main__":
    print(json.dumps(run(), sort_keys=True, indent=2))
