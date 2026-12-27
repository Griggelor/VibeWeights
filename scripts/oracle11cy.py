"""Small, unpadded R2 layer-0 probes, in FP64 from decoded parameters.

Independent check of the equations in Neywa-Labs/mlx-vlm at
17b6dd1de772062a1255798e1d6f811c54fae1bd (qwen4_exp and qwen3_5).
Solve for all write amplitudes together instead of maintaining a recurrent
state. This is quadratic in prompt storage and intended for short tests.
"""
import numpy as np


def _sigmoid(x):
    return np.exp(-np.logaddexp(0., -x))


def _solve(q, k, v, retention, beta):
    """Single head. Past writes i<t survive with product g[i+1] ... g[t]."""
    n = len(v)
    survival = np.eye(n)
    for i in range(n - 1):
        survival[i+1:, i] = np.cumprod(retention[i+1:])
    # Write[t] + beta[t] * sum_{i<t} survival[t,i] <k[t],k[i]> Write[i]
    # = beta[t] v[t]. Read all writes through t, including the current one.
    coeff = np.tril(survival * (k @ k.T), -1)
    writes = np.linalg.solve(np.eye(n) + beta[:, None] * coeff, beta[:, None] * v)
    return (survival * (q @ k.T)) @ writes


def reference(x, weights, cfg):
    """One sequence from reset. Supply embeddings or post-PLE stream vectors."""
    c, d, r = (cfg[key] for key in ('hc_count', 'hidden_size', 'hc_lowrank'))
    nk, nv, dk, dv, width = (cfg['linear_' + key] for key in (
        'num_key_heads', 'num_value_heads', 'key_head_dim', 'value_head_dim',
        'conv_kernel_dim'))
    eps = cfg['rms_norm_eps']
    gate = cfg.get('output_gate_type') or cfg.get('hidden_act')
    if (min(c, d, r, nk, nv, dk, dv, width) <= 0 or nv % nk or c == 1
            or not np.isfinite(eps) or eps <= 0 or gate not in ('sigmoid', 'silu')
            or cfg['layer_types'][0] != 'linear_attention'):
        raise ValueError('unsupported linear layer configuration')
    data = np.asarray(x, dtype=np.float64)
    if (data.ndim not in (2, 3) or len(data) == 0 or data.shape[-1] != d
            or not np.isfinite(data).all()):
        raise ValueError('invalid embedding sequence')
    n = len(data)
    if data.ndim == 2:
        if 1 in cfg.get('ple_layer_ids', ()):
            raise ValueError('layer 0 requires post-PLE streams')
        data = np.tile(data[:, None, :], (1, c, 1))
    elif data.shape[1] != c:
        raise ValueError('wrong stream count')

    def read(name, *shape):
        w = np.asarray(weights[name], dtype=np.float64)
        if w.shape != shape or not np.isfinite(w).all():
            raise ValueError(f'invalid {name}, expected finite {shape}')
        return w

    def rms(y):
        return y / np.sqrt(np.mean(y*y, axis=-1, keepdims=True) + eps)

    def mix(y, block):
        prefix = block + '_hyper_connection.'
        scale = read(prefix + 'hc_norm.weight', c*d)
        u = rms(y).reshape(n, c*d) * (1 + scale)
        a = u @ read(prefix + 'input_mix_weight_down.weight', r, c*d).T / c
        b = (a * _sigmoid(a)) @ read(prefix + 'input_mix_weight_up.weight', c*d, r).T
        logits = u @ read(prefix + 'block_inject_weight.weight', c, c*d).T / c
        return (u * _sigmoid(b)).reshape(n, c, d).mean(axis=1), 2 * _sigmoid(logits)

    mixed, inject = mix(data, 'attn')

    def project(suffix, rows):
        return mixed @ read('linear_attn.in_proj_' + suffix + '.weight', rows, d).T

    channels = 2*nk*dk + nv*dv
    raw = project('qkv', channels)
    kernel = np.asarray(weights['linear_attn.conv1d.weight'], dtype=np.float64)
    if (kernel.shape not in ((channels, width), (channels, 1, width), (channels, width, 1))
            or not np.isfinite(kernel).all()):
        raise ValueError('invalid depthwise kernel')
    taps = kernel.reshape(channels, width)
    filtered = np.zeros_like(raw)
    for lag in range(min(n, width)):
        filtered[lag:] += raw[:n-lag] * taps[:, -1-lag]
    query, key, values = np.split(filtered * _sigmoid(filtered), [nk*dk, 2*nk*dk], axis=1)

    def unit(y):
        rows = y.reshape(n, nk, dk)
        return rows / np.sqrt(np.sum(rows**2, axis=-1, keepdims=True) + 1e-6)

    query = unit(query) / np.sqrt(dk)
    key = unit(key)
    values = values.reshape(n, nv, dv)
    rates = np.exp(read('linear_attn.A_log', nv))
    times = np.logaddexp(0., project('a', nv) + read('linear_attn.dt_bias', nv))
    retention = np.exp(-times * rates)
    beta = _sigmoid(project('b', nv))
    result = np.empty_like(values)
    for h in range(nv):
        j = h // (nv // nk)
        result[:, h] = _solve(query[:, j], key[:, j], values[:, h], retention[:, h], beta[:, h])
    z = project('z', nv*dv).reshape(n, nv, dv)
    gain = _sigmoid(z) if gate == 'sigmoid' else z * _sigmoid(z)
    gated = rms(result) * read('linear_attn.norm.weight', dv) * gain
    branch = gated.reshape(n, nv*dv) @ read('linear_attn.out_proj.weight', d, nv*dv).T
    residual = data + inject[:, :, None] * branch[:, None, :]
    mlp, post = mix(residual, 'mlp')
    stages = dict(mixed=mixed, branch=branch, residual=residual, mlp=mlp, inject=post)
    if not all(np.isfinite(stage).all() for stage in stages.values()):
        raise ArithmeticError('nonfinite FP64 result')
    return stages
