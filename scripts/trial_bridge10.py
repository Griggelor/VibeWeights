"""Integration probe. An offline host owns both journals and the logical clock."""
from dataclasses import asdict, replace
import json
from pathlib import Path
import tempfile

from trial_core09 import witnesses
from trial_school10 import TAUGHT, learn, probability, proposal, verify
from trial_rates07 import pretrain
from vibeweights.core09 import compact_evidence, revalidate_compact
from vibeweights.knowledge import KnowledgeLedger
from vibeweights.revision08 import RevisionBook
from vibeweights.school10 import School, digest, require

VALUES = ("Dunkel", "Hell")


def key(index):
    return "Fall" + chr(97 + index // 26) + chr(97 + index % 26)


def publish(book, template):
    revisions = []
    for block in template.menu + template.probes:
        for _, y in block.rows:
            revisions.append(book.teach(witnesses(key(len(revisions)), VALUES[y]), tick=1, until=5))
    return tuple(revisions)


def source(book, archive, revisions, tick):
    snapshot = revalidate_compact(book, archive, tick=tick)
    records = snapshot["records"]
    require(not snapshot["stale"] and tuple(r["id"] for r in records) == revisions,
            "incomplete or stale evidence")
    for i, record in enumerate(records):
        fact = record["data"]
        require(fact["world"] == "Nord" and fact["path"] == ["sign"] and
                fact["key"] == key(i) and fact["value"] in VALUES, "unexpected exercise")
    return digest([book.scope, records])


def materialize(book, archive, revisions, template, tick):
    token = source(book, archive, revisions, tick)
    view = book.project(tick)
    blocks = []
    # Only the trusted feature and item order are taken from the exercise
    # manifest. The model's labels come from the live projected facts.
    for i, block in enumerate(template.menu + template.probes):
        rows = []
        for j, (features, _) in enumerate(block.rows):
            answer = view.answer("Nord", ("sign",), key(i * 8 + j))
            require(answer in VALUES, "missing projection")
            rows.append((features, VALUES.index(answer)))
        blocks.append(replace(block, rows=tuple(rows)))
    require(len(revisions) == sum(len(b.rows) for b in blocks), "wrong number of facts")
    return replace(template, source=token, menu=tuple(blocks[:3]), probes=tuple(blocks[3:]))


def run():
    with tempfile.TemporaryDirectory() as tmp, KnowledgeLedger(Path(tmp)/"source.db") as ledger:
        book = RevisionBook(ledger, "school")
        settings = dict(course="bridge", subjects=TAUGHT, initial=pretrain(101),
                        strategy="progress", seed=101, budget=120, limit=1)
        with School(Path(tmp)/"keep.db", **settings) as keep, School(Path(tmp)/"stop.db", **settings) as stop:
            start = keep.snapshot()
            template = proposal(101, 0, start[1], "progress", "pending")
            revisions = publish(book, template)
            archive = compact_evidence(book, tick=1)
            lesson = materialize(book, archive, revisions, template, 1)
            admission = digest(asdict(replace(template, source=lesson.source)))
            clock = 1

            def current():
                return source(book, archive, revisions, clock)

            common = dict(current_source=current, authorized=admission, verify=verify, step=learn)
            keep.confirm(lesson, probability=probability, **common)
            accepted = keep.snapshot()
            require(accepted[0] == 1 and accepted[2] != start[2], "expected one learning step")

            def interrupted(model, subject, features):
                nonlocal clock
                if clock == 1:
                    clock = 2
                    book.withdraw(revisions[-1], tick=clock)
                return probability(model, subject, features)

            try:
                stop.confirm(lesson, probability=interrupted, **common)
            except ValueError as exc:
                if str(exc) != "incomplete or stale evidence":
                    raise
            else:
                raise AssertionError("late withdrawal accepted")
            require(clock == 2 and stop.snapshot() == start and keep.snapshot() == accepted,
                    "inconsistent rollback")
            return dict(projected_labels=len(revisions), accepted=accepted[0], units=accepted[3],
                        selected=keep.history()[0]["selected"], after_withdrawal=stop.snapshot()[0],
                        spent_after_withdrawal=stop.snapshot()[3], previous_checkpoint_unchanged=True)


if __name__ == "__main__":
    print(json.dumps(run(), sort_keys=True, separators=(",", ":")))
