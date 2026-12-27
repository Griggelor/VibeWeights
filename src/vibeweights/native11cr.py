"""Offline native import of a Cale R2 MLP layer. No runtime or code from a donor."""
import base64
from hashlib import sha256
import json
import os
import tempfile
from pathlib import Path
import re

import numpy as np

from .moe11co import PackedMoE
from .tensor11cn import SafeTensorSet, DTYPES, parse_json

R2 = '5b39047f897f55256877fd3b2c8127516fe4d198'
U17D = '3a3acaf3dd60e557e9f19d7326421622e7117e54'
DIGESTS = {
    "backbone.safetensors": "53c44cab9a8a149b2e173c552d3d7db3825182c4e0159f9a073b573f1d2685aa",
    "packed_moe-00001-of-00002.safetensors": "7a4a441a3ad78c471431c985f71c98cdbe41d09d1e07a88c320b38ab533ab7e5",
    "packed_moe-00002-of-00002.safetensors": "1892e6ea2832d2c511600e0f6f9de231236878fba8b5c950f9ad591ff3bb3af9",
    "tiktoken.model": "0962a705e31bbe4a227efd28017240ad97378a5aeb16ea0fa0b818048dda7315",
    "core_meta.json": "65e51cd57fc791f88df2f703f250d5e99c6852af05163d29fc2424deb0813337",
    "config.json": "78a0616fd691daafec7af0cf98aeb423c3e439372d9710e835f2cb7d6c36983a",
    "u17d_1_36l_raw32k_milestone1_sub3b_bf16.safetensors": "2854d33dbec4b6898a5b40feb20fd1bfd9db7b4bc876a4ed64b4219de0748b76"
}
BACKBONE, FIRST, SECOND, TOKENIZER, META, CONFIG, SMALL = DIGESTS
EMBED = 'language_model.model.embed_tokens'
INFO = 'vw.layer.spec'


def checked_data(path):
    if path.is_symlink() or not path.is_file() or path.stat().st_size > 8 << 20:
        raise ValueError('invalid metadata file')
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != DIGESTS[path.name]:
        raise ValueError('unexpected metadata digest')
    return raw


def donor_files(paths):
    return SafeTensorSet(paths, expected={p: DIGESTS[p.name] for p in paths})


def affine8(tensors, name, group, row=None):
    """Expand only a requested row for the vocabulary."""
    w, s, b = [tensors[name+'.'+key] if row is None else tensors.slice(name+'.'+key, row)
               for key in ('weight', 'scales', 'biases')]
    if (w.dtype != np.uint32 or w.ndim not in (1, 2) or s.dtype.kind != 'f'
            or b.dtype.kind != 'f' or s.shape != b.shape or s.shape[:-1] != w.shape[:-1]
            or group not in (64, 128) or w.shape[-1]*4 != group*s.shape[-1]):
        raise ValueError('unexpected affine 8-bit projection')
    code = w.astype('<u4', copy=False).tobytes()
    values = np.frombuffer(code, np.uint8).reshape(*s.shape, group)
    result = values.astype(np.float32)*s[..., None]+b[..., None]
    if not np.isfinite(result).all():
        raise ValueError('invalid dequantized weights')
    return result.reshape(*w.shape[:-1], w.shape[-1]*4)


def encode_words(ranks, text):
    if not isinstance(text, str) or not re.fullmatch(' ?[A-Za-z]+( [A-Za-z]+)*', text):
        raise ValueError('only space-separated ASCII words')
    ids = []
    for word in re.findall(' ?[A-Za-z]+', text):
        tokens = [bytes([v]) for v in word.encode()]
        while len(tokens) > 1:
            pairs = [(ranks.get(a+b, float('inf')), i)
                     for i, (a, b) in enumerate(zip(tokens, tokens[1:]))]
            rank, i = min(pairs)
            if rank == float('inf'):
                break
            tokens[i:i+2] = [tokens[i]+tokens[i+1]]
        ids.extend(ranks[part] for part in tokens)
    return ids


class Lexicon:
    """Input features for isolated English words. No inferred special tokens or chat template."""
    def __init__(self, path, tensors):
        self.ranks = {}
        for line in checked_data(path).splitlines():
            token, rank = line.split()
            raw = base64.b64decode(token, validate=True)
            if not raw or raw in self.ranks:
                raise ValueError('invalid token')
            self.ranks[raw] = int(rank)
        if set(self.ranks.values()) != set(range(len(self.ranks))):
            raise ValueError('invalid token ranks')
        self.tensors = tensors

    def ids(self, text):
        return encode_words(self.ranks, text)

    def __call__(self, text):
        return np.mean([affine8(self.tensors, EMBED, 64, i) for i in self.ids(text)], axis=0)


def layer_prefix(layer):
    if type(layer) is not int or layer not in range(40):
        raise ValueError('invalid R2 layer')
    return f'language_model.model.layers.{layer}.mlp.'


def _recipe(config, meta, layer):
    stem = layer_prefix(layer)
    cfg = config['text_config']
    if (cfg['hidden_size'], cfg['num_experts_per_tok'], cfg['num_experts']) != (2048, 8, 256):
        raise ValueError('incompatible R2 dimensions')
    q = config['quantization']
    tag = f'L{layer:02d}'
    return dict(schema='vw-r2-layer-1', revision=R2, layer=layer,
                norm=cfg.get('norm_topk_prob'), quant={k: v for k, v in q.items() if k.startswith(stem)},
                meta=dict(format=meta['format'], moe_bits=meta['moe_bits'],
                          spec=meta['spec'], layers={tag: meta['layers'][tag]}))


