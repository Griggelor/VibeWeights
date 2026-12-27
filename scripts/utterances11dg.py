"""Affirmative descriptions of one directed event, independent of the task labels.

Supply distinct single-word names and a transitive third-person singular verb.
"""


def teach(a, verb, b):
    return (
        f"{a} {verb} {b}",
        f"{b} is someone {a} {verb}",
        f"It is {a} who {verb} {b}",
        f"It is {b} whom {a} {verb}",
        f"{a} is the one who {verb} {b}",
        f"{b} is the one {a} {verb}",
    )


def holdout(a, verb, b):
    return (
        f"The individual {a} {verb} is {b}",
        f"The individual who {verb} {b} is {a}",
        f"In this scene {a} {verb} {b}",
        f"{b} is precisely the person that {a} {verb}",
        f"A closer look reveals that {a} {verb} {b}",
        f"It turns out to be {b} whom {a} {verb}",
    )
