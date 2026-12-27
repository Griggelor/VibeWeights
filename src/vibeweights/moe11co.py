"""Native routed branch of one Cale standalone W4 layer, independent of MLX.

The caller supplies the input representation and router logits. The original
backbone and the shared branch are not implicitly part of the routed result.
"""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from hashlib import sha256
from struct import Struct

import numpy as np


@dataclass(frozen=True)
class RoutedResult:
    output: np.ndarray
    indices: np.ndarray
    scores: np.ndarray
    macs: int
    experts_executed: tuple[int, ...]


def _integer(value, name, minimum=1):
    if type(value) is not int or value < minimum:
        raise ValueError(f"{name} must be an integer >= {minimum}")
    return value


def _mapping(value, name):
    if not isinstance(value, Mapping):
        raise ValueError(f"invalid {name} mapping")
    return value


def _float(value, name, shape):
    a = np.asarray(value)
    if a.dtype.kind != "f" or a.shape != shape or not a.size:
        raise ValueError(f"expected nonempty floating {name} with shape {shape}")
    with np.errstate(over="ignore"):
        a = a.astype(np.float32, copy=False)
    if not np.isfinite(a).all():
        raise ValueError(f"nonfinite {name}")
    return a


def _binary(value, name, ndim):
    a = np.asarray(value)
    if (a.ndim != ndim or not a.size or a.dtype.kind not in "bui"
            or np.any((a != 0) & (a != 1))):
        raise ValueError(f"invalid binary mask {name}")
    return a.astype(bool)


def _group(fmt):
    fmt = _mapping(fmt, "quantization")
    if _integer(fmt.get("bits"), "bits") != 4 or fmt.get("mode", "affine") != "affine":
        raise ValueError("expected affine W4")
    size = _integer(fmt.get("group_size"), "group_size")
    if size not in (32, 64, 128):
        raise ValueError("unsupported group_size")
    return size


