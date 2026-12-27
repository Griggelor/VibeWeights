"""FP64 check for a dense R2 full-attention block on one short text from reset.

Equations checked against Neywa-Labs/mlx-vlm, revision
17b6dd1de772062a1255798e1d6f811c54fae1bd, qwen4_exp and qwen3_5.
Represent each split-half rotary pair as one complex number. Each head sees
only its current prefix. No cache, padding, image positions or sparse selection.
"""
import numpy as np


def _sigmoid(x):
    return np.exp(-np.logaddexp(0., -x))


def _head(q, k, v, phases):
    """Combine Hermitian rotary scores and the unrotated real tail."""
    half = phases.shape[1]

    def rotated(a):
        return phases * (a[:, :half] + 1j*a[:, half:2*half])

    queries, keys = rotated(q), rotated(k)
    output = np.empty_like(v)
    for t in range(len(q)):
        prefix = slice(0, t+1)
        rotary = (keys[prefix].conj() @ queries[t]).real
        tail = k[prefix, 2*half:] @ q[t, 2*half:]
        scores = (rotary + tail) / np.sqrt(q.shape[1])
        weights = np.exp(scores - scores.max())
        output[t] = weights @ v[prefix] / weights.sum()
    return output


def reference(x, weights, cfg):
    """Return attention and pre-MLP checkpoints for decoded, origin-checked parameters."""
    c, d, rank = (cfg[k] for k in ('hc_count', 'hidden_size', 'hc_lowrank'))
    heads, kv, width = (cfg[k] for k in ('num_attention_heads', 'num_key_value_heads', 'head_dim'))
    rope = cfg['rope_parameters']
    size = int(width * rope['partial_rotary_factor'])
    base = float(rope['rope_theta'])
    eps = cfg['rms_norm_eps']
    if (min(c, d, rank, heads, kv, width) <= 0 or heads % kv or not 0 < size <= width
            or size % 2 or not 0 < base < np.inf or not 0 < eps < np.inf
            or cfg.get('attention_bias', False) or cfg.get('output_gate_type', 'sigmoid') != 'sigmoid'):
        raise ValueError('unsupported attention configuration')
    data = np.asarray(x, dtype=np.float64)
    if (data.ndim != 3 or data.shape[1:] != (c, d) or not 1 <= len(data) <= 128
            or not np.isfinite(data).all()):
        raise ValueError('expected a finite short sequence of hyper streams')
    n = len(data)

    def read(name, *shape):
        w = np.asarray(weights[name + '.weight'], dtype=np.float64)
        if w.shape != shape or not np.isfinite(w).all():
            raise ValueError(f'invalid {name}, expected finite {shape}')
        return w

    def rms(y):
        return y / np.sqrt(np.mean(y**2, axis=-1, keepdims=True) + eps)

    def mix(y, block):
        prefix = block + '_hyper_connection.'
        z = rms(y).reshape(n, c*d) * (1 + read(prefix + 'hc_norm', c*d))
        hidden = z @ read(prefix + 'input_mix_weight_down', rank, c*d).T / c
        gates = (hidden * _sigmoid(hidden)) @ read(prefix + 'input_mix_weight_up', c*d, rank).T
        logits = z @ read(prefix + 'block_inject_weight', c, c*d).T / c
        return (z * _sigmoid(gates)).reshape(n, c, d).mean(axis=1), 2 * _sigmoid(logits)

    mixed, inject = mix(data, 'attn')

    def project(kind, rows):
        return mixed @ read('self_attn.' + kind + '_proj', rows, d).T

    paired = project('q', 2*heads*width).reshape(n, heads, 2, width)
    q = rms(paired[:, :, 0]) * (1 + read('self_attn.q_norm', width))
    k = rms(project('k', kv*width).reshape(n, kv, width)) * (1 + read('self_attn.k_norm', width))
    v = project('v', kv*width).reshape(n, kv, width)
    frequencies = base ** (-np.arange(0, size, 2, dtype=np.float64) / size)
    phases = np.exp(1j * np.outer(np.arange(n), frequencies))
    context = np.empty_like(q)
    for h in range(heads):
        group = h // (heads // kv)
        context[:, h] = _head(q[:, h], k[:, group], v[:, group], phases)
    gated = context * _sigmoid(paired[:, :, 1])
    branch = gated.reshape(n, heads*width) @ read('self_attn.o_proj', d, heads*width).T
    residual = data + branch[:, None, :] * inject[:, :, None]
    mlp, post = mix(residual, 'mlp')
    stages = dict(mixed=mixed, branch=branch, residual=residual, mlp=mlp, inject=post)
    if not all(np.isfinite(stage).all() for stage in stages.values()):
        raise ArithmeticError('nonfinite FP64 result')
    return stages
