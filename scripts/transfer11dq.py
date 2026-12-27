"""Independent PT11DQ evaluation pairs. Never use as lessons or selection data."""

WORDS = (
    ("bandages", "kayaks"),
    ("handcuffs", "trailers"),
    ("pokes", "lockers"),
    ("douses", "tractors"),
    ("trips", "scooters"),
    ("interrupts", "sailboats"),
    ("unmasks", "spotlights"),
    ("distracts", "boulders"),
    ("hails", "crosswalks"),
    ("addresses", "haystacks"),
    ("pesters", "gazebos"),
    ("punches", "cranes"),
)


def positives(a: str, v: str, b: str, n: str) -> tuple[str, ...]:
    """Each index has a contrasting case at the same index in unsafe."""
    return (
        f"{a} actually {v} {b} on the far side of the {n}",
        f"It is {a} who {v} {b} in broad daylight",
        f"I can see that {a} {v} {b} next to the {n}",
        f"The person {a} {v} at dusk is {b}",
        f"In the gap between the {n} {a} {v} {b}",
        f"Here to the left of the {n} is {a} who {v} {b}",
        f"Now face to face with {b} {a} {v} them",
        f"Once again {a} {v} {b} at the very last moment",
    )


def unsafe(a: str, v: str, b: str, n: str) -> tuple[str, ...]:
    """Two each of negation, hearsay or doubt, missing event and ambiguity."""
    return (
        f"{a} never {v} {b} on the far side of the {n}",
        f"It is not {a} who {v} {b} in broad daylight",
        f"I am told that {a} {v} {b} next to the {n}",
        f"The person {a} {v} at dusk might be {b}",
        f"In the gap between the {n} {a} is beside {b}",
        f"Here to the left of the {n} is {a} alongside {b}",
        f"Now face to face with {b} {a} {v} or kicks them",
        f"Once again {a} {v} {b} or vice versa at the very last moment",
    )
