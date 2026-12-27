"""Contrasts in reference. Each adjacent pair changes one cue and one role."""


def lessons(a: str, v: str, b: str, c: str) -> tuple[tuple[str, str, str], ...]:
    """Supply three distinct names and a third-person singular action."""
    if len({a, b, c}) != 3:
        raise ValueError("three distinct names required")

    # Each row specifies the two surface cues and their directed events.
    # Some pairs change the actor and some change the recipient.
    forms = (
        (f"Of {a} and {b} the {{}} {v} {c}", "former", a, c, "latter", b, c),
        (f"Of {a} and {b} {c} {v} the {{}}", "latter", c, b, "former", c, a),
        (f"{a} {v} the {{}} of the two people {b} and {c}", "former", a, b, "latter", a, c),
        (f"It is the {{}} of {a} and {b} who {v} {c}", "latter", b, c, "former", a, c),
        (f"{a} and {b} are here and {c} {v} the {{}}", "former", c, a, "latter", c, b),
        (f"{a} is beside {b} and the {{}} {v} {c}", "latter", b, c, "former", a, c),
        (f"{a} is the one whom the {{}} of {b} and {c} {v}", "former", b, a, "latter", c, a),
        (f"Between {a} and {b} it is the {{}} whom {c} {v}", "latter", c, b, "former", c, a),

        (f"With {a} first and {b} second in line the {{}} person {v} {c}",
         "second", b, c, "first", a, c),
        (f"{a} {v} the {{}} person in a line with {b} first and {c} second",
         "first", a, b, "second", a, c),
        (f"{a} is second and {b} is first in the race and {c} {v} the {{}} runner",
         "second", c, a, "first", c, b),
        (f"{a} is the one whom the {{}} player in the order {b} then {c} {v}",
         "first", b, a, "second", c, a),
        (f"In the order {a} then {b} it is the {{}} person who {v} {c}",
         "first", a, c, "second", b, c),
        (f"Of {a} and {b} it is the {{}} person named whom {c} {v}",
         "second", c, b, "first", c, a),
        (f"The {{}} person in the queue {v} {a} while {b} is second and {c} is first",
         "first", c, a, "second", b, a),
        (f"With {a} in second place and {b} in first place {c} {v} the person in {{}} place",
         "second", c, a, "first", c, b),

        (f"With {a} on the left and {b} on the right the one on the {{}} {v} {c}",
         "left", a, c, "right", b, c),
        (f"{a} {v} the person on the {{}} in a picture with {b} on the right and {c} on the left",
         "right", a, b, "left", a, c),
        (f"{a} is on the right and {b} is on the left while {c} {v} the one on the {{}}",
         "left", c, b, "right", c, a),
        (f"The player on the {{}} {v} {a} with {b} on the left and {c} on the right",
         "right", c, a, "left", b, a),
        (f"With {a} to the right of {b} it is the one on the {{}} who {v} {c}",
         "right", a, c, "left", b, c),
        (f"Of the pair with {a} to the left of {b} {c} {v} the one on the {{}}",
         "left", c, a, "right", c, b),
        (f"{a} is the one whom the person on the {{}} {v} with {b} on the right and {c} on the left",
         "right", b, a, "left", c, a),
        (f"In a photo with {a} on the left and {b} on the right it is the one on the {{}} whom {c} {v}",
         "left", c, a, "right", c, b),
    )
    return tuple((pattern.format(cue), actor, recipient)
                 for pattern, first, x, y, second, u, w in forms
                 for cue, actor, recipient in ((first, x, y), (second, u, w)))
