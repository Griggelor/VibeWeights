"""Opt-in session-only feedback. Keep notes and the reference weights untouched."""
import random

from .access11bc import strip_style
from .outcomes11bl import OutcomePolicy
from .questions11bc import Conversation


class Practice(Conversation):
    def __init__(self, anchor, reader, weights, seed=None):
        super().__init__(None, anchor, reader, weights)
        self.rng = random.Random(seed)
        self.reset_rewards()

    def reset_rewards(self):
        self.policy = OutcomePolicy()
        self.pending_group = ()
        self.updates = 0

    def choose(self, options):
        self.pending_group = self.policy.context(options)
        return self.policy.choose(self.pending_group, self.rng)

    def execute(self, text):
        content, _ = strip_style(text)
        command = content.casefold().partition(' ')[0]
        if command in ('merken', 'öffnen'):
            raise ValueError('Im Übungsmodus gibt es keine gespeicherten Notizen.')
        if command == 'widerruf':
            if text.strip().casefold() != 'widerruf':
                raise ValueError('Bitte Widerruf einzeln eingeben.')
            self.clear()
            self.reset_rewards()
            return dict(kind='info', reply='Rückfragetraining dieser Sitzung gelöscht.', updates=0)
        group, pending = self.pending_group, self.pending
        if command == 'korrektur':
            # Forget rewards that might be invalid under the correction.
            previous = self.policy, self.updates, self.pending_group
            self.reset_rewards()
            try:
                result = super().execute(text)
            except ValueError:
                self.policy, self.updates, self.pending_group = previous
                raise
            result['reset'] = True
        else:
            result = super().execute(text)
        if command == 'angabe' and len(group) > 1:
            self.policy.observe(group, pending, result['kind'] == 'result')
            self.updates += 1
        result['updates'] = self.updates
        return result
