"""PT11DF person-to-person verbs, hand-selected without model feedback.

Each topic contains two pairs of near-synonyms in intended transitive senses.
Intensity, register and implications can differ. In each ambiguity triple,
the last verb admits readings suggested by the first two. These can depend
on setting, dialect or an implicit complement and need not be equally
frequent, exhaustive or logically interchangeable with the examples.
"""

TOPICS = (
    ('audience', 'applauds', 'cheers', 'boos', 'heckles'),
    ('transport', 'carries', 'transports', 'accompanies', 'escorts'),
    ('rank', 'promotes', 'elevates', 'demotes', 'downgrades'),
    ('care', 'nurses', 'tends', 'washes', 'bathes'),
    ('mood', 'saddens', 'grieves', 'delights', 'pleases'),
    ('discussion', 'contradicts', 'refutes', 'endorses', 'supports'),
    ('attention', 'remembers', 'recalls', 'ignores', 'disregards'),
    ('battle', 'ambushes', 'waylays', 'overpowers', 'subdues'),
    ('negotiation', 'cajoles', 'coaxes', 'coerces', 'forces'),
    ('publicity', 'slanders', 'defames', 'honors', 'celebrates'),
    ('admission', 'admits', 'accepts', 'rejects', 'refuses'),
    ('attraction', 'fascinates', 'captivates', 'repels', 'disgusts'),
    ('conflict', 'provokes', 'goads', 'appeases', 'placates'),
    ('writing', 'quotes', 'cites', 'describes', 'characterizes'),
    ('detection', 'spots', 'notices', 'overlooks', 'misses'),
    ('mentoring', 'encourages', 'heartens', 'criticizes', 'faults'),
)

AMBIGUOUS = (
    ('phones', 'summons', 'calls'),
    ('sketches', 'attracts', 'draws'),
    ('strikes', 'defeats', 'beats'),
    ('embraces', 'detains', 'holds'),
    ('obeys', 'trails', 'follows'),
    ('inspects', 'stops', 'checks'),
    ('dates', 'consults', 'sees'),
    ('photographs', 'wounds', 'shoots'),
)
