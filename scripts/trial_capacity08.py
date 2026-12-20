"""PT08A. Measure actual local corrections, restart, page shifts and recovery."""
from contextlib import contextmanager
import json
from pathlib import Path
import sys
import tempfile
import time

from trial_novel06t import novel_tasks
from trial_transfer06t import (Classroom, Dialog, LIVE, clone, grounding, heads, laboratory,
                             pair, parse, require, setup, start, text)
from vibeweights.lesson_weights import WIDTH
from vibeweights.pages08 import PagedClassroom
from vibeweights.retention07 import marker, require_marker


def case(f, i, variant=False):
    first = f["teach"][0]
    old = parse(first["fact"])
    suffix = chr(97 + i // 26) + chr(97 + i % 26)
    key, world = "Ladung" + suffix, "Gebiet" + suffix
    line = text(f, first, 0) if variant else first["text"]
    return line.replace(old.key, key).replace(old.world, world), "Wert" + suffix


def check(e, f, size, offset=0):
    before = e.version()
    for i in range(offset, size):
        for variant in (False, True):
            line, value = case(f, i, variant)
            result = e.diagnose(line, value)
            require(result["correct"] and result["source"] == "local" and
                    result["calls"] == 0 and result["released"] is None, "lost local correction")
    require(before == e.version(), "read changed state")
    return 2 * (size - offset)


def run():
    tasks = novel_tasks()
    sign, color = [next(f for f in tasks if f["kind"] == k) for k in ("sign", "color")]
    profiles, sensor = setup(tasks, False)
    references = grounding(tasks)

    @contextmanager
    def opened(path, cls=PagedClassroom):
        with laboratory(path, profiles, sensor) as pop:
            yield cls(pop, sensor, LIVE, references)

    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        old, path = root / "old.db", root / "pages.db"
        with laboratory(old, profiles, sensor) as pop:
            start(pop, sensor, tasks, 0)
            clone(pop.db, path)
            initial = heads(pop)
        for file, cls in ((old, Classroom), (path, PagedClassroom)):
            with opened(file, cls) as e:
                d = Dialog(e)
                for row in sign["teach"]:
                    d.reply(f"Beobachtung mit Antwort {pair(row)[1]}: {text(sign, row, 0)}")
                require("bestätigt" in d.reply("Ja"), "new language")
        with opened(old, Classroom) as e:
            for i in range(64):
                e.local(*case(sign, i), e.version())
            prior = marker(e)
            try:
                e.local(*case(sign, 64), e.version())
            except ValueError as exc:
                require("Maximal 64" in str(exc) and marker(e) == prior, "wrong limit")
            else:
                raise ValueError("unexpected baseline capacity")
        with opened(old, Classroom) as e:
            require_marker(e, prior)
            baseline = check(e, sign, 64)
            require(heads(e.pop) == initial, "baseline changed heads")

        stages = []
        ids = []
        for n in (64, 65, 128, 256):
            t = time.perf_counter()
            with opened(path) as e:
                for i in range(len(ids), n):
                    ids.append(e.local(*case(sign, i, i % 2), e.version()))
                saved = marker(e)
            written = time.perf_counter()
            with opened(path) as e:
                require_marker(e, saved)
                correct = check(e, sign, n)
                require(e.check(*pair(color["held"][0])) and e.last["source"] == "social",
                        "unrelated social control")
                pages = e._material(e._load()[0])
                count = sum(len(bank.weights) * WIDTH for block in pages.blocks.values()
                            for bank in block.banks)
                size = e.db.execute("SELECT SUM(length(CAST(event AS BLOB))) FROM scope_events06s "
                                    "WHERE session=?", (LIVE,)).fetchone()[0]
                require(len(pages.directory) == n and len(pages.blocks) == (n+63)//64
                        and count == n*64 and heads(e.pop) == initial, "material mismatch")
                stages.append(dict(entries=n, correct=correct, pages=len(pages.blocks),
                                   weights=count, event_bytes=size))
            print(n, "incremental_write_s", round(written-t, 3), "restart_and_verify_s",
                  round(time.perf_counter()-written, 3), file=sys.stderr)

        with opened(path) as e:
            line, original = case(sign, 64, True)
            first = e.local(line, "Vorwert", e.version())
            second = e.local(line, "Folgewert", e.version())
            e.withdraw(first, e.version())
            require(e.check(line, "Folgewert"), "older retraction interfered")
            e.withdraw(second, e.version())
            require(e.check(line, original), "prior assignment lost")
            other = case(color, 64)[0]
            e.local(other, "Farbwert", e.version())
            e.withdraw(ids[0], e.version())  # Subsequent entries cross three page boundaries.
            final = marker(e)
            clone(e.db, root/"copy.db")
        with opened(root/"copy.db") as e:
            require_marker(e, final)
            recovered = check(e, sign, 256, 1)
            require(not e.check(*case(sign, 0)) and e.last["source"] == "social" and
                    e.check(other, "Farbwert") and e.last["source"] == "local" and
                    e.check(*pair(sign["held"][0])) and e.last["source"] == "social" and
                    heads(e.pop) == initial, "changed scope after compaction")
        try:
            with opened(path, Classroom):
                pass
        except ValueError as exc:
            require("changed control schedule" in str(exc), "unexpected mismatch")
        else:
            raise ValueError("wrong class accepted")
        return dict(baseline_correct=baseline, baseline_65_refused=True, stages=stages,
                    restored_after_removal=recovered, original_heads=True,
                    independent_relation=True, wrong_format_refused=True)


if __name__ == "__main__":
    print(json.dumps(run(), sort_keys=True))
