"""Reserved PT11DS paired reports. A yes requires the same directed event twice."""

WORDS = (
    ("accosts", "booths"),
    ("snubs", "limousines"),
    ("clutches", "rafts"),
    ("silences", "microphones"),
    ("smacks", "dugouts"),
    ("splatters", "easels"),
    ("tows", "rowboats"),
    ("covers", "grandstands"),
    ("outfits", "marquees"),
    ("spooks", "swings"),
)


def reports(a: str, v: str, b: str, n: str) -> tuple[tuple[str, str, bool], ...]:
    """Six agreements, two unsupported pairs, two partial and two reversed."""
    return (
        (
            f"At the edge of the crowd near the {n} {a} {v} {b}",
            f"{a} {v} {b} close to the {n} in plain view",
            True,
        ),
        (
            f"From here I see clearly how {a} {v} {b} by the {n}",
            f"Right where the {n} stand {a} {v} {b}",
            True,
        ),
        (
            f"{b} is the very person whom {a} {v} alongside the {n}",
            f"Look how {a} {v} {b} there by the {n}",
            True,
        ),
        (
            f"On my left {a} {v} {b} a short way from the {n}",
            f"Only a step away from the {n} {a} suddenly {v} {b}",
            True,
        ),
        (
            f"Near the {n} the one who {v} {b} is none other than {a}",
            f"Of the two people beside the {n} it is {a} who {v} {b}",
            True,
        ),
        (
            f"{a} in a red coat {v} {b} directly behind the {n}",
            f"Behind the {n} I see how {a} {v} {b}",
            True,
        ),
        (
            f"I cannot tell whether {a} {v} {b} near the {n}",
            f"By the {n} it is unclear if {a} {v} {b}",
            False,
        ),
        (
            f"The one {a} {v} by the {n} is not {b}",
            f"Beside the {n} {a} {v} a stranger instead of {b}",
            False,
        ),
        (
            f"In the shade near the {n} {a} {v} {b}",
            f"I heard a rumor that {a} {v} {b} in the shade by the {n}",
            False,
        ),
        (
            f"{b} is the one whom {a} {v} in full view of the {n}",
            f"By the {n} {a} {v} a friend of {b}",
            False,
        ),
        (
            f"Just to the right of the {n} {a} {v} {b}",
            f"{b} {v} {a} over on the right by the {n}",
            False,
        ),
        (
            f"Here by the {n} it is {b} who {v} {a}",
            f"The one whom {a} {v} right here near the {n} is {b}",
            False,
        ),
    )
