"""Opt-in, process-local memoization for deterministic research fixtures.

No model calls, social decisions, receipts, or random streams are cached.
Only decorated, seeded fixture generators use this scope. Callers always
receive their own mutable result; the cached copy cannot be modified by them.
The cache is disabled outside an explicit context and bounded by entry count,
not by physical memory. No persistence or change to fixture identities.
"""
from collections import OrderedDict
from contextlib import contextmanager
from contextvars import ContextVar
from copy import deepcopy
from functools import wraps
from inspect import signature

_scope = ContextVar("research_fixture_cache", default=None)


def _freeze(value):
    kind = type(value)
    if kind in (str, int, bool, type(None)):
        return (kind, value)
    if kind in (tuple, list):
        return (kind, tuple(_freeze(v) for v in value))
    if kind in (set, frozenset):
        return (kind, frozenset(_freeze(v) for v in value))
    if kind is dict:
        return (kind, frozenset((_freeze(k), _freeze(v)) for k, v in value.items()))
    raise TypeError("unsupported deterministic fixture argument")


@contextmanager
def fixture_cache(max_entries=64,*,share_nested=False):
    if type(max_entries) is not int or not 1 <= max_entries <= 128:
        raise ValueError("fixture cache entry bound")
    if type(share_nested) is not bool:
        raise ValueError("fixture cache nested sharing flag")
    current=_scope.get()
    # Opt-in outer audit shares one bounded LRU across nested fixture
    # scopes. Default behavior (isolated nested scope) is unchanged.
    if current is not None and current[2]:
        yield
        return
    token = _scope.set((OrderedDict(), max_entries, share_nested))
    try:
        yield
    finally:
        _scope.reset(token)


def memoized_fixture(fn):
    sig = signature(fn)

    @wraps(fn)
    def run(*args, **kwargs):
        scope = _scope.get()
        if scope is None:
            return fn(*args, **kwargs)
        store, limit, _ = scope
        bound = sig.bind(*args, **kwargs)
        bound.apply_defaults()
        key = (fn, _freeze(dict(bound.arguments)))
        if key in store:
            store.move_to_end(key)
            return deepcopy(store[key])
        result = fn(*args, **kwargs)
        store[key] = deepcopy(result)
        if len(store) > limit:
            store.popitem(last=False)
        return result

    return run
