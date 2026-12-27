"""PT11DY. Adjacent reports form a contrast, with no change of mention order.

The inventory mixes direct contrasts, anaphora and definite descriptions.
It probes resolution given an inventory, not extraction of names or actions.
"""


def probes(a, v, b, c):
    """Return twelve pairs in fixed order. The two labels are actor and recipient."""
    return (
        # Resolve a reference to a coordinated pair in either argument.
        (f'Of {a} and {b} the former {v} {c}', a, c),
        (f'Of {a} and {b} the latter {v} {c}', b, c),

        (f'Given a choice between {a} and {b} {c} {v} the latter', c, b),
        (f'Given a choice between {a} and {b} {c} {v} the former', c, a),

        # Shift the scope of exclusion. A conservative reader may abstain.
        (f'It is not {a} but {b} who {v} {c}', b, c),
        (f'It is {a} rather than {b} who {v} {c}', a, c),

        (f'{a} {v} {b} rather than {c}', a, b),
        (f'{a} {v} not {b} but {c}', a, c),

        (f'The one who {v} {a} is {b} and not {c}', b, a),
        (f'The one who {v} {a} is not {b} but {c}', c, a),

        (f'The person whom {a} {v} is not {b} but {c}', a, c),
        (f'The person whom {a} {v} is {b} and not {c}', a, b),

        # Match a description to a person. Keep both descriptions in both reports.
        (f'{a} is the pilot and {b} is the chef while {c} {v} the chef', c, b),
        (f'{a} is the pilot and {b} is the chef while {c} {v} the pilot', c, a),

        (f'While {a} is at home and {b} is at work the one at home {v} {c}', a, c),
        (f'While {a} is at home and {b} is at work the one at work {v} {c}', b, c),

        # Resolve the opposite comparison, not just repetition of the adjective.
        (f'{a} is taller than {b} and the shorter one {v} {c}', b, c),
        (f'{a} is taller than {b} and the taller one {v} {c}', a, c),

        (f'{a} is older than {b} and {c} {v} the older one', c, a),
        (f'{a} is older than {b} and {c} {v} the younger one', c, b),

        # Swap both arguments. Even the bag of surface words is identical.
        (f'While {c} is away {a} and {b} are together and the former {v} the latter', a, b),
        (f'While {c} is away {a} and {b} are together and the latter {v} the former', b, a),

        (f'With {a} as the driver and {b} as the passenger the passenger {v} the driver near {c}', b, a),
        (f'With {a} as the driver and {b} as the passenger the driver {v} the passenger near {c}', a, b),
    )
