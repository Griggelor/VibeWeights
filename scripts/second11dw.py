"""PT11DW evaluation only. Second accounts in the original DU report order."""


def triples(a: str, v: str, b: str, c: str) -> tuple[tuple[str, str, str], ...]:
    """Describe each event from a different perspective, preserving its direction."""
    return (
        (f"At midday with {c} away it is {b} whom {a} {v}", a, b),
        (f"In plain sight of {a} it is {b} who {v} {c}", b, c),
        (f"{c} {v} {a} only a step from {b}", c, a),
        (f"At the entrance the one who {v} {a} is {b} rather than {c}", b, a),
        (f"Today {a} {v} {c} rather than {b}", a, c),
        (f"The one who {v} {b} before the return of {a} is {c}", c, b),
        (f"{a} is the one {c} {v} on film recorded by {b}", c, a),
        (f"It is {c} whom {a} quietly {v} with {b} fast asleep", a, c),
        (f"In the presence of {c} it is only {b} whom {a} {v}", a, b),
        (f"{b} is the one whom {c} {v} from a seat beside {a}", c, b),
        (f"Right there in view of {c} it is {a} whom {b} {v}", b, a),
        (f"The one {b} {v} far from {a} is {c}", b, c),
    )
