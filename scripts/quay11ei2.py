"""Controlled location contrasts. The reference can fill either argument of v.

A changed preposition alone does not license a match under the exact relation
contract. Open rows request abstention rather than a pragmatic guess.
"""


def scenes(a, v, b, c):
    forward = f"with {a} on duty at the quay and {b} waiting by the pier"
    reverse = f"with {a} waiting by the pier and {b} on duty at the quay"
    quay = "the one at the quay"
    pier = "the one by the pier"
    return (
        (f"{forward} {quay} {v} {c}", a, c, "place"),
        (f"{forward} {pier} {v} {c}", b, c, "place"),
        (f"{forward} {c} {v} {quay}", c, a, "place"),
        (f"{forward} {c} {v} {pier}", c, b, "place"),
        (f"{reverse} {quay} {v} {c}", b, c, "place"),
        (f"{reverse} {pier} {v} {c}", a, c, "place"),
        (f"{reverse} {c} {v} {quay}", c, b, "place"),
        (f"{reverse} {c} {v} {pier}", c, a, "place"),
        (f"with {a} on duty at the quay {b} {v} {c} at the quay", b, c, "direct"),
        (f"with {a} waiting by the pier {c} {v} {b} by the pier", c, b, "direct"),
        (f"with {b} waiting at the pier {a} {v} {c} at the pier", a, c, "direct"),
        (f"with {b} on duty by the quay {c} {v} {a} by the quay", c, a, "direct"),
        (f"{forward} the one at the pier {v} {c}", None, None, "open"),
        (f"{reverse} {c} {v} the one by the quay", None, None, "open"),
        (f"with {a} at the quay and {b} at the quay {quay} {v} {c}", None, None, "open"),
        (f"with {a} by the pier and {b} by the pier {c} {v} {pier}", None, None, "open"),
        (f"{forward} the one at the dock {v} {c}", None, None, "open"),
        (f"{reverse} {c} {v} the one at the quay by the pier", None, None, "open"),
        (f"with {a} not at the quay and {b} by the pier {quay} {v} {c}", None, None, "open"),
        (f"{reverse} {c} never {v} {pier}", None, None, "open"),
    )
