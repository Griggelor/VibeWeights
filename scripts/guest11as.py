"""One sealed potential-outcome bank for all policies. No resume across prompts."""
import json
import subprocess
import sys
import numpy as np

ABC = 'ABCD'


def world(i):
    rng = np.random.default_rng([11051, i])
    return np.stack([rng.permutation(4), rng.permutation(4)])


def visible(i, row):
    return 3 if (i + row) % 2 == 0 else 2


def prompt(i, row):
    op, x = divmod(row, 4)
    table = world(i)[op]
    others = [(x+j) % 4 for j in range(1, visible(i, row)+1)]
    examples = ', '.join(f'{ABC[z]}->{ABC[table[z]]}' for z in others)
    return (f'A permutation of A B C D uses each output once. Given {examples}. '
            f'What is the output for {ABC[x]} (A/B/C/D)? Answer:')


def run(exe, model):
    with subprocess.Popen([exe, model, '4'], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                          text=True) as proc:
        for i in range(8):
            for row in range(8):
                text = prompt(i, row)
                print(text, file=proc.stdin, flush=True)
                reply = proc.stdout.readline().split()
                if len(reply) != 12:
                    raise RuntimeError('invalid scorer reply')
                result = dict(world=i, row=row, prompt=text, visible=visible(i, row),
                              tokens=int(reply[1]), seconds=float(reply[2]), top=int(reply[3]),
                              ids=list(map(int, reply[4::2])), logits=list(map(float, reply[5::2])))
                print('PT11AS GUEST', json.dumps(result, allow_nan=False), flush=True)
        proc.stdin.close()
        if proc.wait():
            raise RuntimeError('guest failed')


if __name__ == '__main__':
    run(*sys.argv[1:])
