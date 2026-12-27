"""Small independent teaching pool for a directed event (a, v, b).

Supply distinct given names, a third-person singular transitive verb and
a plural concrete noun. Only direct assertions of the requested event count.
A negative label includes both denial and lack of sufficient evidence.
"""


def lessons(a, v, b, n):
    positive = (
        f"{a} {v} {b}",
        f"Near the {n} {a} {v} {b}",
        f"{a} often {v} {b} after lunch",
        f"Without hesitation {a} {v} {b}",
        f"{a} {v} {b} without a word",
        f"{a} by the {n} quietly {v} {b}",
        f"Every morning {a} {v} {b} beside the {n}",
        f"{a} without any help {v} {b}",
        f"{b} is the person {a} {v}",
        f"Of all the visitors {b} is the one {a} {v}",
        f"Beside the {n} it is {b} whom {a} {v}",
        f"It is {b} that {a} always {v} after work",
    )
    denial = (
        f"{a} never {v} {b}",
        f"Near the {n} {a} never {v} {b}",
        f"It is false that {a} {v} {b}",
        f"{b} is the one person {a} never {v}",
        f"At no point is it true that {a} {v} {b}",
    )
    uncertain = (
        f"Someone claims that {a} {v} {b}",
        f"Perhaps {a} {v} {b} beside the {n}",
        f"Nobody knows whether {a} {v} {b}",
        f"Rumor has it that {a} {v} {b}",
        f"Maybe {b} is the person {a} {v}",
    )
    scene = (
        f"{a} and {b} stand near the {n}",
        f"The {n} lie between {b} and {a}",
        f"{a} is beside the {n} and {b} is outside",
        f"Behind {b} are the {n} and nearby is {a}",
        f"Both {a} and {b} are in the room with the {n}",
    )
    other_events = (
        f"{a} waits while {b} {v} someone else",
        f"{b} {v} {a} and then leaves",
        f"{a} {v} a stranger while {b} watches",
        f"{b} passes the {n} as {a} {v} another visitor",
        f"{a} smiles when {b} {v} a neighbor",
    )
    return tuple((text, label) for group, label in (
        (positive, True), (denial, False), (uncertain, False),
        (scene, False), (other_events, False),
    ) for text in group)
