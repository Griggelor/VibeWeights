"""Reopen the private ledger, project facts and test dependent revisions."""
import json
from pathlib import Path
import sys
import tempfile
import time

from vibeweights.knowledge import KnowledgeLedger
from vibeweights.lesson_de import Lesson
from vibeweights.revision08 import RevisionBook, Witness, check


def evidence(key, value, kind="sign", world="Nord", tick=0):
    fact = Lesson("teach", world, kind, key, value)
    return (Witness("reader", "report", fact, tick), Witness("checker", "sensor", fact, tick))


def suffix(i):
    return "".join(chr(97 + (i // scale) % 26) for scale in (676, 26, 1))


def chain(book):
    add = lambda k, v, kind, **kw: book.teach(evidence(k, v, kind), tick=1, until=kw.get("end", 12))
    a = add("Ada", "Stern", "sign")
    b = add("Stern", "Tal", "standard")
    c = add("Stern", "Berg", "express")
    d = add("Tal", "Wald", "express")
    other = add("Ben", "Mond", "sign")
    alt = add("Mond", "See", "standard", end=7)
    x, y = book.compose(a, b, tick=1), book.compose(a, c, tick=1)
    z = book.compose(x, d, tick=1)
    keep = book.compose(other, alt, tick=1)
    path = ("sign", "standard")
    before = book.project(1)
    check(before.answer("Nord", path + ("express",), "Ada") == "Wald", "path")
    fresh = book.teach(evidence("Ada", "Mond"), tick=2, until=12, expected=a)
    expected = {x: (a,), y: (a,), z: (x,)}
    changed = book.project(2)
    check(changed.pending == expected and changed.answer("Nord", path, "Ada") is None
          and changed.answer("Nord", path, "Ben") == "See", "wrong revision reach")
    fixed = book.compose(fresh, alt, tick=3, expected=x)
    check(book.project(3).answer("Nord", path, "Ada") == "See" and
          book.pending(3) == {y: (a,), z: (x,)}, "incorrect reproof")
    book.withdraw(fresh, tick=4)
    check(book.pending(4) == {y: (a,), z: (x,), fixed: (fresh,)}, "withdrawal")
    final = book.project(7)
    check(final.pending == {y: (a,), z: (x,), fixed: (fresh, alt), keep: (alt,)}
          and final.answer("Nord", path, "Ben") is None
          and final.answer("Nord", ("sign",), "Ben") == "Mond", "expiry")
    return dict(invalidated_by_revision=len(changed.pending), after_reproof=2,
                after_withdrawal=3, after_expiry=len(final.pending), unrelated_preserved=True)


def run():
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "evidence.db"
        stages = []
        previous = 0
        for n in (64, 256, 1024):
            start = time.perf_counter()
            with KnowledgeLedger(path) as ledger:
                book = RevisionBook(ledger, "archive")
                for i in range(previous, n):
                    s = suffix(i)
                    book.teach(evidence("Paketname"+s, "Wert"+s), tick=2, until=100)
            written = time.perf_counter()
            with KnowledgeLedger(path) as ledger:
                book = RevisionBook(ledger, "archive")
                view = book.project(2)
                for i in range(n):
                    s = suffix(i)
                    check(view.answer("Nord", ("sign",), "Paketname"+s) == "Wert"+s, "mismatch")
                check(len(view.pages.directory) == n and len(view.pages.blocks) == n//64 and
                      not view.pending and not ledger.search(book.access, live=True), "visibility")
                size = ledger.db.execute("SELECT SUM(length(payload)) FROM knowledge_v1").fetchone()[0]
                stages.append(dict(entries=n, correct=n, pages=len(view.pages.blocks),
                                   payload_bytes=size, logical_weights=n*64))
            print(n, "incremental_write_s", round(written-start, 3), "reopen_and_verify_s",
                  round(time.perf_counter()-written, 3), file=sys.stderr)
            previous = n
        with KnowledgeLedger(path) as ledger:
            result = chain(RevisionBook(ledger, "classroom"))
        with KnowledgeLedger(path) as ledger:
            reopened = RevisionBook(ledger, "classroom").project(8)
            check(len(reopened.pending) == 4 and reopened.answer("Nord", ("sign",), "Ada") is None
                  and reopened.answer("Nord", ("sign",), "Ben") == "Mond", "restart")
            check(len(RevisionBook(ledger, "archive").project(8).pages.directory) == 1024,
                  "scope interference")
        return {"stages": stages, "dependencies": result, "reopened": True}


if __name__ == "__main__":
    print(json.dumps(run(), sort_keys=True))
