"""Example-taught condition tables for the PT11AI composition probe."""
import re
from collections import defaultdict


def words(text):
    return set(re.findall(r'[a-zäöüß]+', text.casefold()))


class ExampleMethod:
    """Infer a condition's table and distinctive words from demonstrations.

    Examples are (phrase, photo group, film group, branch). No exam labels are
    accepted. Ambiguous words, incomplete tables and conflicting lessons abstain.
    """
    def fit(self, examples):
        by_phrase = defaultdict(dict)
        for phrase, photo, film, branch in examples:
            if photo not in (0, 1) or film not in (0, 1) or branch not in (0, 1):
                raise ValueError('examples must contain binary groups and branches')
            table = by_phrase[phrase]
            key = (photo, film)
            if key in table and table[key] != branch:
                raise ValueError('conflicting demonstration')
            table[key] = branch
        complete = set((a, b) for a in (0, 1) for b in (0, 1))
        if not by_phrase or any(set(table) != complete for table in by_phrase.values()):
            raise ValueError('each phrase needs the four group pairs')
        self.exact = {phrase: tuple(table[k] for k in sorted(complete))
                      for phrase, table in by_phrase.items()}
        association = defaultdict(set)
        for phrase, table in self.exact.items():
            for token in words(phrase):
                association[token].add(table)
        self.tokens = {token: next(iter(tables)) for token, tables in association.items()
                       if len(tables) == 1}
        return self

    def interpret(self, phrase):
        tables = {self.tokens[t] for t in words(phrase) if t in self.tokens}
        return next(iter(tables)) if len(tables) == 1 else None

    @staticmethod
    def branch(table, photo, film):
        return None if table is None else table[2 * photo + film]
