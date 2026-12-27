"""PT11EB held-out contrasts. Keep separate from instruction and fitting."""


def probes(a: str, v: str, b: str, c: str) -> tuple[tuple[str, str, str, bool], ...]:
    """Return adjacent reference and incidental readings for three distinct names."""
    return (
        (f"while {a} is at the pier and {b} is near the tower the person at the pier {v} {c}", a, c, True),
        (f"while {a} is at the pier near the tower {b} {v} {c} under the pier", b, c, False),

        (f"with {c} by the gate and {a} inside the barn {b} {v} the one inside the barn", b, a, True),
        (f"with {a} by the gate {b} {v} {c} inside the barn near the barn door", b, c, False),

        (f"{b} {v} the person by the pond while {a} is by the pond and {c} is on the bridge", b, a, True),
        (f"{b} {v} {c} by the pond while {a} is on the bridge over the pond", b, c, False),

        (f"given that {b} is in the yard and {c} is at the mill the one at the mill {v} {a}", c, a, True),
        (f"given that {c} is in the yard behind the mill {b} {v} {a} at the mill", b, a, False),

        (f"while {c} is in amber and {b} is in violet {a} {v} the one in amber", a, c, True),
        (f"while {c} is in amber {a} in violet {v} {b} under an amber light", a, b, False),

        (f"with {a} in white and {c} dressed in green the person in green {v} {b}", c, b, True),
        (f"with {c} dressed in green {a} in white {v} {b} on the green carpet", a, b, False),

        (f"the one in blue {v} {a} while {b} is clad in blue and {c} is in gold", b, a, True),
        (f"{c} in gold {v} {a} under a blue canopy while {b} is clad in blue", c, a, False),

        (f"now that {b} is wearing red and {a} is wearing pink {c} {v} the one in pink", c, a, True),
        (f"now that {a} is wearing pink {c} {v} {b} in red by a pink wall", c, b, False),

        (f"as {a} is a tailor and {b} is a cook the tailor {v} {c}", a, c, True),
        (f"as {a} is a tailor {b} the cook {v} {c} near a statue of a tailor", b, c, False),

        (f"with {c} working as a pilot and {a} serving as a medic {b} {v} the medic", b, a, True),
        (f"with {a} serving as a medic {b} {v} {c} the pilot during medic training", b, c, False),

        (f"{c} {v} the painter now that {b} is the painter and {a} is the poet", c, b, True),
        (f"{c} {v} {a} the poet near a portrait of a painter while {b} is the guest painter", c, a, False),

        (f"the diver {v} {b} while {a} is on duty as a guard and {c} is on duty as a diver", c, b, True),
        (f"{a} the guard {v} {b} during a diver drill while {c} is on duty as a diver", a, b, False),

        (f"while {c} is away and {a} is a baker and {b} is a farmer the farmer {v} the baker", b, a, True),
        (f"{a} the baker {v} {b} the farmer while {c} is reading about a farmer and a baker", a, b, False),

        (f"with {b} in black and {c} in orange the one in black {v} the one in orange near {a}", b, c, True),
        (f"with {a} nearby {c} in orange {v} {b} in black under an orange and black banner", c, b, False),

        (f"the person on the deck {v} the one on the shore while {a} is on the shore and {c} is on the deck near {b}", c, a, True),
        (f"{a} on the shore {v} {c} on the deck while {b} is halfway between the deck and the shore", a, c, False),

        (f"near {b} the poet {v} the pilot now that {c} is the pilot and {a} is the poet", a, c, True),
        (f"near {b} {c} the pilot {v} {a} the poet at a reading about a pilot and a poet", c, a, False),
    )
