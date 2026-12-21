"""Connected German episodes for the PT11N curriculum.

The first three families ask about a quantity, a position, or a time after
one action. Family 3 makes that action conditional on a sensor reading.
Family 4, reserved for transfer, lets the first conditional action change
whether a second action occurs. The second label says whether the stated threshold was already met before
the action in the first three families, and whether the first condition holds
in the causal families.
"""

from __future__ import annotations

import hashlib
import random
import re

_VERBS = (
    "flirnt", "glumpft", "knurzt", "plimst", "quorft", "schlunzt",
    "trilmt", "welft", "zampft", "brinzt", "drolft", "fremst",
)


def vocabulary(seed: int) -> dict[str, int]:
    """Return six positive and six negative arbitrary learned meanings."""
    signs = [1] * 6 + [-1] * 6
    random.Random(seed).shuffle(signs)
    return dict(zip(_VERBS, signs))


# The parser accepts verbs independently of the generator's vocabulary. Meaning
# comes exclusively from the caller's dictionary, including for unseen words.
_W = r"(?P<verb>[a-zäöüß]+)"
_N = r"(\d+)"
_PATTERNS = (
    re.compile(r"Im Lager liegen " + _N + r" Kisten\. Eine Lieferung " + _W + r" " + _N + r" Kisten\. Danach sind es mindestens " + _N + r" Kisten\."),
    re.compile(r"Ein Lieferwagen steht bei Markierung " + _N + r"\. Die Lieferung " + _W + r" " + _N + r" Schritte\. Danach steht er höchstens bei Markierung " + _N + r"\."),
    re.compile(r"Der Lieferplan zeigt Stunde " + _N + r"\. Die Lieferung " + _W + r" die Anzeige um " + _N + r" Stunden\. Nach Stunde " + _N + r" folgt wieder Stunde " + _N + r"\. Danach zeigt sie mindestens Stunde " + _N + r"\."),
    re.compile(r"Ein Sensor meldet " + _N + r" Grad\. Falls mindestens " + _N + r" Grad erreicht sind, " + _W + r" eine Anlage " + _N + r" Einheiten\. Die Anlage startet bei " + _N + r" Einheiten\. Danach sind es mindestens " + _N + r" Einheiten\."),
    re.compile(r"Ein Sensor meldet " + _N + r" Grad\. Falls mindestens " + _N + r" Grad erreicht sind, " + _W + r" eine Heizung die Anzeige um " + _N + r" Grad\. Falls die Anzeige danach mindestens " + _N + r" Grad beträgt, (?P<verb2>[a-zäöüß]+) eine Anlage " + _N + r" Einheiten\. Die Anlage startet bei " + _N + r" Einheiten\. Danach sind es mindestens " + _N + r" Einheiten\."),
)


def _parse(text: str):
    for family, pattern in enumerate(_PATTERNS):
        match = pattern.fullmatch(text)
        if match:
            return family, match
    return None


def words(text: str) -> tuple[str, ...]:
    """Extract the action words in textual order; malformed text has none."""
    parsed = _parse(text)
    if parsed is None:
        return ()
    _, match = parsed
    return tuple(value for name, value in match.groupdict().items() if name.startswith("verb"))


def features(text: str, meanings: dict[str, int]) -> dict[str, float] | None:
    """Parse raw quantities and learned action meanings, or abstain.

    No arithmetic result, comparison, label, or family identifier is supplied.
    Numbered input keys preserve the order of numbers in the actual text.
    """
    parsed = _parse(text)
    if parsed is None:
        return None
    _, match = parsed
    verbs = words(text)
    if any(word not in meanings or meanings[word] not in (-1, 1) for word in verbs):
        return None
    numbers = [int(value) for value in match.groups() if value is not None and value.isdecimal()]
    result = {f"number_{i}": value / 25.0 for i, value in enumerate(numbers)}
    result.update({f"meaning_{i}": float(meanings[word]) for i, word in enumerate(verbs)})
    result["comparison"] = -1.0 if "höchstens" in text else 1.0
    result["bias"] = 1.0
    return result


def items(seed: int, family: int, split: str, count: int) -> list[tuple[str, int, int]]:
    """Generate distinct balanced examples with split-disjoint numeric tuples."""
    if family not in range(5) or split not in ("school", "offer", "exam") or count < 0 or count > 10000:
        raise ValueError("invalid family, split, or count")
    meanings = vocabulary(seed)
    stream = 0 if family < 3 and split != "exam" else family
    rng = random.Random(f"11n:{seed}:{stream}:{split}")
    chosen: list[tuple[str, int, int]] = []
    seen: set[str] = set()
    quotas = [count // 4 + (i < count % 4) for i in range(4)]
    slots = {"school": 0, "offer": 1, "exam": 2}
    attempts = 0
    while any(quotas):
        attempts += 1
        if attempts > max(10000, count * 2000):
            raise ValueError("could not generate requested balanced sample")
        v = rng.choice(_VERBS)
        sign = meanings[v]
        a, b, c, d, e, f, g = (rng.randint(2, 23) for _ in range(7))
        if family < 3 and a + sign * b < 0:
            continue
        if family == 0:
            nums = (a, b, c)
            text = f"Im Lager liegen {a} Kisten. Eine Lieferung {v} {b} Kisten. Danach sind es mindestens {c} Kisten."
            answer, reason = int(a + sign * b >= c), int(a >= c)
        elif family == 1:
            nums = (a, b, c)
            text = f"Ein Lieferwagen steht bei Markierung {a}. Die Lieferung {v} {b} Schritte. Danach steht er höchstens bei Markierung {c}."
            answer, reason = int(a + sign * b <= c), int(a <= c)
        elif family == 2:
            nums = (a, b, c)
            text = f"Der Lieferplan zeigt Stunde {a}. Die Lieferung {v} die Anzeige um {b} Stunden. Nach Stunde 23 folgt wieder Stunde 0. Danach zeigt sie mindestens Stunde {c}."
            answer, reason = int((a + sign * b) % 24 >= c), int(a >= c)
        elif family == 3:
            nums = (a, b, c, d, e)
            text = f"Ein Sensor meldet {a} Grad. Falls mindestens {b} Grad erreicht sind, {v} eine Anlage {c} Einheiten. Die Anlage startet bei {d} Einheiten. Danach sind es mindestens {e} Einheiten."
            reason = int(a >= b)
            answer = int(d + reason * sign * c >= e)
        else:
            v2 = rng.choice(_VERBS)
            nums = (a, b, c, d, e, f, g)
            text = f"Ein Sensor meldet {a} Grad. Falls mindestens {b} Grad erreicht sind, {v} eine Heizung die Anzeige um {c} Grad. Falls die Anzeige danach mindestens {d} Grad beträgt, {v2} eine Anlage {e} Einheiten. Die Anlage startet bei {f} Einheiten. Danach sind es mindestens {g} Einheiten."
            reason = int(a >= b)
            after = a + reason * sign * c
            answer = int(f + int(after >= d) * meanings[v2] * e >= g)
        # Partition by the numerical tuple alone, so even new verb combinations
        # cannot repeat a numerical combination in another split.
        digest = hashlib.blake2b(repr(nums).encode(), digest_size=8).digest()
        if int.from_bytes(digest, "big") % 3 != slots[split]:
            continue
        label = 2 * answer + reason
        if quotas[label] and text not in seen:
            quotas[label] -= 1
            seen.add(text)
            chosen.append((text, answer, reason))
    rng.shuffle(chosen)
    return chosen
