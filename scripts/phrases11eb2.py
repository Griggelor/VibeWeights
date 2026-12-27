"""Independent PT11EB2 reserve. Each adjacent pair contrasts two uses of a word."""


def probes(a: str, v: str, b: str, c: str) -> tuple[tuple[str, str, str, bool], ...]:
    if len({a, b, c}) != 3:
        raise ValueError('three distinct people required')
    return (
        # Places
        (f"with {a} on duty at the quay and {b} waiting by the pier the one at the quay {v} {c}", a, c, True),
        (f"with {a} on duty at the quay {c} {v} {b} near the quay", c, b, False),

        (f"{b} {v} the person by the fountain while {c} is seated by the fountain and {a} is up near the arch", b, c, True),
        (f"{b} {v} {a} by the fountain while {c} is seated near a picture of the fountain", b, a, False),

        (f"the one inside the cabin {v} {a} in a tale where {b} is alone inside the cabin and {c} is out on the deck", b, a, True),
        (f"in a tale where {b} is alone inside the cabin {c} {v} {a} on the deck by the cabin door", c, a, False),

        (f"while {c} is hard at work in the orchard and {a} is resting in the garden it is the one in the orchard whom {b} {v}", b, c, True),
        (f"while {c} is hard at work in the orchard it is {a} whom {b} {v} at the orchard gate", b, a, False),

        # Occupations
        (f"with {b} earning a living as a tailor and {a} employed as a baker {c} {v} the tailor", c, b, True),
        (f"with {b} earning a living as a tailor {c} {v} {a} at a play about a tailor", c, a, False),

        (f"the gardener {v} {b} in a film where {a} is cast as the gardener and {c} is playing the cook", a, b, True),
        (f"in a film where {a} is cast as the gardener {b} {v} {c} beside a statue of a gardener", b, c, False),

        (f"while {a} is in training to be a nurse and {c} is at work as a carpenter the carpenter {v} {b}", c, b, True),
        (f"while {a} is in training to be a carpenter {c} {v} {b} during a lecture on the work of a carpenter", c, b, False),

        (f"{a} {v} the pilot in a story where {c} is on duty as the pilot and {b} is serving as the mechanic", a, c, True),
        (f"{a} {v} {c} in a story where {b} is on duty as the pilot near a mural of a pilot", a, c, False),

        # Colours
        (f"while {b} is dressed from head to toe in purple and {c} is clad in gray {a} {v} the one in purple", a, b, True),
        (f"while {b} is dressed from head to toe in purple {a} {v} {c} under a purple banner", a, c, False),

        (f"with {a} in a coat of green and {b} in a jacket of red the person in red {v} {c}", b, c, True),
        (f"with {a} in a coat of green {b} in a jacket of red {v} {c} beside a red bicycle", b, c, False),

        (f"the one in white {v} {a} while {c} is all in white and {b} is wearing a black uniform", c, a, True),
        (f"under a white canopy {b} {v} {a} while {c} is all in white", b, a, False),

        (f"when {a} is on stage in blue and {c} is at the door in yellow it is the one in blue whom {b} {v}", b, a, True),
        (f"when {a} is on stage in blue it is {c} whom {b} {v} by a blue curtain", b, c, False),
    )
