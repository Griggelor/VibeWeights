"""Only the scorer sees the GGUF. The learner chooses queries before feedback."""
import json
import subprocess
import sys
import numpy as np
from vibeweights.pupil11ar import Learner

ABC = "ABCD"
RULES = ("CADB", "BCAD")


def truth(ops, x, rules=RULES):
    for op in ops:
        x = ABC.index(rules[op][x])
    return x


def prompt(ops, x):
    steps = " then ".join(("red", "blue")[op] for op in ops)
    return ("Rules: red maps A->C B->A C->D D->B. blue maps A->B B->C C->A D->D. "
            f"Start at {ABC[x]}. Apply {steps}. Which letter results (A/B/C/D)? Answer:")


def lesson(respond):
    net = Learner(11)
    asked = set()
    rows = []
    order = np.zeros(2)
    for i in range(12):
        if i < 8:
            op, x = net.ask(asked)
            asked.add((op, x))
            ops = [op]
        else:
            ops = [0, 1]
            def gap(a):
                return np.abs(net.distribution(ops, a) - net.distribution(ops[::-1], a)).sum()
            x = max((a for a in range(4) if (2, a) not in asked), key=gap)
            asked.add((2, x))
        prediction = [net.predict(path, x) for path in (ops, ops[::-1])]
        y = respond(prompt(ops, x))
        ok = y == truth(ops, x)
        if ok and i < 8:
            net.teach(op, x, y)
        if ok and i >= 8 and None not in prediction and prediction[0] != prediction[1]:
            order += np.array(prediction) == y
        rows.append(dict(ops=ops, x=x, hypothesis=prediction, answer=y, confirmed=ok))
    return dict(weights=net.save()["weights"], direction=order.tolist()), rows


def run(exe, path, k):
    with subprocess.Popen([exe, path, str(k)], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                          text=True) as proc:
        def query(text):
            print(text, file=proc.stdin, flush=True)
            parts = proc.stdout.readline().split()
            if len(parts) != 12:
                raise RuntimeError(f"invalid scorer reply {parts!r}")
            scores = list(map(float, parts[5::2]))
            entry = dict(depth=k, prompt=text, layers=int(parts[0]), tokens=int(parts[1]),
                         seconds=float(parts[2]), top=int(parts[3]), ids=list(map(int, parts[4::2])),
                         logits=scores)
            print("PT11AR GUEST", json.dumps(entry, allow_nan=False), flush=True)
            return int(np.argmax(scores))
        lesson(query)
        proc.stdin.close()
        if proc.wait():
            raise RuntimeError("guest process failed")


if __name__ == "__main__":
    run(sys.argv[1], sys.argv[2], int(sys.argv[3]))
