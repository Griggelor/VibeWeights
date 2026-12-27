"""Extract an English vocabulary and the native, context-dependent R2 front end."""
from pathlib import Path
import re

import numpy as np

from . import full11di, native11cr as cr
from .context11cy import context, mix, shapes, unpack
from .tensor11cn import SafeTensorSet, parse_json

BASE = 'language_model.model.'
MIXER = BASE+'hyper_connection_mixer.'
SPEC = dict(hidden_size=2048, hc_count=4, hc_lowrank=256, linear_num_key_heads=16,
            linear_num_value_heads=32, linear_key_head_dim=128, linear_value_head_dim=128,
            linear_conv_kernel_dim=4, output_gate_type='sigmoid', rms_norm_eps=1e-6,
            ple_layer_ids=[2], vocab_size=248320)
_WORD = re.compile(b' ?[A-Za-z]+| ')


class _Subset:
    """Expose just the useful W8 vocabulary rows to the existing streaming writer."""
    def __init__(self, source, ids):
        ids = tuple(ids)
        if (not ids or any(type(i) is not int or not 0 <= i < 2**40 for i in ids)
                or any(a >= b for a, b in zip(ids, ids[1:]))):
            raise ValueError('invalid embedding subset')
        self.src, self.ids = source, np.array(ids)
        self.dtype = source.dtype

    def shape(self, key):
        shape = self.src.shape(key)
        if not key.startswith(cr.EMBED+'.'):
            return shape
        expected = {'weight': 'U32', 'biases': 'BF16', 'scales': 'BF16'}
        if (len(shape) != 2 or self.ids[-1] >= shape[0]
                or self.dtype(key) != expected.get(key.split('.')[-1])):
            raise ValueError('incompatible embedding subset')
        return (len(self.ids), *shape[1:])

    def __getitem__(self, key):
        if not key.startswith(cr.EMBED+'.'):
            return self.src[key]
        size = self.src.shape(key)[0]
        dest = np.empty(self.shape(key), np.uint32 if self.dtype(key) == 'U32' else np.float32)
        for start in range(0, size, 2048):
            end = min(start+2048, size)
            lo, hi = np.searchsorted(self.ids, (start, end))
            if lo != hi:
                dest[lo:hi] = self.src.rows(key, start, end)[self.ids[lo:hi]-start]
        return dest


def prefix(index):
    if type(index) is not int or index not in (0, 1, 2, 3):
        raise ValueError('only the first four blocks are supported')
    return BASE+f'layers.{index}.'


def _check(cfg, depth):
    if (type(depth) is not int or depth not in (1, 2, 3, 4) or type(cfg) is not dict
            or any(cfg.get(k) != v for k, v in SPEC.items())
            or cfg.get('layer_types', [])[:depth] != (['linear_attention']*3+['full_attention'])[:depth]
            or (depth == 4 and any(cfg.get(k) != v for k, v in full11di.SPEC.items()))):
        raise ValueError('unexpected front-end configuration')


def export(root, out, *, depth=1):
    """Write one front package and one separate routed MLP for each requested block."""
    root, out = Path(root), Path(out)
    if out.resolve().is_relative_to(root.resolve()):
        raise ValueError('keep exports outside source')
    cfg = parse_json(cr.checked_data(root/cr.CONFIG))
    text_cfg = cfg['text_config']
    _check(text_cfg, depth)
    out.mkdir(parents=True, exist_ok=False)
    stems = (cr.EMBED+'.', MIXER) + tuple(prefix(i) for i in range(depth))
    with cr.donor_files([root/cr.BACKBONE]) as source:
        ranks = cr.Lexicon(root/cr.TOKENIZER, source).ranks
        words = sorted((i, token.decode('ascii')) for token, i in ranks.items() if _WORD.fullmatch(token))
        ids = [row[0] for row in words]
        names = sorted(k for k in source if k.startswith(stems) and '.mlp.' not in k
                       and '.self_attn.indexer.' not in k)
        quant = {k: v for k, v in cfg['quantization'].items() if k+'.weight' in names}
        info = dict(schema='vw-front-1', revision=cr.R2, depth=depth, words=words,
                    config=text_cfg, quant=quant)
        pin = cr._write(out/'front.safetensors', _Subset(source, ids), names, info)
        record = dict(front=pin, depth=depth, tokens=len(ids), front_tensors=len(names),
                      front_bytes=(out/'front.safetensors').stat().st_size,
                      front_read=source.bytes_read, verified=source.hashed_bytes, mlps=[])
        if depth == 1:
            # Early check of the next block's addressing before planning a table import.
            key = prefix(1)+'ple.ple_embedding.'
            record['next_ple'] = {k[len(key):]: source[k].tolist() for k in source
                                  if k.startswith(key) and source.dtype(k) == 'I64'}
    for idx in range(depth):
        p = out/f'mlp{idx}.safetensors'
        model, digest, cost = cr.export_layer(root, idx, p)
        if model.declared_norm not in (None, True) or model.branch.mode != 'nofallback':
            raise ValueError('unexpected routing configuration')
        del model
        record['mlps'].append(dict(pin=digest, bytes=p.stat().st_size, extraction=cost))
    return record


