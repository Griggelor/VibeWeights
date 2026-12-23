"""Reproduce the detached PT11AT learners. Default mode is read-only."""
import json
from pathlib import Path
import sys
from life11as import DEST, SEEDS, require, digest, encode
import stream11at
import repair11at

DATA = DEST.parent/'trust11at'


def evaluate(seed):
    line = json.loads((DEST/f'line{seed}.json').read_text())
    trace = json.loads((DEST/f'trace{seed}.json').read_text())
    parent = digest(line)
    require(line['metrics']['life']['trace'] == digest(trace), 'unexpected evidence')
    require(line['metrics']['life']['library'] == digest(line['state']['heads']), 'unexpected parent')
    stream = stream11at.study(seed, line)
    decoder, times = repair11at.study(seed, line, trace)
    require(digest(line) == parent, 'lost AS parent')
    return dict(seed=seed, parent=parent, stream=stream, repair=decoder), times


def main(folder=None):
    if folder is not None:
        folder.mkdir(parents=True, exist_ok=False)
    times = {}
    for seed in SEEDS:
        result, costs = evaluate(seed)
        times[seed] = costs
        print(seed, digest(result['stream']), digest(result['repair']), flush=True)
        name = f'line{seed}.json'
        if folder is not None:
            (folder/name).write_text(encode(result)+'\n')
        else:
            require(encode(result)+'\n' == (DATA/name).read_text(), 'replay mismatch')
    if folder is not None:
        (folder/'times.json').write_text(encode(times)+'\n')


if __name__ == '__main__':
    main(Path(sys.argv[1]) if len(sys.argv)>1 else None)
