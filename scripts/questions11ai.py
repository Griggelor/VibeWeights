"""Run PT11AI on the separately supplied EPFL archive."""
import json
import sys
from episodes11ah import capture
from vibeweights.questions11ai import run

if __name__ == '__main__':
    rows, pairs, labels = capture(sys.argv[1])
    print('PT11AI ASK ' + json.dumps(run(rows, pairs, labels), sort_keys=True, separators=(',', ':'), allow_nan=False))
