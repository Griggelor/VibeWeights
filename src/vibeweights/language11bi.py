"""Small conditional word language model. Scalar inference also runs under -I -S."""
import json
import math
import re
import sys


def words(text):
    return re.findall(r"\w+|[^\s\w]", text.casefold())


def encode(vocab, turns, check=False):
    """Both turns remain visible. Review re-reads the last one, without an answer."""
    if len(turns) != 2 or not all(isinstance(t, str) and t.strip() for t in turns):
        raise ValueError("two messages required")
    lookup = {word: i for i, word in enumerate(vocab)}
    width = len(vocab)
    x = [0.] * (3*width + 1)
    x[-1] = 1.
    for i, turn in enumerate(turns):
        for token in words(turn):
            j = lookup.get(token, 0)
            n = 2 if check and i == 1 else 1
            x[j] += n
            x[(i+1)*width+j] += .5*n
    return x


def generate(model, turns, check=False, memory=None):
    """No prefix, allowed-word list, slot filling or forced end at inference."""
    vocab, output, weights = model
    x = encode(vocab, turns, check)
    result = []
    previous = len(output)
    for position in range(12):
        # Sparse lexical features, but all candidate words receive a score.
        logits = [0.] * len(output)
        for k, count in enumerate(x):
            if count:
                for j, w in enumerate(weights[previous][k]):
                    logits[j] += count*w
        if not all(map(math.isfinite, logits)):
            raise ValueError("invalid logits")
        if memory is not None and position < len(memory):
            top = max(logits)
            prob = [math.exp(v-top) for v in logits]
            prob[output.index(memory[position])] += .25*sum(prob)
            logits = prob
        previous = max(range(len(output)), key=logits.__getitem__)
        result.append(output[previous])
        if result[-1] == "<end>":
            break
    return result


if __name__ == "__main__":
    def audit(event, args):
        if event == "open" or event.startswith(("socket.", "subprocess.", "os.system", "import")):
            raise RuntimeError(event)
    sys.addaudithook(audit)
    data = json.load(sys.stdin)
    json.dump([[generate((data["vocab"], data["output"], data["weights"][i]), turns)
                for turns in data["requests"]] for i in data["order"]], sys.stdout)
