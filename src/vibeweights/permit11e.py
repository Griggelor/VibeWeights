"""PT11E5 paired releases for two exact, finite offers.

The host supplies the current trusted context and retains the receipt separately.
Agreement on checked positions is no guarantee about the remaining labels.
"""
from .school10 import digest, require

VERSION = "pt11e5-permit-v1"
OWNERS = ("a", "b")


def _entries(rows, size):
    require(type(rows) is list and len(rows) == size, "incomplete offer or checks")
    for row in rows:
        require(type(row) in (tuple, list) and len(row) == 2, "malformed entry")
        key, label = row
        require(label is None or (type(label) is int and label in (0, 1)), "invalid label")
        yield key, label


def _decision(context, offers, checked):
    require(type(context) is str and context.strip(), "missing classroom context")
    require(all(type(table) is dict and set(table) == set(OWNERS)
                for table in (offers, checked)), "two recipients required")
    seen, remainder = set(), {}
    granted = True
    for owner in OWNERS:
        rows = []
        for x, y in _entries(offers[owner], 64):
            require(type(x) is tuple and len(x) == 4 and
                    all(type(v) in (float, int) and -1 <= v <= 1 for v in x)
                    and x[3] == 1, "invalid signal")
            require(x not in seen, "duplicate signal")
            seen.add(x)
            rows.append((x, y))
            if y is None:
                granted = False
        # Positions refer to separate lists. Only the signal itself is global.
        used = set()
        for index, label in _entries(checked[owner], 40):
            require(type(index) is int and 0 <= index < 64 and index not in used,
                    "invalid or repeated inspection")
            used.add(index)
            if label is None or label != rows[index][1]:
                granted = False
        remainder[owner] = [row for i, row in enumerate(rows) if i not in used]
    stamp = digest([VERSION, context, offers, checked, granted])
    return stamp, remainder if granted else None


def authorize(context, offers, checked):
    """Issue a receipt for either outcome, including a withdrawal or disagreement."""
    return _decision(context, offers, checked)[0]


def release(context, offers, checked, receipt):
    """Revalidate both full lists and the ordered inspections before any release."""
    expected, remainder = _decision(context, offers, checked)
    require(type(receipt) is str and receipt == expected, "stale or damaged offer receipt")
    return remainder
