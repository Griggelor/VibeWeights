"""PT11DU evaluation only. Each report establishes one directed event."""

WORDS = (
    "salutes", "photographs", "interviews", "congratulates",
    "applauds", "reprimands", "compliments", "comforts",
    "commends", "questions", "reassures", "scolds",
)


def triples(a: str, v: str, b: str, c: str) -> tuple[tuple[str, str, str], ...]:
    """Return reports with their actor and direct object, for three distinct names."""
    return (
        (f"While {c} is out of town {a} {v} {b} at noon", a, b),
        (f"{b} {v} {c} in full view of {a}", b, c),
        (f"{a} is the person whom {c} {v} right beside {b}", c, a),
        (f"{b} rather than {c} {v} {a} at the door", b, a),
        (f"It is {c} instead of {b} whom {a} {v} today", a, c),
        (f"With {a} still away it is {b} whom {c} {v}", c, b),
        (f"In a video by {b} it is {c} who {v} {a}", c, a),
        (f"{a} quietly {v} {c} while {b} is asleep", a, c),
        (f"{b} is the only one {a} {v} in the company of {c}", a, b),
        (f"{c} in a seat next to {a} {v} {b}", c, b),
        (f"The person {b} {v} in front of {c} is {a}", b, a),
        (f"Even without {a} nearby it is {c} that {b} {v}", b, c),
    )
