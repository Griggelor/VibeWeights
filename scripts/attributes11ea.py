"""Contrasts that require binding explicit attributes to people."""


def probes(a: str, v: str, b: str, c: str) -> tuple[tuple[str, str, str], ...]:
    """Return twelve paired reports with named actors and recipients."""
    if len({a, b, c}) != 3:
        raise ValueError("three distinct names required")
    return (
        (f"With {a} as the tailor and {b} as the dentist {c} {v} the tailor", c, a),
        (f"With {a} as the tailor and {b} as the dentist {c} {v} the dentist", c, b),

        (f"{b} is the poet and {c} is the farmer and the farmer {v} {a}", c, a),
        (f"{b} is the poet and {c} is the farmer and the poet {v} {a}", b, a),

        (f"{a} {v} the diver in a story where {c} is the diver and {b} is the painter", a, c),
        (f"{a} {v} the painter in a story where {c} is the diver and {b} is the painter", a, b),

        (f"The violinist {v} {b} in a scene where {a} is the singer and {c} is the violinist", c, b),
        (f"The singer {v} {b} in a scene where {a} is the singer and {c} is the violinist", a, b),

        (f"In a photo {c} is in green and {a} is in blue and {b} {v} the one in blue", b, a),
        (f"In a photo {c} is in green and {a} is in blue and {b} {v} the one in green", b, c),

        (f"With {b} in a red coat and {a} in a black coat the one in the red coat {v} {c}", b, c),
        (f"With {b} in a red coat and {a} in a black coat the one in the black coat {v} {c}", a, c),

        (f"{c} is the person whom the sailor {v} in a play where {b} is the miner and {a} is the sailor", a, c),
        (f"{c} is the person whom the miner {v} in a play where {b} is the miner and {a} is the sailor", b, c),

        (f"In a film where {a} is the judge and {c} is the doctor it is the judge whom {b} {v}", b, a),
        (f"In a film where {a} is the judge and {c} is the doctor it is the doctor whom {b} {v}", b, c),

        (f"The one in white {v} {a} while {c} is in white and {b} is in yellow", c, a),
        (f"The one in yellow {v} {a} while {c} is in white and {b} is in yellow", b, a),

        (f"{b} {v} the one in the wool hat while {a} is in a silk hat and {c} is in a wool hat", b, c),
        (f"{b} {v} the one in the silk hat while {a} is in a silk hat and {c} is in a wool hat", b, a),

        # Both endpoints depend on their assigned professions.
        (f"In a tale by {c} where {a} is the florist and {b} is the barber the florist {v} the barber", a, b),
        (f"In a tale by {c} where {a} is the florist and {b} is the barber the barber {v} the florist", b, a),

        (f"The dancer {v} the sculptor in a picture by {a} where {b} is the sculptor and {c} is the dancer", c, b),
        (f"The sculptor {v} the dancer in a picture by {a} where {b} is the sculptor and {c} is the dancer", b, c),
    )
