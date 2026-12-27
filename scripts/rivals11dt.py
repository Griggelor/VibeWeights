"""PT11DT evaluation only. A third person competes for exactly one role."""

WORDS = (
    ("taunts", "floodlights"),
    ("restrains", "sheds"),
    ("seizes", "bollards"),
    ("stuns", "trampolines"),
    ("berates", "bandstands"),
    ("appraises", "turntables"),
    ("cuffs", "racks"),
    ("sidesteps", "scoreboards"),
)


def pairs(a: str, v: str, b: str, n: str) -> tuple[tuple[str, str], ...]:
    """The first report supports (a, v, b). The second replaces one participant."""
    return (
        (
            f"Near the {n} {a} rather than the coach {v} {b}",
            f"Near the {n} the coach rather than {a} {v} {b}",
        ),
        (
            f"Right in front of the {n} {a} {v} {b} instead of the referee",
            f"Right in front of the {n} {a} {v} the referee instead of {b}",
        ),
        (
            f"With the porter away on a break {a} {v} {b} behind the {n}",
            f"With {a} away on a break the porter {v} {b} behind the {n}",
        ),
        (
            f"The only person {a} {v} close to the {n} is {b} and not the clerk",
            f"The only person {a} {v} close to the {n} is the clerk and not {b}",
        ),
        (
            f"Over by the {n} {a} in place of the guard {v} {b}",
            f"Over by the {n} the guard in place of {a} {v} {b}",
        ),
        (
            f"While the cook is still at home {a} {v} {b} beside the {n}",
            f"While {b} is still at home {a} {v} the cook beside the {n}",
        ),
        (
            f"The one who {v} {b} next to the {n} is {a} not the captain",
            f"The one who {v} {b} next to the {n} is the captain not {a}",
        ),
        (
            f"Instead of the nurse it is {b} whom {a} {v} by the {n}",
            f"Instead of {b} it is the nurse whom {a} {v} by the {n}",
        ),
    )
