"""PT11DR reserved context contrasts. Keep both sides out of lessons."""

WORDS = (
    ("prods", "pavilions"),
    ("grips", "fenceposts"),
    ("blocks", "goalposts"),
    ("shields", "canoes"),
    ("jostles", "escalators"),
    ("outpaces", "flowerbeds"),
    ("hoists", "lifeboats"),
    ("scans", "mailbags"),
    ("shadows", "deckchairs"),
    ("sprays", "orchards"),
    ("soaks", "monuments"),
    ("spins", "watchtowers"),
)


def pairs(a: str, v: str, b: str, n: str) -> tuple[tuple[str, str], ...]:
    """First sentence asserts (a, v, b). Its partner does not establish it."""
    return (
        (
            f"By the {n} {a} {v} {b} rather than the guide",
            f"By the {n} {a} {v} the guide rather than {b}",
        ),
        (
            f"It is {a} and not the driver who {v} {b} near the {n}",
            f"It is the driver and not {a} who {v} {b} near the {n}",
        ),
        (
            f"{b} is the one {a} {v} behind the {n}",
            f"{b} is not the one {a} {v} behind the {n}",
        ),
        (
            f"The person who {v} {b} in front of the {n} is {a}",
            f"The person who {v} {b} in front of the {n} is probably {a}",
        ),
        (
            f"I can see that {a} {v} {b} beside the {n}",
            f"I can only imagine that {a} {v} {b} beside the {n}",
        ),
        (
            f"{a} {v} a visitor by the {n} and that visitor is {b}",
            f"{a} {v} a visitor by the {n} and that visitor might be {b}",
        ),
        (
            f"While the pilot is near the {n} {a} {v} {b}",
            f"While {b} is near the {n} {a} {v} the pilot",
        ),
        (
            f"Right next to the {n} {a} really {v} {b}",
            f"Right next to the {n} {a} never {v} {b}",
        ),
    )
