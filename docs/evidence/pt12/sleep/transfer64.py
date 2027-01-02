"""Private Bestätigungsserie für N64, ohne Zugriff auf die früheren Aufgaben.

A bis F bezeichnen die Eingänge von links nach rechts. 1 heißt aktiv bzw.
belegt. Die vollständigen Regeln und die Prüfmenge bleiben beim Prüfer.
"""
from functools import partial
from random import Random

__all__ = ["cases"]


def _odd_span(a, b, c, d, e, f):
    occupied = [i for i, bit in enumerate((a, b, c, d, e)) if bit]
    return bool(occupied) and (occupied[-1] - occupied[0]) % 2


_RULES = {
    "funk": (
        ("A und B wählen als Binärzahl ab null eine der Stationen C,D,E,F. Die gewählte Station sendet.",
         lambda a, b, c, d, e, f: (c, d, e, f)[2 * a + b]),
        ("Die Zahl sendender Stationen A,B wählt ab null einen Kanal C,D,E. Dieser ist aktiv.",
         lambda a, b, c, d, e, f: (c, d, e)[a + b]),
        ("A,B,C wählen nach der Zahl aktiver Sender ab null D,E,F oder wieder D. Der gewählte Kanal ist aktiv.",
         lambda a, b, c, d, e, f: (d, e, f, d)[a + b + c]),
        ("A schaltet den Empfang von BC auf DE um. Bei F wird die Auswahl umgekehrt. Mindestens eine Station der gewählten Gruppe sendet.",
         lambda a, b, c, d, e, f: d or e if a != f else b or c),
    ),
    "bruecke": (
        ("Wege AB und CD führen ans Ziel. Steg E verbindet die beiden Mittelpunkte. Das Ziel ist erreichbar.",
         lambda a, b, c, d, e, f: a * b or c * d or a * e * d or c * e * b),
        ("Wege ABC und DEF führen ans Ziel. Nur ein Wechsel von A nach EF ist möglich. Das Ziel ist erreichbar.",
         lambda a, b, c, d, e, f: a * b * c or (a or d) * e * f),
        ("Wege AB, AC und DE führen ans Ziel. Genau ein Weg ist begehbar.",
         lambda a, b, c, d, e, f: a * b + a * c + d * e == 1),
        ("Wege AB, BC, CD und DA führen ans Ziel. Mindestens zwei Wege sind begehbar.",
         lambda a, b, c, d, e, f: a * b + b * c + c * d + d * a >= 2),
    ),
    "archiv": (
        ("Die erste belegte Ablage unter A–D ist A oder D.",
         lambda a, b, c, d, e, f: a or (not b and (not c) and d)),
        ("Die erste und die letzte belegte Ablage unter A–E liegen eine oder drei Positionen auseinander.",
         _odd_span),
        ("Zwischen der ersten und letzten belegten Ablage unter A–F liegen mindestens zwei weitere Ablagen.",
         lambda a, b, c, d, e, f: a * (d or e or f) or b * (e or f) or c * f),
        ("Unter A–E ist die erste belegte Ablage A, C oder E.",
         lambda a, b, c, d, e, f: a or (not b and (c or (not d and e)))),
    ),
    "ziffern": (
        ("Die Binärzahl ABCD liegt zwischen 3 und 9 einschließlich.",
         lambda a, b, c, d, e, f: 3 <= 8 * a + 4 * b + 2 * c + d <= 9),
        ("Die Binärzahl ABCDE ergibt beim Teilen durch fünf den Rest 0 oder 1.",
         lambda a, b, c, d, e, f: (16 * a + 8 * b + 4 * c + 2 * d + e) % 5 in (0, 1)),
        ("Die Binärzahl ABC ist größer als DEF.",
         lambda a, b, c, d, e, f: 4 * a + 2 * b + c > 4 * d + 2 * e + f),
        ("Die Binärzahlen ABC und DEF liegen höchstens zwei auseinander.",
         lambda a, b, c, d, e, f: abs(4 * (a - d) + 2 * (b - e) + c - f) <= 2),
    ),
    "chor": (
        ("In AB singen beide Stimmen oder in CD und EF singt jeweils genau eine Stimme.",
         lambda a, b, c, d, e, f: a * b or (c != d and e != f)),
        ("In genau zwei Registern A, BC, DE singt jeweils mindestens eine Stimme.",
         lambda a, b, c, d, e, f: a + (b or c) + (d or e) == 2),
        ("Die Register ABC und DEF unterscheiden sich darin, ob ihre jeweilige Mehrheit singt.",
         lambda a, b, c, d, e, f: (a + b + c >= 2) != (d + e + f >= 2)),
        ("In genau zwei der drei Register AB, CD, EF singen gleich viele Stimmen.",
         lambda a, b, c, d, e, f: len({a + b, c + d, e + f}) == 2),
    ),
    "muster": (
        ("Die Reihe A–E enthält 001 oder 110.",
         lambda a, b, c, d, e, f: a == b != c or b == c != d or c == d != e),
        ("Die Reihe A–F enthält 0110 oder 1001.",
         lambda a, b, c, d, e, f: a == d != b == c or b == e != c == d or c == f != d == e),
        ("Die Reihe A–F enthält mindestens zwei Anstiege 01.",
         lambda a, b, c, d, e, f: (a < b) + (b < c) + (c < d) + (d < e) + (e < f) >= 2),
        ("Die Reihe A–F enthält ein spiegelgleiches Fenster aus vier Stellen.",
         lambda a, b, c, d, e, f: a == d and b == c or (b == e and c == d) or (c == f and d == e)),
    ),
}


def _truth(rule, x):
    if not isinstance(x, str) or len(x) != 6 or set(x) - {"0", "1"}:
        raise ValueError("Sechs Binärstellen erwartet")
    return int(rule(*map(int, x)))


def cases():
    words = [f"{i:06b}" for i in range(64)]
    # Erster Seed ab 66000 mit genau 16 früheren Poolwörtern im neuen
    # Pool, je 14–18 Einsen pro Bit und mindestens acht Exemplaren jeder
    # Klasse pro Hälfte und Aufgabe. Keine Schülerprognosen verwendet.
    Random(66151).shuffle(words)
    return [
        (f"{family}{i}", family, description, words[:32], words[32:], partial(_truth, rule))
        for family, rules in _RULES.items()
        for i, (description, rule) in enumerate(rules, 1)
    ]
