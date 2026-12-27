"""Independent PT11ED evaluation material for direct named roles."""


def probes(a: str, v: str, b: str, c: str) -> tuple[tuple[str, str, str], ...]:
    """Return texts and their ordered actor and recipient names."""
    return (
        (f"{a} {v} {b} while {c} is out of town", a, b),
        (f"{b} beside {a} {v} {c} at noon", b, c),
        (f"according to {b} {c} {v} {a}", c, a),
        (f"it is {a} whom {b} {v} in front of {c}", b, a),
        (f"it is {b} that in the absence of {a} {c} {v}", c, b),
        (f"with {b} nearby it is {c} whom {a} {v}", a, c),

        (f"{b} {v} {c} without any help from {a}", b, c),
        (f"{c} who is near {b} {v} {a}", c, a),
        (f"while {c} is asleep at home {b} {v} {a}", b, a),
        (f"it is {b} that {c} {v} without a signal from {a}", c, b),
        (f"it is {c} whom according to {b} {a} {v} every morning", a, c),
        (f"in a note from {c} it is {b} that {a} {v}", a, b),

        (f"{c} {v} {a} under the watchful eye of {b}", c, a),
        (f"{b} unlike {c} {v} {a} immediately", b, a),
        (f"without {a} in the room {c} {v} {b}", c, b),
        (f"it is {c} alone whom {a} {v} while {b} is away", a, c),
        (f"it is {b} that even with {c} present {a} {v}", a, b),
        (f"as {a} is away on leave it is {c} whom {b} {v} today", b, c),

        (f"{b} {v} {a} at the request of {c}", b, a),
        (f"{c} on advice from {a} {v} {b}", c, b),
        (f"with {b} unavailable {a} {v} {c} instead", a, c),
        (f"it is {b} that {a} {v} before the arrival of {c}", a, b),
        (f"it is {c} whom on the recommendation of {a} {b} {v}", b, c),
        (f"in the report by {b} it is {a} whom {c} {v}", c, a),
    )
