"""Rebuild authenticated learners and evaluate switching on disposable copies."""
from concurrent.futures import ProcessPoolExecutor
from tempfile import TemporaryDirectory
from pathlib import Path
import json
import sys
from retention11ag import (prepare_line, train, reference, sealed, initial, test_line,
                           restore, TURNS, digest, encode, require, OUT, read, COUNT, audit)
from switch11am import run

SEEDS = (16529,16530,16531,16532,17529,17530,17531,17532)
ARCHIVE = OUT.parent/'experience11am'


def prepare(seed, folder):
    prepare_line(seed, folder)
    train(seed, folder)
    status = test_line(seed, folder)
    require(status['restart'] and status['withdrawal'] and status['text'] == 8704,
            'protection or application drift')
    return status


def rebuild(seed):
    with TemporaryDirectory() as name:
        folder = Path(name)
        guard = prepare(seed, folder)
        ref = reference(seed)
        with sealed(seed, folder, ref['lineage']) as (live, _, _, _, proof):
            t, _, origin = initial(seed, live)
            def load(turn):
                return restore(folder/str(seed), turn, ref['seals'][TURNS.index(turn)])
            turns = (0, 480, TURNS[-1])
            books = [load(j) for j in turns]
            result = run(t, *books)
            source = read(folder/str(seed), [seed, 'broad', COUNT, origin], ref['seal'])
            again = audit(t, source['state'], books[-1]['state'], source['origins'])
            require(all(again[g] == ref['safety'][str(TURNS[-1])][g] for g in ('rare','dependent')),
                    'protected routes changed')
            require(all(digest(encode(book)) == ref['seals'][TURNS.index(j)]
                        for book, j in zip(books, turns)), 'changed checkpoint')
            require(origin == ref['origin'] and digest([t.base.state(), t.stock]) == ref['frozen'],
                    'parent drift')
        require(proof == ref['proof'], 'protection drift')
        row = dict(seed=seed, **result, proof=proof, text=guard['text'], routes=guard['routes'])
        path = ARCHIVE/f'switch{seed}.json'
        if path.exists():
            require(json.loads(path.read_text()) == row, 'switching results changed')
        return row


if __name__ == '__main__':
    i = int(sys.argv[1])
    require(i in range(4), 'bad shard')
    with ProcessPoolExecutor(2) as pool:
        for record in pool.map(rebuild, SEEDS[i::4]):
            print('PT11AM SWITCH '+encode(record), flush=True)
