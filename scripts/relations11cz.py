"""Small, closed English implication probe. The supplied encoder is frozen."""
from collections import Counter
from hashlib import sha256
from itertools import product
import re

import numpy as np


TRAIN = (("Amy", "Ben", "calls", "warns", "leave"),
         ("Ian", "Joy", "invites", "interrupts", "sing"),
         ("Eva", "Dan", "helps", "blocks", "finish"),
         ("Max", "Kim", "hires", "sues", "pay"))
TEST = (("Ray", "Sue", "backs", "opposes", "vote"),
        ("Ada", "Tom", "meets", "contacts", "fly"))
SPLITS = ("theme", "wording", "reversal")
YES, NO, OPEN, BOTH, PASS = range(5)


def cases():
    """Generate gold from enabled rules, independently of parsing their wording."""
    for split in ("train", *SPLITS):
        for a, b, first, second, verb in TRAIN if split == "train" else TEST:
            for swap, negate, query, hit, other in product((False, True), repeat=5):
                x, y = (b, a) if swap else (a, b)

                def event(word, flip):
                    return f"{y} {word} {x}" if flip else f"{x} {word} {y}"

                def outcome(negative):
                    return y + (" will not " if negative else " will ") + verb

                reverse = split == "reversal"
                r, s = event(first, False), event(second, reverse)
                u, v = event(first, not hit), event(second, reverse ^ (not other))
                p, n, q = outcome(negate), outcome(not negate), outcome(query)
                if split == "wording":
                    text = (f"{u} and {v} Suppose {p} whenever {r} and {n} whenever {s} "
                            f"Test the claim that {q}")
                else:
                    facts = f"{v} and {u}" if reverse else f"{u} and {v}"
                    text = (f"If {r} then {p} and if {s} then {n} "
                            f"Assume {facts} Check whether {q}")
                if hit == other:
                    gold = BOTH if hit else OPEN
                else:
                    gold = YES if (negate if hit else not negate) == query else NO
                yield split, text, gold


_EVENT = r"([A-Za-z]+ [a-z]+ [A-Za-z]+)"
_OUTCOME = r"([A-Za-z]+ will (?:not )?[a-z]+)"
_DIRECT = re.compile(
    rf"If {_EVENT} then {_OUTCOME} and if {_EVENT} then {_OUTCOME} "
    rf"Assume {_EVENT} and {_EVENT} Check whether {_OUTCOME}")
_ALTERNATE = re.compile(
    rf"{_EVENT} and {_EVENT} Suppose {_OUTCOME} whenever {_EVENT} "
    rf"and {_OUTCOME} whenever {_EVENT} Test the claim that {_OUTCOME}")


def rule(text):
    """One-step forward chaining over parsed strings, with explicit opposition."""
    if match := _DIRECT.fullmatch(text):
        a, b, c, d, e, f, q = match.groups()
    elif match := _ALTERNATE.fullmatch(text):
        e, f, b, a, d, c, q = match.groups()
    else:
        raise ValueError("outside the probe grammar")
    facts = {e, f}
    known = {value for key, value in ((a, b), (c, d)) if key in facts}
    opposite = (q.replace(" will not ", " will ") if " will not " in q
                else q.replace(" will ", " will not "))
    return {(True, False): YES, (False, True): NO,
            (False, False): OPEN, (True, True): BOTH}[q in known, opposite in known]


def _grams(text):
    tokens = text.split()
    counts = Counter()
    for seq, widths in ((tokens, (1, 2, 3)), (text, (3, 4, 5))):
        for k in widths:
            for i in range(len(seq) - k + 1):
                gram = seq[i:i+k]
                counts[tuple(gram) if isinstance(gram, list) else gram] += 1
    return counts


def _local(texts, train):
    rows = [_grams(text) for text in texts]
    vocab = dict.fromkeys(key for row, fit in zip(rows, train) if fit for key in row)
    return np.array([[row[key] for key in vocab] for row in rows], dtype=float)


def _predict(features, train, targets):
    x = np.asarray(features)
    if (x.ndim != 2 or x.shape[0] != len(train) or x.shape[1] == 0
            or x.dtype.kind not in "iuf" or not np.isfinite(x).all()):
        raise ValueError("expected finite real N x D features")
    x = x.astype(float)
    lengths = np.linalg.norm(x, axis=1, keepdims=True)
    if not np.isfinite(lengths).all():
        raise ValueError("feature norm overflow")
    x /= np.where(lengths == 0, 1, lengths)
    x -= x[train].mean(axis=0)
    teach = x[train]
    weights = np.linalg.solve(teach @ teach.T + .01 * np.eye(len(teach)),
                              np.eye(4)[targets])
    scores = (x[~train] @ teach.T) @ weights
    best = scores.max(axis=1, keepdims=True)
    tie = (best - scores <= 1e-10).sum(axis=1) > 1
    return np.where(tie, PASS, scores.argmax(axis=1))


def _summary(pred, gold, groups):
    right = pred == gold
    return dict(correct=int(right.sum()), wrong=int((~right & (pred != PASS)).sum()),
                abstain=int((pred == PASS).sum()), unsupported=int((~right & (pred <= NO)).sum()),
                by_split={k: int(right[groups == k].sum()) for k in SPLITS},
                by_class=[int(right[gold == k].sum()) for k in range(4)],
                pred_sha256=sha256(pred.astype("u1").tobytes()).hexdigest())


def run(encode):
    rows = sorted(cases(), key=lambda row: sha256(row[1].encode()).digest())
    groups, texts, labels = zip(*rows)
    train = np.array(groups) == "train"
    labels = np.array(labels)
    direct = np.array([rule(t) for t in texts])
    if not np.array_equal(direct, labels):
        raise ValueError("text and gold disagree")
    features = encode(list(texts))
    if not isinstance(features, dict) or not features or not all(isinstance(k, str) for k in features):
        raise ValueError("expected a nonempty dictionary with string feature names")
    gold, splits = labels[~train], np.array(groups)[~train]

    def evaluate(x):
        return _summary(_predict(x, train, labels[train]), gold, splits)

    payload = "".join(f"{g}\t{t}\t{y}\n" for g, t, y in rows)
    return dict(train=int(train.sum()), test=len(gold), data_sha256=sha256(payload.encode()).hexdigest(),
                rule=_summary(direct[~train], gold, splits), ngrams=evaluate(_local(texts, train)),
                features={k: evaluate(features[k]) for k in sorted(features)})
