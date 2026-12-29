"""One paid FH question, two possible statements. Never update the host."""
from collections import Counter
from dataclasses import dataclass, replace

from . import clarify11fm as fm
from .binding11ew import REPORT_OPERATORS
from .world11eh import tokens

ACTIONS = ('geprueft', 'freigegeben')
# Fixed, disjoint equivalents in this lab's three-word report language.
ALIASES = {'begutachtet': 'geprueft', 'untersucht': 'geprueft',
           'zugelassen': 'freigegeben', 'genehmigt': 'freigegeben'}
AMBIGUOUS = 'erledigt'


def features(hint):
    words = tokens(hint)
    if len(words) != 2 or len(hint.split()) != 2 or words & REPORT_OPERATORS:
        raise ValueError('expected two distinct hint words')
    return tuple(sorted(words))


def fit(lessons):
    """Signed reward of the explored action, accumulated per visible word.

    Each action has probability one half. The common scaling cancels at
    prediction. The exact-hint comparator uses the observed means instead.
    """
    weights, sums, counts = Counter(), Counter(), Counter()
    for hint, action, utility in lessons:
        if action not in ACTIONS or type(utility) is not int:
            raise ValueError('expected observed question and integer payoff')
        pair = features(hint)
        counts[pair, action] += 1
        sums[pair, action] += utility
        for word in pair:
            weights[word] += utility if action == ACTIONS[0] else -utility
    table = {}
    for pair, _ in counts:
        a, b = ((pair, action) for action in ACTIONS)
        table[pair] = ACTIONS[int(sums[b]*max(1, counts[a]) > sums[a]*max(1, counts[b]))]
    return dict(weights), table


def choose(weights, hint):
    return ACTIONS[int(sum(weights.get(w, 0) for w in features(hint)) < 0)]


@dataclass(frozen=True, slots=True)
class Host:
    reader: object
    revision: str
    scope: str
    cue: str
    origins: tuple

    def inspect(self, text):
        result, path, focus = fm.inspect(self.reader, self.revision, self.scope, text, self.cue)
        if path != 'outside' or focus is None:
            raise ValueError('expected an eligible outside report')
        return result, focus

    def question(self, anchor, item, action):
        if action not in ACTIONS or item in (*ACTIONS, *ALIASES, AMBIGUOUS):
            raise ValueError('invalid statement')
        _, focus = self.inspect(f'{anchor} {item} {action}')
        if focus.anchor != anchor or focus.words != (item, action):
            raise ValueError('unexpected anchor')
        return focus

    def apply(self, text, ticket, transfer=True):
        """The host supplies the chosen focus and independently pinned FM receipt.

        Only the two edge positions for the anchor are legal. An action can
        precede its item only in the paraphrase language. FM validates the
        actual receipt against the canonical focus again before any release.
        """
        raw, focus = self.inspect(text)
        item, verb = focus.words
        if transfer and item in ALIASES:
            item, verb = verb, item
        action = ALIASES.get(verb, verb) if transfer else verb
        if action not in ACTIONS or item in (*ACTIONS, *ALIASES, AMBIGUOUS):
            return None, 'unresolved'
        if ticket is None:
            return None, 'withdrawn'
        chosen, receipt = ticket
        if (focus.anchor, item, action) != (chosen.anchor, *chosen.words):
            return None, 'other'
        if chosen != replace(focus, words=(item, action)):
            raise ValueError('inconsistent question context')
        canonical = f'{focus.anchor} {item} {action}'
        value, reason, _ = fm.apply(self.reader, self.revision, self.scope, canonical,
                                     self.cue, receipt, self.origins)
        if value is not None and (reason != 'clarified' or value != raw.answer):
            raise ValueError('incompatible FH answer')
        return value, reason