@dataclass(frozen=True)
class _Projection:
    words: np.ndarray
    scales: np.ndarray
    offsets: np.ndarray

    @classmethod
    def load(cls, get, name, slots, rows, columns, group):
        if columns % group:
            raise ValueError(f"{name} columns incompatible with group_size")
        words = get(name + ".weight")
        if words.dtype != np.uint32 or words.shape != (slots, rows, columns // 8):
            raise ValueError(f"invalid U32 weight {name}")
        shape = (slots, rows, columns // group)
        scales = _float(get(name + ".scales"), name + ".scales", shape)
        offsets = _float(get(name + ".biases"), name + ".biases", shape)
        return cls(words.copy(), scales.copy(), offsets.copy())

    def detach(self, slot):
        return _Projection(*(a[slot:slot + 1].copy() for a in
                             (self.words, self.scales, self.offsets)))

    def apply(self, x, slot):
        # MLX affine W4 stores the first column in the low nibble.
        codes = (self.words[slot, :, :, None] >> np.arange(0, 32, 4, dtype=np.uint32)) & 15
        scales = self.scales[slot]
        mat = codes.reshape(*scales.shape, -1).astype(np.float32)
        del codes
        mat *= scales[..., None]
        mat += self.offsets[slot][..., None]
        return x @ mat.reshape(len(scales), -1).T


@dataclass(frozen=True)
class _Bucket:
    active: np.ndarray
    gu: _Projection
    dn: _Projection


def _swiglu(g, u):
    # Stable sigmoid, including very negative finite gate values.
    return (g * np.exp(-np.logaddexp(0.0, -g))) * u


def _evaluate(bucket, slot, x, bias):
    with np.errstate(over="raise", invalid="raise", under="ignore"):
        g, u = np.split(bucket.gu.apply(x, slot), 2, axis=-1)
        h = np.where(bucket.active[slot], _swiglu(g, u), 0.0)
        out = bucket.dn.apply(h, slot)
        if bias is not None:
            out += bias
    return _float(out, "expert output", x.shape)


_HEADER = Struct("<8sIIIIIII")
_MAGIC = b"VW11CO01"


@dataclass(frozen=True)
class DetachedExpert:
    """Independent single-slot kernel. No reference to the layer or source files."""
    layer: int
    expert_id: int
    hidden_size: int
    _bucket: _Bucket
    _bias: np.ndarray | None

    def pack(self) -> bytes:
        """Serialize one standalone W4 expert. All dimensions use little-endian U32."""
        b = self._bucket
        width = b.active.shape[1]
        parts = [_HEADER.pack(_MAGIC, self.layer, self.expert_id, self.hidden_size, width,
                              self.hidden_size // b.gu.scales.shape[-1],
                              width // b.dn.scales.shape[-1], int(self._bias is not None)),
                 b.active.astype("u1").tobytes()]
        for p in (b.gu, b.dn):
            parts.extend((p.words.astype("<u4", copy=False).tobytes(),
                          p.scales.astype("<f4", copy=False).tobytes(),
                          p.offsets.astype("<f4", copy=False).tobytes()))
        if self._bias is not None:
            parts.append(self._bias.astype("<f4", copy=False).tobytes())
        return b"".join(parts)

    @property
    def packed_bytes(self) -> int:
        arrays = [self._bucket.active]
        for projection in (self._bucket.gu, self._bucket.dn):
            arrays.extend((projection.words, projection.scales, projection.offsets))
        if self._bias is not None:
            arrays.append(self._bias)
        return sum(a.nbytes for a in arrays)

    @property
    def macs(self) -> int:
        return 3 * self.hidden_size * self._bucket.active.shape[1]

    def __call__(self, x: np.ndarray) -> np.ndarray:
        x = _float(x, "input", (*np.shape(x)[:-1], self.hidden_size))
        return _evaluate(self._bucket, 0, x, self._bias)


def restore(blob: bytes, expected_sha256: str) -> DetachedExpert:
    """Load an independently pinned capsule without invoking any object loader."""
    if type(blob) is not bytes or len(blob) < _HEADER.size:
        raise ValueError("invalid expert capsule")
    if type(expected_sha256) is not str or sha256(blob).hexdigest() != expected_sha256:
        raise ValueError("expert digest mismatch")
    magic, layer, eid, d, width, gu_group, dn_group, bias = _HEADER.unpack_from(blob)
    if (magic != _MAGIC or bias > 1 or not d or not width
            or gu_group not in (32, 64, 128) or dn_group not in (32, 64, 128)
            or d % gu_group or width % dn_group):
        raise ValueError("invalid expert header")
    size = _HEADER.size + width + 3*d*width//2 + 8*(2*width*(d//gu_group) + d*(width//dn_group)) + 4*d*bias
    if len(blob) != size:
        raise ValueError("invalid expert payload size")
    cursor = _HEADER.size

    def read(dtype, *shape):
        nonlocal cursor
        count = 1
        for axis in shape:
            count *= axis
        a = np.frombuffer(blob, dtype=dtype, count=count, offset=cursor).reshape(shape)
        cursor += a.nbytes
        if a.dtype.kind == "f" and not np.isfinite(a).all():
            raise ValueError("nonfinite expert payload")
        return a

    def projection(rows, cols, group):
        return _Projection(read("<u4", 1, rows, cols//8),
                           read("<f4", 1, rows, cols//group),
                           read("<f4", 1, rows, cols//group))

    active = _binary(read("u1", 1, width), "active", 2)
    if not active.any():
        raise ValueError("empty expert")
    bucket = _Bucket(active, projection(2*width, d, gu_group), projection(d, width, dn_group))
    return DetachedExpert(layer, eid, d, bucket, read("<f4", d) if bias else None)


class PackedMoE:
    """Snapshot one exported layer. Only selected experts are expanded."""

    def __init__(self, tensors: Mapping[str, np.ndarray], core_meta: Mapping,
                 layer: int, hidden_size: int):
        prefix = f"L{_integer(layer, 'layer', 0):02d}"
        self.layer = layer
        d = self.hidden_size = _integer(hidden_size, "hidden_size")
        core = _mapping(core_meta, "core_meta")
        if core.get("format") != "cale_standalone_mlx_v1" or _integer(core.get("moe_bits"), "moe_bits") != 4:
            raise ValueError("expected Cale standalone v1 W4")
        meta = _mapping(_mapping(core.get("layers"), "layers").get(prefix), prefix)
        spec = _mapping(core.get("spec", {}), "spec")
        self.mode = spec.get("routed_mode", "nofallback")
        if self.mode not in ("nofallback", "renorm_survivors", "sink_all_live", "sink_topk"):
            raise ValueError("unsupported routed_mode")
        self._k_live = _integer(spec.get("top_k_live", 8), "top_k_live")
        gu_group = _group(meta.get("gu_fmt"))
        dn_group = _group(meta.get("dn_fmt"))

        def get(suffix):
            key = prefix + "." + suffix
            try:
                return np.asarray(tensors[key])
            except KeyError as exc:
                raise ValueError(f"missing tensor {key}") from exc

        self._mask = _binary(get("live_r_mask"), "live_r_mask", 1)
        self.live_ids = tuple(map(int, np.flatnonzero(self._mask)))
        n = self.n_experts = len(self._mask)
        count = _integer(meta.get("n_buckets"), "n_buckets")
        if count > len(self.live_ids):
            raise ValueError("too many buckets for live experts")
        self._slots: dict[int, tuple[_Bucket, int]] = {}
        for i in range(count):
            key = f"b{i}."
            active = _binary(get(key + "active"), key + "active", 2)
            slots, width = active.shape
            dummy = slots - 1
            if dummy < 1 or active[-1].any() or not active[:-1].any(axis=1).all():
                raise ValueError(f"invalid active or dummy slot in {key}")
            remap = get(key + "remap")
            if (remap.shape != (n,) or remap.dtype.kind not in "ui"
                    or np.any(remap < 0) or np.any(remap > dummy)):
                raise ValueError(f"invalid remap in {key}")
            ids = np.flatnonzero(remap != dummy)
            if (len(ids) != dummy or len(np.unique(remap[ids])) != dummy
                    or not self._mask[ids].all() or self._slots.keys() & set(ids)):
                raise ValueError(f"remap must uniquely cover live slots in {key}")
            bucket = _Bucket(
                active,
                _Projection.load(get, key + "gu", slots, 2 * width, d, gu_group),
                _Projection.load(get, key + "dn", slots, d, width, dn_group),
            )
            for eid in ids:
                self._slots[int(eid)] = (bucket, int(remap[eid]))
        if len(self._slots) != len(self.live_ids):
            raise ValueError("live_r_mask includes unmapped experts")

        self._bias = self._delta = None
        if prefix + ".bias" in tensors:
            self._bias = _float(get("bias"), "bias", (n, d)).copy()
        if prefix + ".dW_sh" in tensors:
            a = get("dW_sh")
            if a.ndim != 2:
                raise ValueError("expected dW_sh matrix")
            self._delta = _float(a, "dW_sh", (a.shape[0], d)).copy()
        self.has_shared_delta = self._delta is not None

    def _lookup(self, expert_id):
        if isinstance(expert_id, np.integer):
            expert_id = int(expert_id)
        if type(expert_id) is not int or expert_id not in self._slots:
            raise ValueError("expected a live expert ID")
        return self._slots[expert_id]

    def _input(self, x):
        return _float(x, "input", (*np.shape(x)[:-1], self.hidden_size))

    def expert_macs(self, expert_id: int) -> int:
        """Matrix MACs per token, including padded channels."""
        bucket, _ = self._lookup(expert_id)
        return 3 * self.hidden_size * bucket.active.shape[1]

    def expert(self, x: np.ndarray, expert_id: int) -> np.ndarray:
        """Apply one live expert with its output bias, without weighting."""
        bucket, slot = self._lookup(expert_id)
        bias = None if self._bias is None else self._bias[expert_id]
        return _evaluate(bucket, slot, self._input(x), bias)

    def detach(self, expert_id: int) -> DetachedExpert:
        """Keep exactly one packed expert, including its mask and optional bias."""
        bucket, slot = self._lookup(expert_id)
        single = _Bucket(bucket.active[slot:slot + 1].copy(),
                         bucket.gu.detach(slot), bucket.dn.detach(slot))
        bias = None if self._bias is None else self._bias[expert_id].copy()
        return DetachedExpert(self.layer, int(expert_id), self.hidden_size, single, bias)

    def _route(self, logits, top_k, norm):
        if _integer(top_k, "top_k") > self.n_experts or type(norm) is not bool:
            raise ValueError("invalid top_k or norm_topk_prob")
        # A stable descending sort resolves exact ties by smaller original ID.
        with np.errstate(under="ignore", over="ignore"):
            p = np.exp(logits - logits.max(axis=1, keepdims=True))
        p /= p.sum(axis=1, keepdims=True)
        teacher = np.argsort(-p, axis=1, kind="stable")[:, :top_k]
        mass = np.take_along_axis(p, teacher, axis=1).sum(axis=1, keepdims=True)
        if self.mode == "sink_all_live":
            ids = np.broadcast_to(np.array(self.live_ids), (len(p), len(self.live_ids)))
        elif self.mode == "sink_topk":
            live = np.array(self.live_ids)
            ids = live[np.argsort(-p[:, live], axis=1, kind="stable")[:, :self._k_live]]
        else:
            ids = teacher
        scores = np.take_along_axis(p, ids, axis=1)
        if norm:
            scores /= mass
        if not self._mask.all():
            scores[~self._mask[ids]] = 0
            if self.mode == "renorm_survivors":
                total = scores.sum(axis=1, keepdims=True)
                scores = np.divide(scores, total, out=np.zeros_like(scores), where=total > 1e-8)
        return ids, scores

    def forward(self, x: np.ndarray, logits: np.ndarray, *, top_k: int,
                norm_topk_prob: bool) -> RoutedResult:
        """Run the routed branch. Zero-weight routes perform no expert work."""
        x = self._input(x)
        leading = x.shape[:-1]
        logits = _float(logits, "logits", (*leading, self.n_experts))
        ids, scores = self._route(logits.reshape(-1, self.n_experts), top_k, norm_topk_prob)
        flat = x.reshape(-1, self.hidden_size)
        out = np.zeros_like(flat)
        executed = tuple(map(int, np.unique(ids[scores > 0])))
        macs = 0
        with np.errstate(over="raise", invalid="raise", under="ignore"):
            for eid in executed:
                rows, cols = np.nonzero((ids == eid) & (scores > 0))
                out[rows] += scores[rows, cols, None] * self.expert(flat[rows], eid)
                macs += len(rows) * self.expert_macs(eid)
        shape = (*leading, ids.shape[1])
        return RoutedResult(_float(out.reshape(x.shape), "routed output", x.shape),
                            ids.reshape(shape), scores.reshape(shape), macs, executed)

    def shared(self, x: np.ndarray, *, gate, up, down, selector) -> np.ndarray:
        """Optional dense shared branch with explicit, unfused dW_sh correction."""
        x = self._input(x)
        d = self.hidden_size
        if np.ndim(gate) != 2:
            raise ValueError("expected shared gate matrix")
        width = np.shape(gate)[0]
        gate = _float(gate, "shared gate", (width, d))
        up = _float(up, "shared up", (width, d))
        down = _float(down, "shared down", (d, width))
        selector = _float(selector, "shared selector", (1, d))
        if self._delta is not None and self._delta.shape != (width, d):
            raise ValueError("dW_sh incompatible with shared width")
        with np.errstate(over="raise", invalid="raise", under="ignore"):
            act = _swiglu(x @ gate.T, x @ up.T)
            out = act @ down.T
            if self._delta is not None:
                out += act @ self._delta
            out *= np.exp(-np.logaddexp(0.0, -(x @ selector.T)))
        return _float(out, "shared output", x.shape)
