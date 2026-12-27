"""Causal linear R2 block in the recipient. All axes explicit, no persistent state."""
import numpy as np


def unpack(words, scales, biases, bits, group):
    """Expand little-endian affine rows. W5/W6 fields cross word boundaries."""
    if (type(bits) is not int or bits not in (5, 6, 8) or type(group) is not int
            or group != 64 or not all(isinstance(a, np.ndarray) and a.ndim == 2 and a.size
                                      for a in (words, scales, biases))
            or words.dtype != np.uint32 or scales.dtype != np.float32
            or biases.dtype != np.float32 or scales.shape != biases.shape
            or words.shape != (len(scales), scales.shape[1]*group*bits//32)
            or not np.isfinite(scales).all() or not np.isfinite(biases).all()):
        raise ValueError('incompatible affine weights')
    width = scales.shape[1]*group
    dense = np.empty((len(words), width), np.float32)
    offsets = np.arange(width)*bits
    byte, shift = offsets//8, (offsets % 8).astype(np.uint16)
    for i in range(0, len(words), 256):
        block = slice(i, i+256)
        raw = np.ascontiguousarray(words[block], dtype='<u4').view(np.uint8)
        pair = raw.astype(np.uint16)
        pair[:, :-1] |= pair[:, 1:] << 8
        target = dense[block].reshape(len(raw), -1, group)
        target[:] = ((pair[:, byte] >> shift) & ((1 << bits)-1)).reshape(target.shape)
        with np.errstate(over='raise', invalid='raise'):
            target *= scales[block, :, None]
            target += biases[block, :, None]
    return dense


def sigmoid(x):
    return np.float32(.5) + np.float32(.5)*np.tanh(x*np.float32(.5))


def _norm(x, eps):
    return x/np.sqrt(np.mean(np.square(x), axis=-1, keepdims=True) + eps)


def mix(streams, weights, cfg, name=None):
    """Mix normalized features within a token and return the residual injection gates."""
    b, t, c, d = streams.shape
    key = '' if name is None else name+'_hyper_connection.'
    gain = weights[key+'hc_norm.weight']
    normed = _norm(streams, cfg['rms_norm_eps']).reshape(b*t, c*d)*(gain + 1)
    small = (normed @ weights[key+'input_mix_weight_down.weight'].T) / c
    mask = sigmoid((small*sigmoid(small)) @ weights[key+'input_mix_weight_up.weight'].T)
    state = (normed*mask).reshape(b, t, c, d).mean(axis=2)
    if name is None:
        return state
    gate = normed @ weights[key+'block_inject_weight.weight'].T
    return state, 2*sigmoid(gate.reshape(b, t, c)/c)


def _delta(q, k, v, decay, beta, recurrent):
    """Each batch member starts with its own zero state. Read after write."""
    batch, length, heads, dv = v.shape
    memory = np.zeros((batch, heads, dv, q.shape[-1]), dtype=np.float32)
    out = np.empty_like(v)
    for i in range(length):
        if not recurrent:
            memory.fill(0)
        memory *= decay[:, i, :, None, None]
        key = k[:, i]
        innovation = v[:, i] - np.einsum('bhvk,bhk->bhv', memory, key)
        innovation *= beta[:, i, :, None]
        memory += innovation[..., None] * key[:, :, None, :]
        out[:, i] = np.einsum('bhvk,bhk->bhv', memory, q[:, i])
    return out


def _attention(x, weights, cfg, history, recurrent):
    b, t, d = x.shape
    nk, nv, dk, dv, width = (cfg['linear_'+k] for k in (
        'num_key_heads', 'num_value_heads', 'key_head_dim', 'value_head_dim', 'conv_kernel_dim'))

    def weight(suffix):
        return weights['linear_attn.'+suffix]

    def project(name):
        return (x.reshape(b*t, d) @ weight('in_proj_'+name+'.weight').T).reshape(b, t, -1)

    raw = project('qkv')
    taps = weight('conv1d.weight')[:, :, 0]
    conv = raw*taps[:, -1]
    if history:
        for i in range(1, min(width, t)):
            conv[:, i:] += raw[:, :-i]*taps[:, -1-i]
    conv *= sigmoid(conv)
    q, k, v = np.split(conv, [nk*dk, 2*nk*dk], axis=-1)

    def prepare(a):
        vec = a.reshape(b, t, nk, dk)
        unit = vec/np.sqrt(np.sum(vec*vec, axis=-1, keepdims=True) + 1e-6)
        return np.repeat(unit, nv//nk, axis=2)

    q, k = prepare(q)*np.float32(dk**-.5), prepare(k)
    steps = np.logaddexp(np.float32(0), project('a')+weight('dt_bias'))
    decay = np.exp(-np.exp(weight('A_log'))*steps)
    values = _delta(q, k, v.reshape(b, t, nv, dv), decay, sigmoid(project('b')), recurrent)
    z = project('z').reshape(values.shape)
    gate = sigmoid(z)
    if cfg['output_gate_type'] == 'silu':
        gate *= z
    out = _norm(values, cfg['rms_norm_eps'])*weight('norm.weight')*gate
    return (out.reshape(b*t, nv*dv) @ weight('out_proj.weight').T).reshape(b, t, d)


def shapes(cfg):
    d, c, rank = (cfg[k] for k in ('hidden_size', 'hc_count', 'hc_lowrank'))
    nk, nv, dk, dv, width = (cfg['linear_'+k] for k in (
        'num_key_heads', 'num_value_heads', 'key_head_dim', 'value_head_dim', 'conv_kernel_dim'))
    if (any(type(n) is not int or n <= 0 for n in (d, c, rank, nk, nv, dk, dv, width))
            or not cfg.get('layer_types') or cfg['layer_types'][0] != 'linear_attention'
            or c < 2 or nv % nk or cfg['output_gate_type'] not in ('sigmoid', 'silu')
            or not 0 < cfg['rms_norm_eps'] < float('inf')):
        raise ValueError('incompatible linear attention configuration')
    channels = nk*dk*2 + nv*dv
    linear = {'conv1d.weight': (channels, width, 1), 'in_proj_qkv.weight': (channels, d),
              'in_proj_a.weight': (nv, d), 'in_proj_b.weight': (nv, d),
              'in_proj_z.weight': (nv*dv, d), 'out_proj.weight': (d, nv*dv),
              'dt_bias': (nv,), 'A_log': (nv,), 'norm.weight': (dv,)}
    result = {'linear_attn.'+key: shape for key, shape in linear.items()}
    for key in ('attn_hyper_connection.', 'mlp_hyper_connection.'):
        result[key+'hc_norm.weight'] = (c*d,)
        result[key+'input_mix_weight_down.weight'] = (rank, c*d)
        result[key+'input_mix_weight_up.weight'] = (c*d, rank)
        result[key+'block_inject_weight.weight'] = (c, c*d)
    return result


def context(x, weights, cfg, *, history=True, recurrent=True):
    """Input is [batch, length, streams, hidden], already augmented if PLE applies."""
    if (not isinstance(x, np.ndarray) or x.dtype != np.float32 or x.ndim != 4
            or x.shape[-2:] != (cfg['hc_count'], cfg['hidden_size'])
            or not x.size or not np.isfinite(x).all()
            or type(history) is not bool or type(recurrent) is not bool):
        raise ValueError('invalid stream batch')
    for key, shape in shapes(cfg).items():
        value = weights.get(key)
        if (not isinstance(value, np.ndarray) or value.dtype != np.float32 or value.shape != shape
                or not np.isfinite(value).all()):
            raise ValueError('invalid parameter '+key)
    with np.errstate(over='raise', invalid='raise', divide='raise', under='ignore'):
        mixed, pre = mix(x, weights, cfg, 'attn')
        branch = _attention(mixed, weights, cfg, history, recurrent)
        residual = x + pre[..., None]*branch[:, :, None, :]
        mlp, inject = mix(residual, weights, cfg, 'mlp')
    out = dict(mixed=mixed, branch=branch, residual=residual, mlp=mlp, inject=inject)
    if not all(np.isfinite(a).all() for a in out.values()):
        raise ValueError('nonfinite context output')
    return out