def decode(store, stem, quant, audit=None):
    """Decode only this module. The optional audit receives each packed matrix."""
    weights = {}
    for key in store:
        if not key.startswith(stem) or key.endswith(('.scales', '.biases')):
            continue
        suffix = key[len(stem):]
        base = key.removesuffix('.weight')
        if base+'.scales' in store or base+'.biases' in store:
            q = quant.get(base, {})
            if q.get('mode') != 'affine' or not key.endswith('.weight'):
                raise ValueError('missing or unsupported quantization')
            words, scales, offsets = [store[base+'.'+k] for k in ('weight', 'scales', 'biases')]
            value = unpack(words, scales, offsets, q['bits'], q['group_size'])
            if audit:
                audit(key, words, scales, offsets, q['bits'], value)
        else:
            if store.dtype(key) not in ('BF16', 'F32', 'I64'):
                raise ValueError('invalid unquantized parameter')
            value = store[key]
        value.flags.writeable = False
        weights[suffix] = value
    return weights


class Front:
    """A read-only native block provider with no shared state between utterances."""
    def __init__(self, root, record, *, audit=None):
        root = Path(root)
        file = root/'front.safetensors'
        with SafeTensorSet([file], expected={file: record['front']}) as source:
            shape = source.shape(cr.INFO)
            if source.dtype(cr.INFO) != 'U8' or len(shape) != 1 or not 0 < shape[0] <= 4 << 20:
                raise ValueError('invalid descriptor')
            info = parse_json(source[cr.INFO].tobytes())
            self.cfg, self.depth = info['config'], info['depth']
            _check(self.cfg, self.depth)
            if (info['schema'] != 'vw-front-1' or info['revision'] != cr.R2
                    or self.depth != len(record['mlps']) or self.depth != record['depth']):
                raise ValueError('incompatible package')
            self.ranks = {}
            self.rows = {}
            last = -1
            for row, (idx, word) in enumerate(info['words']):
                token = word.encode('ascii')
                if (type(idx) is not int or not last < idx < self.cfg['vocab_size']
                        or token in self.ranks or not _WORD.fullmatch(token)):
                    raise ValueError('invalid token inventory')
                self.ranks[token], self.rows[idx], last = idx, row, idx
            if (not all(bytes([x]) in self.ranks for x in b' ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz')
                    or info['quant'][cr.EMBED] != dict(bits=8, group_size=64, mode='affine')):
                raise ValueError('invalid word embedding format')
            self.table = tuple(source[cr.EMBED+'.'+part] for part in ('weight', 'scales', 'biases'))
            for tensor, width, dtype in zip(self.table, (512, 32, 32), (np.uint32, np.float32, np.float32)):
                if tensor.shape != (len(self.rows), width) or tensor.dtype != dtype:
                    raise ValueError('embedding inventory mismatch')
            self.mixer = decode(source, MIXER, info['quant'], audit)
            dim = self.cfg['hc_count']*self.cfg['hidden_size']
            rank = self.cfg['hc_lowrank']
            required = {'hc_norm.weight': (dim,), 'input_mix_weight_down.weight': (rank, dim),
                        'input_mix_weight_up.weight': (dim, rank)}
            if set(self.mixer) != set(required) or any(
                    self.mixer[k].shape != shape or self.mixer[k].dtype != np.float32
                    for k, shape in required.items()):
                raise ValueError('invalid final mixer')
            self.weights = [decode(source, prefix(idx), info['quant'], audit) for idx in range(self.depth)]
            for i, weights in enumerate(self.weights):
                required = full11di.shapes(self.cfg) if i == 3 else shapes(self.cfg)
                if (i == 3 and weights.keys() != required.keys()) or any(
                        k not in weights or weights[k].shape != shape for k, shape in required.items()):
                    raise ValueError('incorrect layer shape')
        self.mlps = [cr.Layer.load(root/f'mlp{i}.safetensors', v['pin'])
                     for i, v in enumerate(record['mlps'])]
        if any(layer.layer != i or layer.declared_norm not in (None, True)
               or layer.branch.mode != 'nofallback' for i, layer in enumerate(self.mlps)):
            raise ValueError('MLP slot does not match package')

    def tokenize(self, text):
        if not isinstance(text, str) or not 1 <= len(text) <= 1024:
            raise ValueError('expected a short English phrase')
        return cr.encode_words(self.ranks, text)

    def embeddings(self, ids):
        if not isinstance(ids, (list, tuple)) or not ids or any(
                type(i) is not int or i not in self.rows for i in ids):
            raise ValueError('unavailable embedding ID')
        rows = [self.rows[i] for i in ids]
        return unpack(*(part[rows] for part in self.table), 8, 64)

    def start(self, ids):
        x = self.embeddings(ids)
        return np.broadcast_to(x[:, None, :], (len(ids), self.cfg['hc_count'], x.shape[-1]))

    def block(self, x, idx=0, *, augmented=False):
        if type(idx) is not int or not 0 <= idx < self.depth:
            raise ValueError('layer unavailable')
        if type(augmented) is not bool or augmented != (idx+1 in self.cfg['ple_layer_ids']):
            raise ValueError('incorrect PLE stage')
        compute = full11di.context if idx == 3 else context
        pre = compute(x, self.weights[idx], self.cfg)
        flat = pre['mlp'].reshape(-1, self.cfg['hidden_size'])
        branch, trace = self.mlps[idx].forward(flat, norm_topk_prob=True)
        return pre, inject(pre, branch), trace

    def read(self, streams):
        return mix(streams, self.mixer, self.cfg)


def inject(pre, branch):
    expected = pre['mlp'].shape
    if branch.shape != (expected[0]*expected[1], expected[2]) or not np.isfinite(branch).all():
        raise ValueError('incorrect MLP output')
    return pre['residual'] + pre['inject'][..., None]*branch.reshape(expected)[:, :, None, :]
