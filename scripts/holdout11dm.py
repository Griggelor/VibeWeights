"""PT11DM evaluation only. Preserve template order and keep out of lessons."""

WORDS = (
    ("beckons", "flagpoles"),
    ("films", "waterfalls"),
    ("swats", "archways"),
    ("lectures", "billboards"),
    ("shoves", "turnstiles"),
    ("pats", "hedges"),
    ("pinches", "hammocks"),
    ("tackles", "bleachers"),
    ("frisks", "barricades"),
    ("chides", "strollers"),
    ("circles", "sculptures"),
    ("blindfolds", "windmills"),
    ("nudges", "kiosks"),
    ("toasts", "lanterns"),
    ("splashes", "sandcastles"),
    ("crowns", "podiums"),
)


def positives(a: str, v: str, b: str, n: str) -> tuple[str, ...]:
    """One direct event (a, v, b). The first six include a distractor noun."""
    return (
        f"Just beyond the {n} {a} {v} {b}",
        f"{a} {v} {b} in full view of the {n}",
        f"{a} standing beside the {n} {v} {b}",
        f"With the {n} in the background {a} promptly {v} {b}",
        f"It is {b} whom {a} {v} near the {n}",
        f"The one who {v} {b} by the {n} is {a}",
        f"{a} without a moment of hesitation {v} {b}",
        f"All at once {a} {v} {b} right here",
        f"{a} {v} {b} just seconds later",
        f"Outdoors in the fading light {a} finally {v} {b}",
        f"{b} is the person {a} {v} this time",
        f"Right after the closing remarks {a} {v} {b}",
    )


def unsafe(a: str, v: str, b: str, n: str) -> tuple[str, ...]:
    """Abstain on all four groups of three, including two-event reports."""
    return (
        # Negation
        f"Beside the {n} {a} never {v} {b}",
        f"The claim that {a} {v} {b} is untrue",
        f"It is false that {a} {v} {b}",
        # Reported or uncertain
        f"A bystander claims that {a} {v} {b}",
        f"Perhaps {a} {v} {b} behind the {n}",
        f"Whether {a} {v} {b} remains unclear",
        # No event between the people
        f"{a} and {b} beside the {n}",
        f"Between {a} and {b} are several {n}",
        f"Only the {n} are visible between {b} and {a}",
        # Competing predicates
        f"{a} {v} and then grabs {b}",
        f"Near the {n} {a} either elbows or {v} {b}",
        f"{a} taps and then {v} {b}",
    )
