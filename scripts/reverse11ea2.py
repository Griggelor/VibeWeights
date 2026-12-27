"""EA2 blind reports. Ordered contrasts and unrelated word repetitions."""


def probes(a: str, v: str, b: str, c: str) -> tuple[tuple[str, str, str], ...]:
    """Each adjacent pair changes only the repeated property of one participant."""
    if len({a, b, c}) != 3:
        raise ValueError('three distinct people required')
    return (
        (f"With {a} as the captain and {b} as the cook it is the captain whom {c} {v}", c, a),
        (f"With {a} as the captain and {b} as the cook it is the cook whom {c} {v}", c, b),

        (f"{b} is in blue and {c} is in green and the one who {v} {a} is the one in green", c, a),
        (f"{b} is in blue and {c} is in green and the one who {v} {a} is the one in blue", b, a),

        (f"While {c} is at the gate and {a} is at the dock it is {b} whom the one at the dock {v}", a, b),
        (f"While {c} is at the gate and {a} is at the dock it is {b} whom the one at the gate {v}", c, b),

        (f"With {b} as the drummer and {a} as the singer the one who {v} the drummer is {c}", c, b),
        (f"With {b} as the drummer and {a} as the singer the one who {v} the singer is {c}", c, a),

        (f"{c} is the painter and {b} is the poet and the poet is the one {a} {v}", a, b),
        (f"{c} is the painter and {b} is the poet and the painter is the one {a} {v}", a, c),

        (f"{a} is the judge and {c} is the winner and the one who {v} {b} is the judge", a, b),
        (f"{a} is the judge and {c} is the winner and the one who {v} {b} is the winner", c, b),

        (f"With {a} in a coat and {b} in a cape it is {c} whom the one in a coat {v}", a, c),
        (f"With {a} in a coat and {b} in a cape it is {c} whom the one in a cape {v}", b, c),

        (f"{b} is the guide and {c} is the driver and the one who {v} the driver is {a}", a, c),
        (f"{b} is the guide and {c} is the driver and the one who {v} the guide is {a}", a, b),
    )


def incidental(a: str, v: str, b: str, c: str) -> tuple[tuple[str, str, str], ...]:
    """A repeated scene detail supplies no evidence for replacing either name."""
    if len({a, b, c}) != 3:
        raise ValueError('three distinct people required')
    return (
        (f"With {c} by the river it is {b} whom {a} quietly {v} on the river bank", a, b),
        (f"While {a} is in a stone tower the one who {v} {c} by a stone wall is {b}", b, c),
        (f"Under a yellow flag {c} briefly {v} {a} while {b} is by a yellow tent", c, a),
        (f"When {c} is in town {a} is the one whom {b} openly {v} in the town square", b, a),
        (f"By a lake near the village the one who {v} {c} is {a} while {b} is in the village", a, c),
        (f"With {a} near a metal door it is {c} who {v} {b} by a metal wall", c, b),
        (f"While {b} is under a pine tree {a} is the one {c} warmly {v} in a pine grove", c, a),
        (f"At a fair near the park the one {a} suddenly {v} is {c} while {b} is outside the park", a, c),
    )
