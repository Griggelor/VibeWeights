"""Supplementary actor sensitivity, same fixed policy learner as the primary run."""
from concurrent.futures import ProcessPoolExecutor
from itertools import chain
import json
import sys
from episodes11ah import capture
from vibeweights.questions11ai import run


def rotate(offset):
    # Relabel only actors. Camera pairs stay linked to their original frame arrays.
    shifted = {k:[(y, (a-offset)%7, c, f) for y,a,c,f in cases] for k,cases in rows.items()}
    result = run(shifted, pairs, labels)
    result['actors'] = {k:sorted((a+offset)%7 for a in actors) for k,actors in result['actors'].items()}
    assert sorted(chain.from_iterable(result['actors'].values())) == list(range(7))
    return dict(offset=offset, **result)


if __name__ == '__main__':
    import multiprocessing
    rows, pairs, labels = capture(sys.argv[1])
    with ProcessPoolExecutor(3, mp_context=multiprocessing.get_context('fork')) as pool:
        for record in pool.map(rotate, range(1,7)):
            print('PT11AI ROTATE '+json.dumps(record,separators=(',',':'),sort_keys=True), flush=True)
