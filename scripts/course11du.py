"""Three people, one directed action. Rotate the names at the call site."""


def lessons(a: str, v: str, b: str, c: str) -> tuple[tuple[str, str, str], ...]:
    """Use distinct names and a third-person singular transitive verb."""
    if len({a, b, c}) != 3:
        raise ValueError("three distinct names required")
    texts = (
        # Actor, recipient, bystander
        f"{a} {v} {b} rather than {c}",
        f"{a} {v} only {b} and not {c}",
        f"{a} {v} {b} in the presence of {c}",
        f"{a} {v} {b} while {c} is away",
        f"{a} {v} {b} with {c} as the sole spectator",
        f"{a} is the one who {v} {b} in full view of {c}",
        f"it is {a} who {v} {b} without {c} nearby",
        f"only {a} {v} {b} when {c} is on duty",
        # Actor, bystander, recipient
        f"{a} and not {c} {v} {b}",
        f"{a} rather than {c} {v} {b}",
        f"{a} unlike {c} {v} {b}",
        f"{a} is the one who {v} not {c} but {b}",
        f"{a} at the request of {c} {v} {b}",
        f"the one named {a} in the story by {c} {v} {b}",
        f"{a} even in the absence of {c} still {v} {b}",
        f"it is {a} rather than {c} who {v} {b}",
        # Bystander, actor, recipient
        f"with {c} in the audience {a} {v} {b}",
        f"while {c} is out of town {a} {v} {b}",
        f"according to {c} it is {a} who {v} {b}",
        f"not {c} but {a} {v} {b}",
        f"in front of {c} only {a} {v} {b}",
        f"even without {c} there {a} still {v} {b}",
        f"{c} is a bystander when {a} {v} {b}",
        f"from the viewpoint of {c} the one whom {a} {v} is {b}",
        # Recipient, actor, bystander
        f"{b} is the one {a} {v} instead of {c}",
        f"it is {b} whom {a} {v} while {c} is at home",
        f"only {b} is someone {a} {v} in the company of {c}",
        f"{b} is the person that {a} {v} with {c} nearby",
        f"the person called {b} is the one whom {a} {v} in sight of {c}",
        f"{b} is who {a} {v} when {c} is absent",
        f"it is {b} that {a} {v} and not {c}",
        f"{b} is the only person {a} {v} in the story about {c}",
        # Recipient, bystander, actor
        f"{b} rather than {c} is the one {a} {v}",
        f"it is {b} and not {c} whom {a} {v}",
        f"{b} and not {c} is the person whom {a} {v}",
        f"it is {b} rather than {c} that {a} {v}",
        f"{b} is on the left of {c} and is the only one {a} {v}",
        f"{b} is the one whom in the opinion of {c} only {a} {v}",
        f"of {b} and {c} it is the former whom {a} {v}",
        f"{b} is the one whom not {c} but {a} {v}",
        # Bystander, recipient, actor
        f"when {c} is away it is {b} that {a} {v}",
        f"not {c} but {b} is the person whom {a} {v}",
        f"as for {c} it is only {b} whom {a} {v}",
        f"in the account by {c} the one named {b} is who {a} {v}",
        f"with {c} as an observer {b} is the one {a} {v}",
        f"to the surprise of {c} it is {b} whom {a} {v}",
        f"in the absence of {c} only {b} is someone {a} {v}",
        f"{c} is at the back of the room while {b} is the person {a} {v}",
    )
    return tuple((text, a, b) for text in texts)
