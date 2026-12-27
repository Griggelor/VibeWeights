"""Simulated turn log in a separate process. No text, model or annotation input."""
import json
from itertools import permutations


def stream():
    # Devices cycle through two directed exchanges with an idle third device.
    for row in permutations(('Nina', 'Paul', 'Zoe')):
        for sender, receiver, signal in ((0, 2, 'wave'), (2, 0, 'hug')):
            yield [row[sender], signal, row[receiver]]


if __name__ == '__main__':
    print(json.dumps(list(stream())))
