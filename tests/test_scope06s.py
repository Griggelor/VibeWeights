"""Regression controls on old PT06R material, separate from the new stream."""
from contextlib import contextmanager
from pathlib import Path
import sys
from shutil import copyfile

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from trial_relearn06r import (LIVE, Sensor, corpus, heads, laboratory, parse, profiles,
                             rehearse, supervision, weights)
from vibeweights.dialog06s import Dialog, Refused
from vibeweights.scope06s import Classroom


def pair(row, other=False):
    return row["text"], parse(row["decoy" if other else "fact"]).value


@pytest.fixture
def course(tmp_path):
    tasks = corpus()
    snapshots, _ = profiles(tasks, False)
    sensor = Sensor.fit([row["text"] for f in tasks for row in f["teach"]])
    path = tmp_path / "live.db"
    with laboratory(path, snapshots, sensor) as pop:
        lessons = [supervision(r) for f in tasks for r in (f["teach"][0], *f["practice"])]
        rehearse(pop, sensor, lessons, session=LIVE, control="control")
    @contextmanager
    def open_session(controls=(), *, fresh=None, review="after"):
        target = path
        if fresh is not None:
            target = tmp_path / f"separate-{fresh}.db"
            copyfile(path, target)
        with laboratory(target, snapshots, sensor) as pop:
            yield Classroom(pop, sensor, LIVE, controls, review=review)
    return {f["kind"]:f for f in tasks}, open_session


def test_local_layers_reopen_and_address_isolation(course):
    data, reopen = course
    a,b = data["sign"]["before"][:2]
    same_names = data["color"]["before"][0]
    with reopen() as e:
        frozen = heads(e.pop)
        initial = e.version()
        first = e.local(a["text"], "Quarz", initial)
        assert e.check(a["text"], "Quarz") and e.last["source"] == "local"
        assert not e.check(*pair(a)) and e.check(*pair(b)) and e.check(*pair(same_names))
        with pytest.raises(ValueError):
            e.withdraw(first, initial)
        second = e.local(a["text"], "Jade", e.version())
        unrelated = e.local(b["text"], "Gold", e.version())
    with reopen() as e:
        assert e.check(a["text"], "Jade") and not e.check(a["text"], "Quarz")
        e.withdraw(second, e.version())
        assert e.check(a["text"], "Quarz")
        e.withdraw(first, e.version())
        assert e.check(*pair(a)) and e.check(b["text"], "Gold")
        with pytest.raises(Refused):
            e.withdraw(second, e.version())
        e.withdraw(unrelated, e.version())
        assert heads(e.pop) == frozen


def test_missing_overlapping_and_opposed_controls(course):
    data, reopen = course
    a, b, control, held = data["sign"]["before"]
    hints = [pair(a, True), pair(b, True)]
    for i, checks in enumerate(([], [pair(a, True)], [pair(control)], [pair(data["color"]["before"][2])])):
        with reopen(checks, fresh=i) as e:
            old = e.version()
            with pytest.raises(Refused):
                e.topic(hints, old)
            assert e.version() == old and e.check(*pair(held))
    with reopen([pair(control, True)]) as e:
        frozen = heads(e.pop)
        for examples in ([hints[0],hints[0]], [hints[0],pair(b)]):
            with pytest.raises(Refused):
                e.topic(examples, e.version())
        e.local(a["text"], "Gold", e.version())
        with pytest.raises(Refused):
            e.topic(hints, e.version())
        assert heads(e.pop) == frozen


def test_two_flips_then_retract_older_transition(course):
    data, reopen = course
    a,b,c,d = data["sign"]["before"]
    schedule = [pair(c,True), pair(c)]
    with reopen(schedule) as e:
        previous = weights(e.pop, e.sensor, list(data.values()))
        first = e.topic([pair(a,True), pair(b,True)], e.version())
        assert e.check(*pair(d, True))
    with pytest.raises(ValueError, match="changed control schedule"):
        with reopen([pair(c)]):
            pass
    with reopen(schedule) as e:
        second = e.topic([pair(a), pair(b)], e.version())
        assert e.check(*pair(d))
        local_id = e.local(data["color"]["before"][0]["text"], "Purpur", e.version())
        e.withdraw(first, e.version())
        assert e.check(*pair(d)) and e.check(data["color"]["before"][0]["text"], "Purpur")
        e.withdraw(second, e.version())
        assert weights(e.pop, e.sensor, list(data.values())) == previous
        assert e.preview(local_id)


