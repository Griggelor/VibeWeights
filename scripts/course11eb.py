"""PT11EB teaching pairs. Each description competes with an incidental echo."""


def lessons(a: str, v: str, b: str, c: str) -> tuple[tuple[str, str, str, bool], ...]:
    """Return alternating reference and explicit-name readings for one event."""
    if len({a, b, c}) != 3:
        raise ValueError("three distinct names required")
    return (
        (f"with {a} at the pier and {b} at the tower the person at the pier {v} {c}", a, c, True),
        (f"with {a} at the pier {b} at the tower {v} {c} by the pier", b, c, False),

        (f"while {c} is in the yard and {a} is in the shed {b} {v} the person in the shed", b, a, True),
        (f"while {c} is in the yard {a} in the shed {v} {b} near the shed", a, b, False),

        (f"{b} {v} the person by the pond in a scene where {a} is by the pond and {c} is on the bridge", b, a, True),
        (f"{b} {v} {c} on the bridge by the pond while {a} is by the pond", b, c, False),

        (f"the person on the hill {v} {a} while {b} is in the valley and {c} is on the hill", c, a, True),
        (f"on the hill {a} {v} {c} on the hill while {b} is in the valley", a, c, False),

        (f"given that {c} is beside the gate and {b} is at the well the person at the well {v} {a}", b, a, True),
        (f"given that {c} is beside the gate {a} near the well {v} {b} at the well", a, b, False),

        (f"{a} is at the quay and {c} is by the mill and {b} {v} the one by the mill", b, c, True),
        (f"{a} is at the quay and {c} by the mill {v} {b} outside the mill", c, b, False),

        (f"while {a} is away and {b} is in the loft and {c} is in the barn the one in the barn {v} the one in the loft", c, b, True),
        (f"while {a} is away {b} in the loft {v} {c} in the barn below the loft", b, c, False),

        (f"the one at the dock {v} the one on the boat in a scene with {c} watching and {a} on the boat and {b} at the dock", b, a, True),
        (f"at the dock {a} on the boat {v} {b} at the dock with {c} watching", a, b, False),

        (f"with {b} in red and {a} in blue {c} {v} the one in blue", c, a, True),
        (f"with {b} in red {c} under a blue flag {v} {a} in blue", c, a, False),

        (f"while {c} is in green and {b} is in white the person in green {v} {a}", c, a, True),
        (f"while {c} is in green {b} in white {v} {a} by a green tent", b, a, False),

        (f"{a} {v} the one in yellow in a play with {b} in yellow and {c} in black", a, b, True),
        (f"{a} {v} {c} in black by a yellow wall in a play with {b} in yellow", a, c, False),

        (f"the person in grey {v} {b} in a scene where {a} is wearing pink and {c} is in grey", c, b, True),
        (f"by a grey fence {b} {v} {a} wearing pink while {c} is in grey", b, a, False),

        (f"with {a} wearing orange and {c} dressed in purple the one in orange {v} {b}", a, b, True),
        (f"with {a} wearing orange {c} dressed in purple {v} {b} by an orange van", c, b, False),

        (f"{b} is in brown and {a} is wearing gold and {c} {v} the one wearing gold", c, a, True),
        (f"{b} is in brown and {a} wearing gold {v} {c} under a gold banner", a, c, False),

        (f"with {c} watching and {a} in violet and {b} in silver the one in violet {v} the one in silver", a, b, True),
        (f"with {c} watching {b} in silver {v} {a} in violet near a silver statue", b, a, False),

        (f"the one in navy {v} the one in cream while {b} is watching and {a} is in cream and {c} is in navy", c, a, True),
        (f"under a navy awning {a} in cream {v} {c} in navy while {b} is watching", a, c, False),

        (f"with {c} as the cook and {b} as the guard the guard {v} {a}", b, a, True),
        (f"with {c} as the cook {b} on guard duty {v} {a} at the guard station", b, a, False),

        (f"while {a} is the pilot and {c} is the mechanic {b} {v} the pilot", b, a, True),
        (f"while {a} is the pilot {c} the mechanic {v} {b} during pilot training", c, b, False),

        (f"{c} {v} the judge in a play where {b} is the lawyer and {a} is the judge", c, a, True),
        (f"{c} {v} {b} the lawyer in a play about a judge with {a} as the judge", c, b, False),

        (f"the captain {v} {a} in a story with {b} as the captain and {c} as the sailor", b, a, True),
        (f"in a story about a captain {a} {v} {c} the sailor with {b} as the captain", a, c, False),

        (f"given that {b} is the coach and {a} is playing the referee the referee {v} {c}", a, c, True),
        (f"given that {b} is the coach {c} at referee training {v} {a} playing the referee", c, a, False),

        (f"{c} is cast as the doctor and {a} is the nurse and {b} {v} the nurse", b, a, True),
        (f"{c} is cast as the doctor and {a} the nurse {v} {b} at a nurse convention", a, b, False),

        (f"with {a} watching and {b} playing the king and {c} as the knight the king {v} the knight", b, c, True),
        (f"with {a} watching {c} the knight {v} {b} the king beside a statue of a knight", c, b, False),

        (f"the singer {v} the dancer in a show with {b} backstage and {a} as the dancer and {c} as the singer", c, a, True),
        (f"in a show about a singer {a} the dancer {v} {c} the singer with {b} backstage", a, c, False),
    )
