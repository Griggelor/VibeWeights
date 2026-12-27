"""Optional expansion of host-declared dependency graphs for DN and EE."""
from graphlib import TopologicalSorter

from .corroborate11dn import _name


def ancestry(parents: dict[str, tuple[str, ...]], sources: tuple[str, ...]) -> dict:
    """Return canonical inclusive ancestor sets. Every leaf needs a declaration.

    A valid graph can still omit real dependencies. The host must provide a
    single identity namespace, truthful edges and the current snapshot.
    """
    if (type(parents) is not dict or not 1 <= len(parents) <= 4096
            or type(sources) is not tuple or not 1 <= len(sources) <= len(parents)):
        raise ValueError('invalid dependency inventory')
    if len(set(map(_name, sources))) != len(sources) or not set(sources) <= parents.keys():
        raise ValueError('duplicate or unknown source')
    edges = 0
    for node, links in parents.items():
        _name(node)
        if type(links) is not tuple or len(links) > len(parents):
            raise ValueError('expected parent tuple')
        edges += len(links)
        if (edges > 65536 or len(set(map(_name, links))) != len(links)
                or not set(links) <= parents.keys()):
            raise ValueError('duplicate, missing or excessive dependencies')

    ancestors = {}
    total = 0
    for node in TopologicalSorter(parents).static_order():
        lineage = {node}
        for parent in parents[node]:
            lineage.update(ancestors[parent])
        total += len(lineage)
        if total > 65536:
            raise ValueError('excessive ancestry')
        ancestors[node] = lineage
    return {name: tuple(sorted(ancestors[name])) for name in sources}
