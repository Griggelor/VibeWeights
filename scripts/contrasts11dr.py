"""Directed teaching contrasts. The second sentence leaves the event unconfirmed.

Use two distinct given names, a transitive present-tense verb in the third
person singular and a plural concrete noun. Each pair preserves the scene.
"""


def lessons(a, v, b, n):
    return (
        # A name identifies a participant or only someone nearby.
        (f"The visitor called {a} {v} {b} near the {n}",
         f"The visitor beside {a} {v} {b} near the {n}"),
        (f"By the {n} {a} {v} the visitor called {b}",
         f"By the {n} {a} {v} the visitor behind {b}"),
        (f"The guide named {a} {v} {b} by the {n}",
         f"The guide accompanying {a} {v} {b} by the {n}"),
        (f"{a} {v} a child named {b} next to the {n}",
         f"{a} {v} a child near {b} next to the {n}"),
        (f"Near the {n} the speaker known as {a} {v} {b}",
         f"Near the {n} the speaker next to {a} {v} {b}"),
        (f"{a} {v} the artist known as {b} behind the {n}",
         f"{a} {v} the artist in front of {b} behind the {n}"),
        # Same words, different people taking part.
        (f"While a visitor is by the {n} {a} {v} {b}",
         f"While {a} is by the {n} a visitor {v} {b}"),
        (f"{a} {v} {b} while a guide is near the {n}",
         f"{a} {v} a guide while {b} is near the {n}"),
        (f"With a child beside the {n} {a} {v} {b}",
         f"With {a} beside the {n} a child {v} {b}"),
        (f"Near the {n} {a} {v} {b} instead of a stranger",
         f"Near the {n} {a} {v} a stranger instead of {b}"),
        (f"The visitor by the {n} is in fact {b} and {a} {v} that visitor",
         f"The visitor by the {n} is near {b} and {a} {v} that visitor"),
        (f"{a} is indeed the one who {v} {b} beside the {n}",
         f"{a} is near the one who {v} {b} beside the {n}"),
        # Assertions and uncertain or attributed propositions.
        (f"It is a fact that {a} {v} {b} near the {n}",
         f"It is a rumor that {a} {v} {b} near the {n}"),
        (f"I see that {a} {v} {b} by the {n}",
         f"I doubt that {a} {v} {b} by the {n}"),
        (f"I can confirm that {a} {v} {b} beside the {n}",
         f"I cannot confirm that {a} {v} {b} beside the {n}"),
        (f"Certainly {a} {v} {b} near the {n}",
         f"Possibly {a} {v} {b} near the {n}"),
        (f"At noon {a} personally {v} {b} beside the {n}",
         f"At noon {a} reportedly {v} {b} beside the {n}"),
        (f"In reality {a} {v} {b} behind the {n}",
         f"In theory {a} {v} {b} behind the {n}"),
        (f"The fact is that {a} {v} {b} by the {n}",
         f"The claim is that {a} {v} {b} by the {n}"),
        (f"I know that {a} {v} {b} near the {n}",
         f"I heard that {a} {v} {b} near the {n}"),
        (f"It is clear that {a} {v} {b} beside the {n}",
         f"It is unclear whether {a} {v} {b} beside the {n}"),
        (f"Near the {n} {a} really {v} {b}",
         f"Near the {n} {a} allegedly {v} {b}"),
        (f"I observed that {a} {v} {b} behind the {n}",
         f"I read that {a} {v} {b} behind the {n}"),
        (f"Every day I see that {a} {v} {b} by the {n}",
         f"Every day I wonder whether {a} {v} {b} by the {n}"),
    )
