"""Independent wording for twelve contrasts in three-person reports."""


def probes(a: str, v: str, b: str, c: str) -> tuple[tuple[str, str, str], ...]:
    """Return adjacent contrasts with the intended actor and direct object."""
    if len({a, b, c}) != 3:
        raise ValueError("three distinct names required")
    return (
        (f"In a scene with {a} and {b} the former {v} {c} at noon", a, c),
        (f"In a scene with {a} and {b} the latter {v} {c} at noon", b, c),
        (f"{c} is the person whom the latter of the pair {b} and {a} {v}", a, c),
        (f"{c} is the person whom the former of the pair {b} and {a} {v}", b, c),
        (f"The choice is between {b} and {a} and {c} {v} the former today", c, b),
        (f"The choice is between {b} and {a} and {c} {v} the latter today", c, a),
        (f"At noon {c} {v} the latter of the pair {a} and {b}", c, b),
        (f"At noon {c} {v} the former of the pair {a} and {b}", c, a),

        (f"On a list with {b} first and {a} second the first person is the one {c} {v}", c, b),
        (f"On a list with {b} first and {a} second the second person is the one {c} {v}", c, a),
        (f"The second in line {v} {c} at a gate where {a} is second and {b} is first", a, c),
        (f"The first in line {v} {c} at a gate where {a} is second and {b} is first", b, c),
        (f"{c} {v} the runner in second place in a race where {b} is second and {a} is first", c, b),
        (f"{c} {v} the runner in first place in a race where {b} is second and {a} is first", c, a),
        (f"At the gate {a} is first in line and {b} is second and the first in line {v} {c}", a, c),
        (f"At the gate {a} is first in line and {b} is second and the second in line {v} {c}", b, c),

        (f"The one on the right {v} {c} in a scene where {a} is on the right and {b} on the left", a, c),
        (f"The one on the left {v} {c} in a scene where {a} is on the right and {b} on the left", b, c),
        (f"{c} {v} the player on the right at a table where {b} is on the right and {a} on the left", c, b),
        (f"{c} {v} the player on the left at a table where {b} is on the right and {a} on the left", c, a),
        (f"In the drawing {a} is on the left and {b} on the right and the person on the left {v} {c}", a, c),
        (f"In the drawing {a} is on the left and {b} on the right and the person on the right {v} {c}", b, c),
        (f"On stage {b} is on the left and {a} on the right and {c} {v} the actor on the left", c, b),
        (f"On stage {b} is on the left and {a} on the right and {c} {v} the actor on the right", c, a),
    )