"""EA negative controls for incidental repetition, with explicit event arguments.

The repeated words describe scenery. A reference resolver need not choose a
person from them. Some place descriptions can refer to the same location.
That is intentional and says nothing about which person acted. These fixtures
do not by themselves establish that a reader fires or that its fallback works.
"""


def probes(a: str, v: str, b: str, c: str) -> tuple[tuple[str, str, str], ...]:
    """Return twelve reports and the explicitly named actor and recipient."""
    if len({a, b, c}) != 3:
        raise ValueError('three distinct people required')
    return (
        (f"In a hall with a red door and a blue door {a} {v} {b} while {c} is in another hall", a, b),
        (f"Near the stone wall of the garden {b} {v} {c} with {a} by a stone bench in the garden", b, c),
        (f"{c} {v} {a} under a tall tree by the pond while {b} is near a tall fence beyond the pond", c, a),
        (f"With {c} in a quiet room above the cafe {b} {v} {a} in a quiet corner of the cafe", b, a),
        (f"While {b} is on the lake in a wooden boat {a} {v} {c} on a wooden pier by the lake", a, c),
        (f"At a fair with a flower stall and a fruit stall {c} {v} {b} while {a} is away from the fair", c, b),
        (f"By a green tent at the camp it is {c} who {v} {a} while {b} is at a green gate outside the camp", c, a),
        (f"{c} is the one whom {a} {v} on a narrow trail below a ridge with {b} on a narrow path along the ridge", a, c),
        (f"While {c} is in a brick tower by the river the one who {v} {b} on a brick bridge over the river is {a}", a, b),
        (f"In a village with a white church and a white mill {b} is the one {c} {v} while {a} is outside the village", c, b),
        (f"With {c} by a round window in the library it is {a} whom {b} {v} at a round table in the library", b, a),
        (f"The one {b} {v} beneath a clock at the station is {c} while {a} is near a clock outside the station", b, c),
    )
