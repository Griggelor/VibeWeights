"""PT11DD holdout. Each topic lists two verb pairs, original then synonym.

Each pair assumes a specific transitive sense with two human participants.
Register, intensity and legal or practical implications can differ. A topic
supplies context for review only. The verbs alone may have other readings.
Distinct word forms do not guarantee distinct meanings from earlier probes.
"""

TOPICS = (
    ('courtroom', 'accuses', 'charges', 'acquits', 'clears'),
    ('investigation', 'questions', 'interrogates', 'tails', 'shadows'),
    ('movement', 'pushes', 'shoves', 'drags', 'hauls'),
    ('hospitality', 'houses', 'accommodates', 'feeds', 'nourishes'),
    ('religion', 'baptizes', 'christens', 'denounces', 'condemns'),
    ('sedation', 'sedates', 'tranquilizes', 'awakens', 'rouses'),
    ('authority', 'commands', 'orders', 'appoints', 'designates'),
    ('incentives', 'rewards', 'recompenses', 'punishes', 'penalizes'),
    ('reactions', 'astonishes', 'amazes', 'confuses', 'puzzles'),
    ('asylum', 'banishes', 'exiles', 'shelters', 'harbors'),
    ('dignity', 'venerates', 'reveres', 'humiliates', 'shames'),
    ('restraint', 'binds', 'ties', 'unshackles', 'unchains'),
    ('tracking', 'follows', 'trails', 'finds', 'locates'),
    ('anxiety', 'soothes', 'calms', 'terrifies', 'petrifies'),
    ('combat', 'captures', 'seizes', 'kills', 'slays'),
    ('crime', 'tricks', 'fools', 'robs', 'mugs'),
)
