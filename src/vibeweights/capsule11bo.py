"""Lossless transfer of one BN acoustic readout and its deployment gate."""
from hashlib import sha256

from .population11bn import HEAD_BYTES, ROOT_BYTES, Population

MAGIC = b"VWH1"
SIZE = 4 + 32 + HEAD_BYTES + 32


def export_head(population: Population, key: str) -> bytes:
    """Bind the head to the canonical full base, including its readout."""
    try:
        index = population.keys.index(key)
    except ValueError as exc:
        raise ValueError("unknown specialist") from exc
    record = population.encode()
    base_end = 4 + ROOT_BYTES
    start = base_end + index * HEAD_BYTES
    payload = record[start:start + HEAD_BYTES]
    root = record[4:base_end]
    if sha256(root + payload).hexdigest() != key:
        raise ValueError("inconsistent specialist")
    body = MAGIC + sha256(root).digest() + payload
    return body + sha256(body).digest()


def import_head(receiver: Population, capsule: bytes) -> tuple[Population, str]:
    """Return a separate population. The original is never mutated."""
    if (type(capsule) is not bytes or len(capsule) != SIZE or
            capsule[:4] != MAGIC or sha256(capsule[:-32]).digest() != capsule[-32:]):
        raise ValueError("invalid capsule")
    record = receiver.encode()
    if sha256(record[4:4 + ROOT_BYTES]).digest() != capsule[4:36]:
        raise ValueError("different base")
    copy = Population.decode(record)
    # Reuse the VWP2 decoder's membership, shape and finiteness checks.
    key = copy._insert(capsule[36:-32])
    return copy, key
