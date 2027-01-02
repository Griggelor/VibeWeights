"""Private, deterministisch erzeugte N64-Serie. A–F entsprechen den Bits.

Die feste Auswahl enthält nur Erzeugerindizes. test_challenge64 prüft die
Auswahl ab Index null gegen die bisherigen Aufgaben, ohne Schülerprognosen.
"""
from functools import partial
from itertools import combinations
from random import Random

__all__ = ["cases"]

# Je Familie eine Aufgabe mit vier, zwei mit fünf und drei mit sechs
# wirksamen Eingängen. Die Buchstaben werden für jede Aufgabe neu gezogen.
_SIZES = (4, 5, 5, 6, 6, 6)
_INDICES = {
    "fracht": (0, 0, 2, 2, 3, 0),
    "ausschuss": (6, 6, 4, 1, 11, 5),
    "vorrang": (17, 0, 24, 3, 4, 2),
    "grenze": (5, 4, 4, 4, 22, 0),
    "impuls": (0, 2, 0, 0, 0, 0),
    "vorlage": (4, 0, 0, 1, 0, 0),
}


def _split():
    # Erster Seed ab 67000 mit 14–18 Einsen je Bit im Pool und je
    # 16 gemeinsamen Wörtern mit beiden früheren Pools.
    words = [f"{i:06b}" for i in range(64)]
    Random(67094).shuffle(words)
    return words[:32], words[32:]


def _spec(family, number, index):
    rng = Random(f"challenge64/{family}/{number}/{index}")
    n = _SIZES[number-1]
    keys = "".join(sorted(rng.sample("ABCDEF", n)))
    if family == "fracht":
        weights = tuple(rng.randint(1, 5) for _ in keys)
        lo = rng.randint(1, sum(weights)//2)
        hi = rng.randint(lo+1, sum(weights)-1)
        return keys, weights, lo, hi
    if family == "vorlage":
        targets = tuple(f"{i:0{n}b}" for i in rng.sample(range(2**n), rng.randint(2, 4)))
        return keys, targets, rng.randint(1, 2)
    if family == "grenze":
        pairs = ["".join(pair) for pair in combinations(keys, 2)]
        edges = tuple(rng.sample(pairs, rng.randint(n-1, len(pairs))))
        return edges, rng.randint(1, len(edges)-1)
    groups = ["".join(group) for size in (2, 3) for group in combinations(keys, size)]
    panels = tuple(rng.sample(groups, rng.randint(3, 6)))
    if family == "ausschuss":
        return panels, rng.randint(1, len(panels))
    if family == "vorrang":
        return panels, tuple(rng.randrange(2) for _ in panels)
    if family == "impuls":
        return (panels,)
    raise ValueError(family)


def _rule(family, spec):
    if family == "fracht":
        keys, weights, lo, hi = spec
        return (f"Die Frachtstücke {keys} wiegen der Reihe nach {weights}. Gesamtgewicht von {lo} bis {hi} einschließlich.",
                lambda on: lo <= sum(w for k, w in zip(keys, weights) if k in on) <= hi)
    if family == "vorlage":
        keys, targets, radius = spec
        limit = "einer Stelle" if radius == 1 else "zwei Stellen"
        return (f"{keys} weicht von mindestens einer Vorlage {', '.join(targets)} an höchstens {limit} ab.",
                lambda on: any(sum((k in on) != (bit == '1') for k, bit in zip(keys, t)) <= radius
                               for t in targets))
    if family == "grenze":
        edges, threshold = spec
        return (f"Unter {', '.join(edges)} verbinden mindestens {threshold} Kanten verschiedenfarbige Felder.",
                lambda on: sum((a in on) != (b in on) for a, b in edges) >= threshold)
    groups = spec[0]
    names = ", ".join(groups)
    if family == "ausschuss":
        count = spec[1]
        return (f"In mindestens {count} der Gruppen {names} stimmt eine strikte Mehrheit zu.",
                lambda on: sum(2 * len(on.intersection(g)) > len(g) for g in groups) >= count)
    if family == "vorrang":
        votes = spec[1]
        labels = ", ".join(f"{g} → {v}" for g, v in zip(groups, votes))
        return (f"Die erste vollständig besetzte Gruppe entscheidet. Reihenfolge {labels}. Sonst 0.",
                lambda on: next((v for g, v in zip(groups, votes) if on.issuperset(g)), 0))
    if family == "impuls":
        return (f"Eine ungerade Anzahl der Gruppen {names} ist vollständig aktiv.",
                lambda on: sum(on.issuperset(g) for g in groups) % 2)
    raise ValueError(family)


def _truth(rule, x):
    if not isinstance(x, str) or len(x) != 6 or set(x) - {"0", "1"}:
        raise ValueError("Sechs Binärstellen erwartet")
    return int(rule({k for k, v in zip("ABCDEF", x) if v == "1"}))


def cases():
    pool, exam = _split()
    result = []
    for family, indices in _INDICES.items():
        for number, index in enumerate(indices, 1):
            desc, rule = _rule(family, _spec(family, number, index))
            result.append((f"{family}{number}", family, desc, pool.copy(), exam.copy(), partial(_truth, rule)))
    return result
