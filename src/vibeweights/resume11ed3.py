"""Bounded restart of ED2 repairs from separately trusted snapshot digests."""
from hashlib import sha256
import json
import re

from .replay11ed2 import Repair


LIMIT = 4096


def _encode(value):
    return json.dumps(value, separators=(',', ':'), sort_keys=True, allow_nan=False).encode()


class Restartable(Repair):
    """The trusted caller owns the original log, offers and expected digest.

    Keep the digest outside the snapshot. Its freshness must be enforced by
    the caller. A digest supplied by the snapshot itself is not a trust root.
    """

    def __init__(self, offers, policy, history, index, corrected, *, margin=.25):
        if (type(offers) is not tuple or not 7 <= len(offers) <= 128
                or any(type(t) is not tuple or len(t) > 256 for t in offers)
                or type(policy) is not str or type(margin) is not float):
            raise ValueError('invalid plan or margin')
        super().__init__(offers, policy, history, index, corrected, margin=margin)
        self._context = sha256(_encode(['vw-ed3-1', offers, policy, list(history.items()),
                                        index, corrected, margin])).hexdigest()

    def snapshot(self):
        """Store only new answers and a replay checkpoint, never future labels."""
        extra = [[i, answer] for i, answer in self._active.items() if i not in self._cache]
        if len(extra) != self.used:
            raise ValueError('cannot checkpoint failed or in-flight queries')
        if self.pending is None and self._head is None:
            raise ValueError('advance to a cache miss or completion first')
        raw = _encode(dict(context=self._context, extra=extra, pending=self.pending,
                           used=self.used, path=self.path))
        if len(raw) > LIMIT:
            raise ValueError('oversized snapshot')
        return raw

    @classmethod
    def restore(cls, raw, expected, offers, policy, history, index, corrected, *, margin=.25):
        """Recompute the saved prefix without access to any teacher."""
        if (type(raw) is not bytes or not 0 < len(raw) <= LIMIT or type(expected) is not str
                or not re.fullmatch('[a-f0-9]{64}', expected)
                or sha256(raw).hexdigest() != expected):
            raise ValueError('unverified snapshot')
        try:
            state = json.loads(raw.decode('ascii'))
        except (ValueError, RecursionError) as exc:
            raise ValueError('invalid snapshot encoding') from exc
        repair = cls(offers, policy, history, index, corrected, margin=margin)
        if (type(state) is not dict or state.get('context') != repair._context
                or type(state.get('extra')) is not list or len(state['extra']) > len(history) - 6
                or any(type(pair) is not list or len(pair) != 2 or type(pair[0]) is not int
                       or type(pair[1]) is not int for pair in state['extra'])):
            raise ValueError('invalid snapshot or changed plan')
        saved = iter(state['extra'])

        def replay(i):
            key, answer = next(saved)
            if key != i:
                raise ValueError('unexpected saved query')
            return answer

        repair.advance(len(state['extra']), replay)
        # Exact re-encoding also rejects duplicated keys, type substitutions,
        # unused replies, invalid counters and mismatched path or pending query.
        if repair.snapshot() != raw:
            raise ValueError('checkpoint replay mismatch')
        return repair