def test_atomic_rollback_and_old_evidence_binding(course, monkeypatch):
    data, reopen = course
    a,b,c,d = data["sign"]["before"]
    with reopen([pair(c, True)]) as e:
        hints = [pair(a,True),pair(b,True)]
        marker = e.version()
        def fail(*args):
            raise RuntimeError("interrupted receipt")
        with monkeypatch.context() as m:
            m.setattr(e,"_append",fail)
            with pytest.raises(RuntimeError):
                e.topic(hints,marker)
        assert e.version() == marker and e.check(*pair(d))
        event = e.topic(hints,marker)
        good = e.version()
        with monkeypatch.context() as m:
            m.setattr(e,"_append",fail)
            with pytest.raises(RuntimeError):
                e.withdraw(event,good)
        assert e.version() == good and e.check(*pair(d,True))
        key = e._target(event)["check"]
        with e.db:
            e.db.execute("UPDATE social_episodes_v1 SET receipt_sha=? WHERE session=? AND episode=?",
                         ("0"*64,LIVE,key))
        with pytest.raises(ValueError):
            e.withdraw(event,good)


def test_damaged_journal_and_wrong_session(course):
    data, reopen = course
    with reopen() as e:
        e.local(data["sign"]["before"][0]["text"], "Gold", e.version())
        with pytest.raises(ValueError):
            Classroom(e.pop,e.sensor,"another")
        with e.db:
            e.db.execute("DELETE FROM scope_events06s WHERE session=? AND number=1",(LIVE,))
        with pytest.raises(ValueError):
            e.version()
    with pytest.raises(ValueError):
        with reopen():
            pass


def test_dialog_confirmation_and_restart(course):
    data, reopen = course
    a,b,c,d = data["sign"]["before"]
    def teach(dlg,row):
        dlg.reply(row["text"])
        return dlg.reply("Richtig ist " + pair(row,True)[1] + ".")
    with reopen([pair(c,True)]) as e:
        dlg = Dialog(e)
        assert "Nur dieser Fall" in teach(dlg,a)
        dlg.reply("Ganze Frageform")
        teach(dlg,b)
        assert e.check(*pair(d))
    with reopen([pair(c,True)]) as e:
        dlg = Dialog(e)
        dlg.reply("Ja")
        assert e.check(*pair(d))
        teach(dlg,a)
        dlg.reply("Ganze Frageform")
        teach(dlg,b)
        assert "Ereignis 1" in dlg.reply("Ja") and e.check(*pair(d,True))
        assert "Partnerwahl" in dlg.reply("Widerrufe 1")
        dlg.reply("Ja")
        assert e.check(*pair(d))


def test_retract_first_of_three_different_fact_sources(tmp_path):
    from dataclasses import replace
    from trial_teams06n import Links, VariantApprentice, tutor

    sign = next(f for f in corpus() if f["kind"] == "sign")
    sensor = Sensor.fit([row["text"] for row in sign["teach"]])
    profiles_by_id = {"reader":tutor([sign])}
    for owner in ("alpha","beta","gamma"):
        bank = Links()
        if owner == "alpha":
            for row in sign["practice"]:
                bank = bank.revise(parse(row["fact"]))
        for row in sign["before"]:
            fact = parse(row["decoy" if owner == "beta" else "fact"])
            if owner == "gamma":
                fact = replace(fact, value="Quarz")
            bank = bank.revise(fact)
        profiles_by_id[owner] = VariantApprentice(bank).dumps()
    a,b,c,d = sign["before"]
    with laboratory(tmp_path/"three.db", profiles_by_id, sensor) as pop:
        lessons = [supervision(r) for r in (sign["teach"][0], *sign["practice"])]
        rehearse(pop, sensor, lessons, session=LIVE, control="control")
        e = Classroom(pop, sensor, LIVE, [pair(c,True),(c["text"],"Quarz")])
        first = e.topic([pair(a,True),pair(b,True)], e.version())
        assert e.check(*pair(d,True))
        last = e.topic([(r["text"],"Quarz") for r in (a,b)], e.version())
        e.withdraw(first, e.version())
        assert e.check(d["text"],"Quarz") and "gamma" in e.last["members"]
        e.withdraw(last, e.version())
        assert e.check(*pair(d)) and "alpha" in e.last["members"]


def test_two_checks_must_be_disjoint_and_agree(course):
    data, reopen = course
    a,b,c,d = data["sign"]["before"]
    hints = [pair(a,True), pair(b,True)]
    for i, controls in enumerate(([pair(c,True)], [pair(c,True),pair(c,True)],
                                  [pair(c,True),pair(d)], [pair(c),pair(d,True)])):
        with reopen(controls, fresh=10+i, review="both") as e:
            before = e.version()
            with pytest.raises(Refused) as refused:
                e.topic(hints, before)
            if i == 1:
                assert "Lehrbeispiele und Kontrollfälle" in str(refused.value)
            assert before == e.version()
            assert e.last["calls"] == (0,0,24,6)[i]
