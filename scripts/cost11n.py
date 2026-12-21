"""Instrument the growing method search in isolation, separately from complete courses."""
import json
from time import perf_counter

from vibeweights.discovery11n import Search
from vibeweights.school10 import encode, require


def measure(mode):
    clock = 0.
    model = Search(mode)
    rows = []
    for i in range(20000):
        x = {f"x{j}": ((i*(j+3)+j) % 29-14)/15 for j in range(15)}
        label = int(x["x0"]+x["x1"] > 0)
        t = perf_counter()
        model.observe(x, label, .5)
        clock += perf_counter()-t
        if i+1 in (1000, 5000, 20000):
            state = encode(model.state())
            t = perf_counter()
            other = Search.restore(json.loads(state))
            recovery = perf_counter()-t
            require(encode(other.state()) == state and other.predict(x, .5) == model.predict(x, .5),
                    "lost search state")
            rows.append(dict(n=i+1, bytes=len(state), elapsed_s=round(clock, 6),
                             restore_s=round(recovery, 6), **model.stats()))
            model = other
    return rows


if __name__ == "__main__":
    print(encode({m: measure(m) for m in ("deep", "flat")}))
