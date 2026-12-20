"""PT06T regression controls on the previous course only."""
from contextlib import contextmanager
from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from trial_scope06s import LIVE, corpus, heads, laboratory, pair, parse, setup, start
from vibeweights.transfer06t import Classroom, Dialog, Refused, grounding

A = "Beobachtung mit Antwort Stern: Wie lautet die Kennung von Ada im Gebiet Albrecht?"
B = "Beobachtung mit Antwort Welle: In Britta, welches Merkmal verzeichnet man für Benno?"
A2 = "Beobachtung mit Antwort Raute: Wie lautet die Kennung von Clara im Gebiet Cosima?"
B2 = "Beobachtung mit Antwort Segel: In Dora, welches Merkmal verzeichnet man für David?"
FIRST = "Wie lautet die Kennung von Elina im Gebiet Edgar?"
SECOND = "In Edgar, welches Merkmal verzeichnet man für Elina?"


@pytest.fixture
def course(tmp_path):
    tasks = corpus()
    profiles, sensor = setup(tasks, False)
    path = tmp_path / "lesson.db"
    with laboratory(path, profiles, sensor) as pop:
        start(pop, sensor, tasks, 0)
    bank = grounding(tasks)

    @contextmanager
    def open_session(references=bank):
        with laboratory(path, profiles, sensor) as pop:
            yield Classroom(pop, sensor, LIVE, references)
    return open_session, bank, next(t for t in tasks if t["kind"] == "sign")


def teach(dialog, *lines):
    return [dialog.reply(line) for line in lines]


def test_atomic_pair_independent_withdrawal_and_provenance(course):
    reopen, bank, sign = course
    with reopen() as e:
        before = heads(e.pop)
        d = Dialog(e)
        replies = teach(d, A, B, A2, B2)
        assert "erste Form" in replies[1] and "zweite Form" in replies[2]
        assert "Ja/Nein" in replies[3] and not e.describe_active()
        assert "Ereignisse 1 und 2" in d.reply("Ja")
        first = next(i for i in (1, 2) if e._target(i)["pattern"][0] == "wie")
        assert e._target(first)["support"][0][0] == A
        assert e.identify(FIRST) == e.identify(SECOND) == e.identify(sign["local"][0]["text"])
        ex = e.local(FIRST, "Baum", e.version())
        assert e._target(ex)["projection"][0][0] == FIRST
        e.withdraw(first, e.version())
        assert before == heads(e.pop)
    with reopen() as e:
        with pytest.raises(Refused):
            e.check(FIRST, "Baum")
        assert e.check(SECOND, "Baum") and e.last["source"] == "local"
        e.withdraw(ex, e.version())
        assert e.check(SECOND, "Sonne") and e.last["source"] == "social"
    with pytest.raises(ValueError):
        with reopen(bank.revise(parse(sign["held"][0]["fact"]))):
            pass


def test_no_overwrite_on_conflict_or_missing_controls(course):
    reopen, _, sign = course
    with reopen() as e:
        d = Dialog(e)
        assert "bestätigt" in teach(d, A, A2, "Ja")[-1]
        version = e.version()
        # The same surface is now paired with real evidence for another topic.
        other = next(f for f in corpus() if f["kind"] == "food")
        lines = []
        for row in other["teach"]:
            q = parse(row["fact"])
            lines.append(f"Beobachtung mit Antwort {q.value}: Wie lautet die Kennung "
                         f"von {q.key} im Gebiet {q.world}?")
        assert "überdecken" in teach(d, *lines)[-1]
        d.reply("Ja")
        assert e.version() == version and e.check(FIRST, "Sonne")
        with pytest.raises(Refused, match="Gegenproben"):
            e.topic([pair(row, True) for row in sign["change"]], version)
        assert e.version() == version and not e.last["calls"]
        for unsafe in (FIRST.replace("die", "nicht die"), FIRST.replace("Elina", "Edgar"),
                       FIRST.replace("Wie lautet", "Lautet wie"), FIRST + " Ja"):
            with pytest.raises(ValueError):
                e.identify(unsafe)


def test_partial_and_stale_dialogues_do_not_learn(course):
    reopen, _, sign = course
    with reopen() as e:
        d = Dialog(e)
        for turns in ((A, B, "Nein"), (A, B, A, "Ja"), (A, B, A2, B2, "Abbruch"),
                      (A, A2, FIRST), (A, B, A2, B2.replace("Segel", "Stern"))):
            teach(d, *turns, "Ja")
            assert not e.describe_active()
        teach(d, A, B, A2, B2)
        e.local(*pair(sign["local"][0], True), e.version())
        assert "geändert" in d.reply("Ja")
        assert len(e.describe_active()) == 1
        teach(d, A, A2)
    with reopen() as e:
        Dialog(e).reply("Ja")
        assert len(e.describe_active()) == 1
        with pytest.raises(Refused):
            e.identify(FIRST)


def test_two_ambiguous_observations_and_failed_pair_rollback(course, monkeypatch):
    reopen, bank, _ = course
    for fact in ("In Albrecht hat Paket Ada die Farbe Stern.",
                 "In Britta hat Paket Benno die Farbe Welle."):
        bank = bank.revise(parse(fact))
    with reopen(bank) as e:
        assert all("eindeutig" in r for r in teach(Dialog(e), A, B))
        assert not e.describe_active()
        original = e._append

        def fail_second(number, previous, item):
            if number == 2:
                raise RuntimeError("interrupted")
            original(number, previous, item)

        monkeypatch.setattr(e, "_append", fail_second)
        # Use four unambiguous examples from another topic.
        other = next(f for f in corpus() if f["kind"] == "toy")
        turns = []
        for i, row in enumerate(other["teach"] + other["practice"]):
            q = parse(row["fact"])
            text = (f"Wo spielt {q.key} im Gebiet {q.world}?" if i % 2 == 0 else
                    f"In {q.world}, welches Spielzeug liebt {q.key}?")
            turns.append(f"Beobachtung mit Antwort {q.value}: {text}")
        before = e.version()
        with pytest.raises(RuntimeError, match="interrupted"):
            e.confirm_language(turns, before)
        assert e.version() == before and not e.describe_active()
