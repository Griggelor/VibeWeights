from dataclasses import replace
import pytest

from vibeweights.knowledge import KnowledgeLedger
from vibeweights.lesson_de import Lesson
from vibeweights.revision08 import RevisionBook, Witness


def pair(k="Ada", v="Stern", kind="sign", world="Nord"):
    l = Lesson("teach", world, kind, k, v)
    return (Witness("source", "report", l, 1), Witness("other", "instrument", l, 1))


@pytest.fixture
def book():
    with KnowledgeLedger(":memory:") as ledger:
        yield RevisionBook(ledger, "mira")


def test_evidence_failure_is_atomic_and_does_not_advance_clock(book):
    a, b = pair()
    for bad in ((a,), (a, a), (a, replace(b, source=a.source)), (a, replace(b, origin=a.origin)),
                (a, replace(b, observed=10)), (a, pair(v="Kreis")[1]), (a, pair(world="West")[1])):
        with pytest.raises(ValueError):
            book.teach(bad, tick=5, until=8)
    assert not book.ledger.search(book.access, status=None)
    rid = book.teach((a, b), tick=1, until=3)
    assert book.ledger.read(rid, book.access).status == "OBSERVED"
    assert not book.ledger.search(book.access, live=True)
    with pytest.raises(ValueError):
        book.teach((a, b), tick=1, until=9)
    with pytest.raises(ValueError):
        book.teach((a, b), tick=1, until=1, expected=rid)


def test_same_value_requires_new_proof_and_unrelated_unchanged(book):
    a = book.teach(pair(), tick=1, until=9)
    b = book.teach(pair("Stern", "Tal", "standard"), tick=1, until=7)
    c = book.compose(a, b, tick=1)
    old = book.project(1)
    assert old.answer("Nord", ("sign", "standard"), "Ada") == "Tal"
    anew = book.teach(pair(), tick=1, until=12, expected=a)
    with pytest.raises(ValueError, match="stale"):
        old.answer("Nord", ("sign",), "Ada")
    assert book.pending(1) == {c: (a,)}
    with pytest.raises(ValueError):
        book.compose(a, b, tick=1, expected=c)
    d = book.compose(anew, b, tick=2, expected=c)
    assert book.ledger.read(d, book.access).parents == (anew, b)
    assert book.ledger.read(d, book.access).previous == c
    assert not book.pending(6)
    assert book.pending(7) == {d: (b,)}
    with pytest.raises(ValueError, match="clock reversal"):
        book.project(6)
    with pytest.raises(ValueError):
        book.withdraw(a, tick=8)
    assert book.project(8).answer("Nord", ("sign",), "Ada") == "Stern"


def test_world_scope_and_rollback(book):
    a = book.teach(pair(), tick=1, until=10)
    b = book.teach(pair("Stern", "Tal", "standard", "West"), tick=1, until=10)
    c = book.teach(pair("Mond", "Tal", "express"), tick=1, until=10)
    for target in (b, c):
        with pytest.raises(ValueError, match="unconnected"):
            book.compose(a, target, tick=1)
    other = RevisionBook(book.ledger, "other")
    with pytest.raises(ValueError):
        other.withdraw(a, tick=2)
    assert not other.project(2).pages.directory
    assert not book.project(2).answer("West", ("sign",), "Ada")
    book.db.execute("BEGIN")
    with pytest.raises(ValueError, match="nested"):
        book.withdraw(a, tick=2)
    assert book.db.in_transaction
    book.db.rollback()
    assert book.project(2).answer("Nord", ("sign",), "Ada") == "Stern"


def test_expired_weight_snapshot_cannot_answer(book):
    book.teach(pair(), tick=1, until=4)
    previous = book.project(3)
    assert previous.answer("Nord", ("sign",), "Ada") == "Stern"
    assert not book.project(4).answer("Nord", ("sign",), "Ada")
    with pytest.raises(ValueError, match="stale"):
        previous.answer("Nord", ("sign",), "Ada")