class Layer:
    """Original feed-forward weights on recipient-supplied states, no attention or PLE."""
    def __init__(self, tensors, recipe):
        try:
            self._initialize(tensors, recipe)
        except (KeyError, TypeError) as err:
            raise ValueError('incomplete R2 layer') from err

    def _initialize(self, tensors, recipe):
        if recipe['schema'] != 'vw-r2-layer-1' or recipe['revision'] != R2:
            raise ValueError('unknown transfer origin')
        self.layer = recipe['layer']
        prefix = layer_prefix(self.layer)
        self.gate = tensors[prefix+'gate.weight']
        if self.gate.shape != (256, 2048) or self.gate.dtype != np.float32:
            raise ValueError('incompatible R2 router')
        self.branch = PackedMoE(tensors, recipe['meta'], self.layer, 2048)
        if self.branch.n_experts != 256:
            raise ValueError('wrong router width')
        self.declared_norm = recipe['norm']
        if self.declared_norm is not None and type(self.declared_norm) is not bool:
            raise ValueError('invalid router normalization')
        self.shared = {}
        for key in ('gate', 'up', 'down', 'selector'):
            name = prefix+('shared_expert_gate' if key == 'selector' else f'shared_expert.{key}_proj')
            q = recipe['quant'][name]
            if q['bits'] != 8 or q.get('mode', 'affine') != 'affine':
                raise ValueError('unsupported shared quantization')
            mat = affine8(tensors, name, q['group_size'])
            expected = {'selector': (1, 2048), 'down': (2048, 512)}.get(key, (512, 2048))
            if mat.shape != expected:
                raise ValueError('incompatible shared projection')
            self.shared[key] = mat

    def forward(self, x, *, norm_topk_prob):
        x = np.asarray(x, dtype=np.float32)
        if not x.size or x.ndim not in (1, 2) or x.shape[-1] != 2048 or not np.isfinite(x).all():
            raise ValueError('finite R2 states required')
        route = self.branch.forward(x, x @ self.gate.T, top_k=8, norm_topk_prob=norm_topk_prob)
        shared = self.branch.shared(x, **self.shared)
        return route.output + shared, route

    @classmethod
    def load(cls, path, digest):
        with SafeTensorSet([path], expected={path: digest}) as f:
            if INFO not in f:
                raise ValueError('missing transfer spec')
            info = f[INFO]
            if info.dtype != np.uint8 or info.ndim != 1 or info.size > 1 << 20:
                raise ValueError('invalid transfer spec')
            return cls(f, parse_json(info.tobytes()))


def _write(path, tensors, names, recipe):
    target = Path(path)
    if target.exists() or target.is_symlink():
        raise FileExistsError(target)
    with tempfile.TemporaryDirectory(dir=target.parent) as temp:
        stage = Path(temp)/'layer'
        digest = _stream(stage, tensors, names, recipe)
        os.link(stage, target)
    return digest


def _stream(path, tensors, names, recipe):
    """Keep packed W4/W8 and exact BF16 bits. Stream one tensor at a time."""
    raw = json.dumps(recipe, separators=(',', ':'), sort_keys=True, allow_nan=False).encode()
    header = {INFO: dict(dtype='U8', shape=[len(raw)], data_offsets=[0, len(raw)])}
    start = len(raw)
    for name in names:
        dtype, shape = tensors.dtype(name), tensors.shape(name)
        end = start + int(np.prod(shape))*np.dtype(DTYPES[dtype]).itemsize
        header[name] = dict(dtype=dtype, shape=shape, data_offsets=[start, end])
        start = end
    encoded = json.dumps(header, separators=(',', ':')).encode()
    encoded += b' '*(-len(encoded) % 8)
    digest = sha256()
    with Path(path).open('xb') as f:
        def emit(chunk):
            digest.update(chunk)
            f.write(chunk)

        emit(len(encoded).to_bytes(8, 'little')+encoded+raw)
        for name in names:
            arr = tensors[name]
            if tensors.dtype(name) == 'BF16':
                arr = (arr.view(np.uint32) >> 16).astype('<u2')
            emit(arr.tobytes())
    return digest.hexdigest()


def export_layer(root, layer, out):
    """Return a local snapshot after checking every required source shard."""
    root, out = Path(root), Path(out)
    prefix = layer_prefix(layer)
    meta = parse_json(checked_data(root/META))
    config = parse_json(checked_data(root/CONFIG))
    try:
        recipe = _recipe(config, meta, layer)
    except (KeyError, TypeError) as err:
        raise ValueError('missing R2 metadata') from err
    paths = [root/BACKBONE]
    if meta.get('moe_shards') != [FIRST, SECOND]:
        raise ValueError('unknown R2 shards')
    for shard in meta['moe_shards']:
        candidate = root/shard
        if not candidate.exists():
            continue
        with SafeTensorSet([candidate]) as index:
            if f'L{layer:02d}.live_r_mask' in index:
                paths.append(candidate)
                break
    if len(paths) != 2:
        raise ValueError('missing shard for selected layer')
    with donor_files(paths) as tensors:
        names = sorted(n for n in tensors if n.startswith((prefix, f'L{layer:02d}.')))
        original = Layer(tensors, recipe)
        digest = _write(out, tensors, names, recipe)
        return original, digest, dict(files=[p.name for p in paths], tensors=len(names),
                                      verified=tensors.hashed_bytes, read=tensors.bytes_read)
