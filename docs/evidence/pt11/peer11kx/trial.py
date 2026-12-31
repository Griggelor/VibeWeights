"""One explicit invocation per phase, no retained learner shared across groups."""
import argparse
from hashlib import sha256
from pathlib import Path
from inventory import restore, ks, kk, ARCHIVE
import peers11kx as study

KS = '9bbc9d54d0923b28b3db46d15eadb7b48610d0cd092a27ddb9b014447430f737'
OWN = (0,1,2,3,4,7,10,15)
FOREIGN = tuple(k for k in kk.LABELS if k not in OWN)


def reserve(directory):
    if sha256((ARCHIVE/'ks.json').read_bytes()).hexdigest() != KS:
        raise ValueError('KS archive changed')
    candidates, blocked, authors, threads = restore(directory)
    prior = len(blocked.rows)
    limits = dict.fromkeys(OWN,432) | dict.fromkeys(FOREIGN,72)
    data, reasons = ks._select(candidates, limits, blocked, authors, threads)
    if len(authors) != 15808 or len(threads) != 15808 or len(blocked.rows) != prior+4032:
        raise ValueError('overlap between schools')
    own = ks._blocks(data, OWN, 9, 48)
    foreign = ks._blocks(data, FOREIGN, 9, 8)
    manifest = dict(kk=ks.KK, authors=len(authors), threads=len(threads), excluded=reasons,
                    own=kk.jo.digest(own.tobytes()), foreign=kk.jo.digest(foreign.tobytes()))
    return manifest, own, foreign


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('stage', choices=['kx','ky'])
    parser.add_argument('directory')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    development = args.stage == 'kx'
    inputs = (ks.build if development else reserve)(args.directory)
    raw = kk.jo.wire(study.run(*inputs, development=development))+b'\n'
    with args.output.open('xb') as f:
        f.write(raw)
    print(args.stage, len(raw), sha256(raw).hexdigest())
