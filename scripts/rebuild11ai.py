"""Rebuild authenticated learners and evaluate switching on disposable copies."""
from concurrent.futures import ProcessPoolExecutor
from tempfile import TemporaryDirectory
from pathlib import Path
import json
import sys
from retention11ag import (prepare_line, train, SEEDS, reference, sealed, initial, test_line,
                           restore, TURNS, digest, encode, require, OUT)
from switch11ai import run

ARCHIVE = OUT.parent/'transfer11ai'


def prepare(seed, folder):
    prepare_line(seed, folder)
    train(seed, folder)
    require(test_line(seed, folder) == json.loads((OUT/f'line{seed}.json').read_text()),
            'PT11AG protection or application drift')


def rebuild(seed):
    with TemporaryDirectory() as name:
        folder = Path(name)
        prepare(seed, folder)
        ref = reference(seed)
        with sealed(seed, folder, ref['lineage']) as (live, _, _, _, proof):
            t, _, origin = initial(seed, live)
            def load(turn):
                return restore(folder/str(seed), turn, ref['seals'][TURNS.index(turn)])
            turns = (0, 480, TURNS[-1])
            books = [load(j) for j in turns]
            result = run(t, *books)
            require(all(digest(encode(book)) == ref['seals'][TURNS.index(j)]
                        for book, j in zip(books, turns)), 'changed checkpoint')
            require(origin == ref['origin'] and digest([t.base.state(), t.stock]) == ref['frozen'],
                    'parent drift')
        require(proof == ref['proof'], 'protection drift')
        row = dict(seed=seed, **result, proof=proof)
        path = ARCHIVE/f'switch{seed}.json'
        if path.exists():
            require(json.loads(path.read_text()) == row, 'switching results changed')
        return row


if __name__ == '__main__':
    i = int(sys.argv[1])
    require(i in range(4), 'bad shard')
    with ProcessPoolExecutor(2) as pool:
        for record in pool.map(rebuild, SEEDS[i::4]):
            print('PT11AI SWITCH '+encode(record), flush=True)
