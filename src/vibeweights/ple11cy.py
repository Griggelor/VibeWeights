"""Optional R2 block 2 PLE. One unpadded prefix, native checkpoint shards."""

from collections.abc import Callable, Mapping, Sequence
from itertools import accumulate, count, islice
from math import isqrt, sqrt
from numbers import Integral

import numpy as np


def _integer(value, name):
    if not isinstance(value, Integral) or isinstance(value, bool):
        raise ValueError(f"{name} must be an integer")
    return int(value)


def _size(cfg, name):
    n = _integer(cfg[name], name)
    if n < 1:
        raise ValueError(f"{name} must be positive")
    return n


def _primes(base):
    for p in count(max(2, base)):
        if all(p % k for k in range(2, isqrt(p) + 1)):
            yield p


def _multipliers(seed, vocab, order):
    # First PLE layer. SplitMix64 output numbering starts at 2 in Qwen4.
    bound = max(1, (2**63 - 1) // (2 * vocab))
    for step in range(2, order + 2):
        z = (seed + step * 0x9E3779B97F4A7C15) % 2**64
        for shift, scale in ((30, 0xBF58476D1CE4E5B9), (27, 0x94D049BB133111EB)):
            z = ((z ^ (z >> shift)) * scale) % 2**64
        yield 1 + 2 * ((z ^ (z >> 31)) % bound)


def _address(row, total, parts):
    # The first remainder shards receive one extra row each.
    width, extra = divmod(total, parts)
    boundary = extra * (width + 1)
    if row < boundary:
        return divmod(row, width + 1)
    shard, local = divmod(row - boundary, width)
    return extra + shard, local


def ple_rows(ids: Sequence[int], cfg: Mapping, weights: Mapping | None = None) -> list[list[tuple[int, int]]]:
    """Plan exact (shard, local row) reads in token and head order."""
    if cfg["ple_layer_ids"] != [2]:
        raise ValueError("expected R2 PLE only in the second block")
    vocab = _size(cfg, "vocab_size")
    eos = cfg["eos_token_id"]
    if isinstance(eos, list) and eos:
        eos = eos[0]
    eos = _integer(eos, "eos_token_id")
    tokens = [_integer(i, "token") for i in ids]
    if not tokens or not 0 <= eos < vocab or any(t < 0 or t >= vocab for t in tokens):
        raise ValueError("expected nonempty prefix and valid token IDs including EOS")
    order = _size(cfg, "ngram_size")
    heads = _size(cfg, "heads_per_ngram")
    if order < 2:
        raise ValueError("at least bigrams required")
    sizes = list(islice(_primes(_size(cfg, "ngram_vocab_size_base")), (order - 1) * heads))
    offsets = list(accumulate(sizes, initial=0))
    align = _size(cfg, "make_ngram_vocab_size_divisible_by")
    total = offsets[-1] + (-offsets[-1]) % align
    parts = _size(cfg, "split_ngram_parts")
    if parts > total:
        raise ValueError("empty PLE shards")
    factors = tuple(_multipliers(_integer(cfg.get("seed", 1234), "seed"), vocab, order))
    expected = {
        "ple.ple_embedding.layer_multipliers": factors,
        "ple.ple_embedding.ngram_heads_offsets": offsets[:-1],
        "ple.ple_embedding.ngram_heads_vocab_sizes": sizes,
    }
    if weights is not None and any(key in weights for key in expected):
        for key, values in expected.items():
            stored = np.asarray(weights.get(key))
            if stored.dtype != np.int64 or not np.array_equal(stored, values):
                raise ValueError(f"missing or incompatible I64 metadata: {key}")
    result = []
    history = [eos] * (order - 1)
    for token in tokens:
        mixed = token * factors[0]
        rows = []
        for lag, previous in enumerate(history, start=1):
            mixed ^= previous * factors[lag]
            for _ in range(heads):
                h = len(rows)
                rows.append(_address(offsets[h] + mixed % sizes[h], total, parts))
        result.append(rows)
        history = [eos] * (order - 1) if token == eos else [token, *history[:-1]]
    return result


def _checked(value, shape, name):
    a = np.asarray(value)
    if a.shape != shape or a.dtype.kind != "f":
        raise ValueError(f"{name} requires floating point data of shape {shape}")
    a = a.astype(np.float32, copy=False)
    if not np.isfinite(a).all():
        raise ValueError(f"nonfinite {name}")
    return a


def _norm(x, weight, eps):
    scale = 1 + weight.reshape(x.shape[1:])
    return x / np.sqrt(np.mean(x * x, axis=-1, keepdims=True) + eps) * scale


def _sigmoid(x):
    return np.exp(-np.logaddexp(0.0, -x))


def _conv(x, kernel, dilation):
    # MLX layout (C*D, K, 1), last tap acts at the current position.
    y = np.zeros_like(x)
    for i, tap in enumerate(kernel[:, ::-1, 0].T):
        lag = i * dilation
        if lag >= len(x):
            break
        y[lag:] += x[:len(x) - lag] * tap.reshape(x.shape[1:])
    return y * _sigmoid(y)


def ple(x: np.ndarray, ids: Sequence[int], weights: Mapping, cfg: Mapping,
        lookup: Callable[[int, int], np.ndarray]) -> np.ndarray:
    """Return post-PLE hyper input, including x. Lookup must provide decoded rows."""
    plan = ple_rows(ids, cfg, weights)
    c, d = _size(cfg, "hc_count"), _size(cfg, "hidden_size")
    e, k = _size(cfg, "ple_embed_dim"), _size(cfg, "ple_conv_kernel_size")
    width, remainder = divmod(e, len(plan[0]))
    eps = float(cfg["rms_norm_eps"])
    if remainder or not 0 < eps < np.inf:
        raise ValueError("invalid PLE head width or norm epsilon")
    x = _checked(x, (len(plan), c, d), "hyper input")

    def get(name, *shape):
        key = f"ple.{name}.weight"
        return _checked(weights[key], shape, key)

    key_proj = get("key_proj", c * d, e)
    value_proj = get("value_proj", d, e)
    nk, nq, nc = (get("norm_" + name, c * d) for name in ("key", "query", "conv"))
    kernel = get("conv1d", c * d, k, 1)

    table = np.empty((len(plan), e), np.float32)
    seen = {}
    for t, rows in enumerate(plan):
        for h, address in enumerate(rows):
            target = table[t, h * width:(h + 1) * width]
            if address not in seen:
                target[:] = _checked(lookup(*address), (width,), "PLE row")
                seen[address] = target
            else:
                target[:] = seen[address]

    with np.errstate(over="raise", invalid="raise", divide="raise"):
        keys = _norm((table @ key_proj.T).reshape(x.shape), nk, eps)
        queries = _norm(x, nq, eps)
        dot = (keys * queries).sum(axis=-1, keepdims=True) / sqrt(d)
        gate = _sigmoid(np.sign(dot) * np.sqrt(np.maximum(np.abs(dot), 1e-6)))
        values = gate * (table @ value_proj.T)[:, None, :]
        delta = values + _conv(_norm(values, nc, eps), kernel, cfg["ngram_size"])
        return _checked(x + delta, x.shape, "PLE output")
