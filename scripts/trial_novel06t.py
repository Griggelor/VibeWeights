"""Run the same PT06T score only after proving the base language lacks both forms."""
import json

from trial_transfer06t import PARTS, ROOT, corpus, require, run, text
from vibeweights.apprentice06l import understand
from vibeweights.induction06l import Grammar

DATA = ROOT / "docs/evidence/pt06t/novel.json"


def novel_tasks():
    tasks = corpus(DATA)
    empty = Grammar()
    for f in tasks:
        for part in PARTS:
            for row in f[part]:
                for index in (0, 1):
                    reading = understand(empty, text(f, row, index))
                    require(reading.source == "unknown", "already understood by a fixed rule")
    return tasks


if __name__ == "__main__":
    novel_tasks()
    print(json.dumps(run(DATA), sort_keys=True, ensure_ascii=False))
