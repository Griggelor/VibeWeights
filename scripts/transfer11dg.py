"""Affirmative eyewitness descriptions of a single directed event.

Supply two distinct single-word names and a transitive verb in the third
person singular. The first argument always names the actor.
"""


def lessons(a, verb, b):
    return (
        f"I can see that {a} {verb} {b}",
        f"The one who {verb} {b} is {a}",
        f"I recognize {b} as the person {a} {verb}",
        f"Right in front of me {a} {verb} {b}",
        f"I watch as {a} {verb} {b}",
        f"I can confirm that {b} is the one whom {a} {verb}",
        f"I can tell who {verb} {b} and it is {a}",
        f"It is clear to me that {a} is the person who {verb} {b}",
    )


def fresh(a, verb, b):
    return (
        f"From what I can see it is {b} that {a} {verb}",
        f"I can identify {a} as the one who {verb} {b}",
        f"The person who {verb} {b} is someone I know as {a}",
        f"As I look on {a} {verb} {b}",
        f"My view is clear enough to see that {a} {verb} {b}",
        f"Standing here I can tell that the person who {verb} {b} is {a}",
        f"I see for myself that {b} is the person {a} {verb}",
        f"I am right there when {a} {verb} {b}",
    )
