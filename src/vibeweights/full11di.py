"""Short text path for the first R2 full-attention layer, from position zero.

With no padding and at most 128 tokens every complete four-token block fits
in the indexer's 512 slots. In this domain its mask is exactly causal.
See Neywa-Labs/mlx-vlm 17b6dd1, qwen4_exp Qwen4ExpQSAIndexer.build_mask.
"""
import numpy as np

from .context11cy import _norm, mix, sigmoid


SPEC = dict(num_attention_heads=16, num_key_value_heads=2, head_dim=256,
            indexer_compress_ratio=4, indexer_budget=2048, attention_bias=False,
            attention_dropout=0., rope_parameters=dict(
                mrope_interleaved=True, mrope_section=[11, 11, 10],
                partial_rotary_factor=.25, rope_theta=10000000, type='default'))
LIMIT = 128


def shapes(cfg):
    """The public package additionally pins exact head geometry in front11cy."""
    keys = ('hidden_size', 'hc_count', 'hc_lowrank', 'num_attention_heads',
            'num_key_value_heads', 'head_dim', 'indexer_budget', 'indexer_compress_ratio')
    d, c, r, h, k, w, budget, ratio = dims = tuple(cfg.get(name) for name in keys)
    if (any(type(n) is not int or n <= 0 for n in dims) or c < 2 or h % k
            or budget < LIMIT or budget % ratio or cfg.get('attention_bias') is not False
            or cfg.get('attention_dropout') != 0 or cfg.get('layer_types', [])[3:4] != ['full_attention']
            or not 0 < cfg.get('rms_norm_eps', 0) < float('inf')):
        raise ValueError('unsupported full attention')
    rope = cfg.get('rope_parameters')
    if (type(rope) is not dict or rope != SPEC['rope_parameters'] or w != 256):
        raise ValueError('unsupported rotary configuration')
    params = {'q_proj': (2*h*w, d), 'k_proj': (k*w, d), 'v_proj': (k*w, d),
              'q_norm': (w,), 'k_norm': (w,), 'o_proj': (d, h*w)}
    result = {'self_attn.'+key+'.weight': shape for key, shape in params.items()}
    for stem in ('attn_hyper_connection.', 'mlp_hyper_connection.'):
        result[stem+'hc_norm.weight'] = (c*d,)
        result[stem+'input_mix_weight_down.weight'] = (r, c*d)
        result[stem+'input_mix_weight_up.weight'] = (c*d, r)
        result[stem+'block_inject_weight.weight'] = (c, c*d)
    return result


def _rotate(x, theta):
    # All three MRoPE axes use the same positions on text. Only the first
    # quarter rotates, in two halves, not adjacent real/imaginary pairs.
    half = x.shape[-1]//8
    phase = np.arange(x.shape[1], dtype='f')[:, None] * (
        np.float32(theta) ** (-np.arange(half, dtype='f')/half))
    co, si = np.cos(phase)[:, None], np.sin(phase)[:, None]
    a, b = x[..., :half], x[..., half:2*half]
    return np.concatenate((a*co-b*si, a*si+b*co, x[..., 2*half:]), axis=-1)


def _attention(x, weights, cfg, rotary, diagonal):
    b, t, d = x.shape
    h, k, w = (cfg[key] for key in ('num_attention_heads', 'num_key_value_heads', 'head_dim'))

    def weight(key):
        return weights['self_attn.'+key+'.weight']

    def project(key, count):
        return (x.reshape(b*t, d) @ weight(key+'_proj').T).reshape(b, t, count, w)

    def normalize(z, key):
        unit = _norm(z, cfg['rms_norm_eps'])*(1+weight(key+'_norm'))
        return _rotate(unit, cfg['rope_parameters']['rope_theta']) if rotary else unit

    qg = project('q', 2*h)
    q = normalize(qg[:, :, ::2], 'q').transpose(0, 2, 1, 3).reshape(b, k, h//k, t, w)
    key = normalize(project('k', k), 'k').transpose(0, 2, 3, 1)
    value = project('v', k).transpose(0, 2, 1, 3)
    logits = (q @ key[:, :, None]) * np.float32(w**-.5)
    visible = np.eye(t, dtype=bool) if diagonal else np.tri(t, dtype=bool)
    scores = np.where(visible, logits, -np.inf)
    mass = np.exp(scores - scores.max(axis=-1, keepdims=True))
    out = (mass/mass.sum(axis=-1, keepdims=True)) @ value[:, :, None]
    gated = out.reshape(b, h, t, w).transpose(0, 2, 1, 3) * sigmoid(qg[:, :, 1::2])
    return (gated.reshape(b*t, h*w) @ weight('o_proj').T).reshape(b, t, d)


def context(x, weights, cfg, *, rotary=True, diagonal=False):
    """Equal length, dense sequences only. No KV cache or inherited position."""
    required = shapes(cfg)
    if (not isinstance(x, np.ndarray) or x.dtype != np.float32 or x.ndim != 4
            or x.shape[-2:] != (cfg['hc_count'], cfg['hidden_size'])
            or not x.size or x.shape[1] > LIMIT or not np.isfinite(x).all()
            or type(rotary) is not bool or type(diagonal) is not bool
            or weights.keys() != required.keys()):
        raise ValueError('invalid short sequence or weight inventory')
    for key, shape in required.items():
        v = weights[key]
        if (not isinstance(v, np.ndarray) or v.dtype != np.float32 or v.shape != shape
                or not np.isfinite(v).all()):
            raise ValueError('invalid parameter '+key)
    with np.errstate(over='raise', invalid='raise', divide='raise', under='ignore'):
        mixed, pre = mix(x, weights, cfg, 'attn')
        branch = _attention(mixed, weights, cfg, rotary, diagonal)
        residual = x + pre[..., None]*branch[:, :, None, :]
        mlp, inject = mix(residual, weights, cfg, 'mlp')
    out = dict(mixed=mixed, branch=branch, residual=residual, mlp=mlp, inject=inject)
    if not all(np.isfinite(a).all() for a in out.values()):
        raise ValueError('nonfinite context output')
    return out
