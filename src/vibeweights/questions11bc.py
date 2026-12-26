"""PT11BC. Finite local hypotheses and a learned choice of one clarification."""
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from itertools import product
import hashlib
import json
import math
import re
import tempfile
from pathlib import Path

from .access11bc import display, strip_style
from .compiler11bb import measurement, note


# The finite teaching vocabulary is a property of this experiment only.
DOMAINS = {
    'messnotiz': {'achse': tuple('XYZ'), 'ausgang': ('Plus', 'Minus'), 'fehler': range(41)},
    'fahrt': {'halt': (*range(21), 'nie'), 'tempo': range(21), 'zeit': range(21)},
    'versand': {'porto': range(21), 'warenwert': range(101), 'freigrenze': range(101)},
}
QUESTIONS = {
    'achse': 'Welche Achse (X, Y oder Z)?',
    'ausgang': 'Welcher Ausgang (Plus oder Minus)?',
    'fehler': 'Wie hoch ist der Anzeigefehler in Prozent?',
    'tempo': 'Wie schnell fährt der Wagen in m/s?',
    'zeit': 'Wie viele Sekunden betrachte ich?',
    'halt': 'Wann hält der Wagen an (Sekunden oder nie)?',
    'porto': 'Wie hoch ist das normale Porto in Euro?',
    'warenwert': 'Wie hoch ist dein Warenwert in Euro?',
    'freigrenze': 'Ab wie viel Euro entfällt das Porto?',
}
UNITS = {'tempo': 'm/s', 'zeit': 's', 'halt': 's', 'porto': '€', 'warenwert': '€',
         'freigrenze': '€', 'fehler': '%'}


def source(field):
    return 'fachregel' if field in ('freigrenze', 'porto', 'fehler') else 'nutzer'


@dataclass(frozen=True)
class Frame:
    family: str
    facts: dict
    vector: tuple = ()

    def __post_init__(self):
        if self.family not in DOMAINS or not isinstance(self.facts, dict):
            raise ValueError('Unbekannte Aufgabe.')
        if not self.facts and self.family != 'messnotiz':
            raise ValueError('Bitte mindestens eine Angabe machen.')
        for key, value in self.facts.items():
            allowed = DOMAINS[self.family].get(key, ())
            # The separate prose reader may supply a *known* decimal quantity.
            # Unobserved alternatives stay on the original integer grid.
            if type(value) is float and key in UNITS and allowed:
                if 0 <= value <= max(n for n in allowed if type(n) is int):
                    continue
            if type(value) not in (int, str) or value not in allowed:
                raise ValueError('Angabe außerhalb des Versuchsbereichs.')
        if len(self.vector) != (3 if self.family == 'messnotiz' else 0):
            raise ValueError('Ungültiger Zustand.')
        if self.vector:
            if any(type(x) not in (float, int) for x in self.vector):
                raise ValueError('Ungültige Koordinaten.')
            measurement([0., 0., 0., 0.], self.vector)

    def updated(self, key, value):
        return replace(self, facts={**self.facts, key: value})

    def completions(self, reader):
        def solve(d):
            if self.family == 'messnotiz':
                w = note(f"{d['achse']} {d['ausgang']} {d['fehler']} %", reader)
                return round(measurement(w, self.vector), 12)
            if self.family == 'fahrt':
                end = d['zeit'] if d['halt'] == 'nie' else min(d['zeit'], d['halt'])
                return end * d['tempo']
            return 0 if d['warenwert'] >= d['freigrenze'] else d['porto']
        return possibilities(DOMAINS[self.family], self.facts, solve)


def possibilities(domains, known, evaluate):
    absent = [k for k in domains if k not in known]
    out = []
    for row in product(*(domains[k] for k in absent)):
        extra = dict(zip(absent, row, strict=True))
        out.append((extra, evaluate({**known, **extra})))
    return out


def entropy(values):
    return -sum((n / len(values)) * math.log2(n / len(values))
                for n in Counter(values).values())


def candidates(rows):
    """Estimate uncertainty under a uniform prior. No observed answer is available."""
    base = [v for _, v in rows]
    denom = entropy(base)
    if denom == 0:
        return {}
    options = {}
    for key in rows[0][0]:
        groups = defaultdict(list)
        for extra, value in rows:
            groups[extra[key]].append(value)
        sizes = [len(set(v)) for v in groups.values()]
        gain = 1 - sum(entropy(v) * len(v) for v in groups.values()) / (len(base) * denom)
        inv = sum(1 / k for k in sizes) / len(groups)
        # Exact one-step rule is a separate, deliberately strong control.
        options[key] = ((1., gain, inv, gain * inv, 1 / max(sizes)), sizes.count(1) / len(groups))
    return options


def score(features, weights):
    return math.fsum(x * w for x, w in zip(features, weights, strict=True))


def select(options, weights, mode='learned', threshold=0., rng=None):
    if mode == 'first':
        return next(iter(options))
    if mode == 'random':
        return rng.choice(list(options))
    if mode == 'closure':
        return max(options, key=lambda k: options[k][1])
    if mode == 'threshold':
        return next((k for k, (x, _) in options.items() if x[1] >= threshold), None)
    if mode != 'learned':
        raise ValueError('Unbekannte Strategie.')
    return max(options, key=lambda k: score(options[k][0], weights))


def decide(frame, reader, weights, style='plain', mode='learned', threshold=0., rng=None, *, allow_question=True, chooser=None):
    rows = frame.completions(reader)
    options = candidates(rows)
    if not options:
        value = rows[0][1]
        return dict(kind='result', value=value, reply=display(value, style))
    key = None
    if allow_question:
        key = (select(options, weights, mode, threshold, rng) if chooser is None
               else chooser(options))
    if key is None:
        return dict(kind='unknown', reply=display('Mir fehlen Angaben.', style))
    return dict(kind='missing', field=key, to=source(key), reply=display(QUESTIONS[key], style))


def datum(field, raw):
    raw = raw.strip().casefold()
    if field in ('achse', 'ausgang'):
        return raw.capitalize()
    if field == 'halt' and raw == 'nie':
        return 'nie'
    unit = UNITS.get(field)
    if not unit:
        raise ValueError('Unbekannte Angabe.')
    pattern = r'(\d{1,3})\s*' + (r'(?:€|euro)' if unit == '€' else re.escape(unit))
    m = re.fullmatch(pattern, raw)
    if not m:
        raise ValueError('Bitte eine ganze Zahl mit passender Einheit angeben.')
    return int(m[1])


def parse_task(text):
    """Closed syntax. Unconsumed context, including negations, must not be discarded."""
    body = ' '.join(text.strip().removesuffix('?').split()).casefold()
    name, _, rest = body.partition(' ')
    facts, vector = {}, ()

    def add(key, raw):
        if key in facts:
            raise ValueError('Widersprüchliche oder doppelte Angabe.')
        facts[key] = datum(key, raw)

    if name == 'messnotiz':
        desc, sep, xyz = rest.partition('|')
        if not sep or not re.fullmatch(r'\s*(?:[+-]?\d+(?:[.,]\d+)?\s+){2}[+-]?\d+(?:[.,]\d+)?\s*', xyz):
            raise ValueError('Bitte drei Komponenten nach | angeben.')
        vector = tuple(float(part.replace(',', '.')) for part in xyz.split())
        tokens = re.sub(r'(\d) +%', r'\1%', desc).split()
        for part in tokens:
            field = 'achse' if part in ('x', 'y', 'z') else (
                'ausgang' if part in ('plus', 'minus') else 'fehler')
            add(field, part)
    elif name in ('fahrt', 'versand'):
        for item in rest.split(','):
            key, _, raw = item.strip().partition(' ')
            add(key, raw)
    else:
        # Short linguistic variants of the same controlled tasks.
        m = re.fullmatch(r'wie weit fährt der wagen in (\d+) sekunden(?: mit (\d+) m/s)?'
                         r'(?: und hält nach (\d+) sekunden an| ohne halt)?', body)
        if m:
            facts['zeit'] = int(m[1])
            if m[2]:
                facts['tempo'] = int(m[2])
            if m[3] or body.endswith('ohne halt'):
                facts['halt'] = int(m[3]) if m[3] else 'nie'
            return Frame('fahrt', facts)
        m = re.fullmatch(r'wie viel porto zahle ich(?: bei (\d+) euro warenwert)?'
                         r'(?: mit (\d+) euro porto)?(?: und freiem versand ab (\d+) euro)?', body)
        if m:
            return Frame('versand', {k: int(v) for k, v in
                         zip(('warenwert', 'porto', 'freigrenze'), m.groups(), strict=True) if v})
        raise ValueError('Unbekannte Aufgabe.')
    return Frame(name, facts, vector)


def read_policy(path, anchor):
    raw = path.read_bytes().replace(b'\r\n', b'\n')
    if hashlib.sha256(raw).hexdigest() != '980591e0295e9f1451f205b93496dd04aa681eebc396007d36ef4c54b3669b78':
        raise ValueError('Veränderte Rückfragegewichte.')
    data = json.loads(raw)
    w = data.get('weights') if isinstance(data, dict) else None
    if (not isinstance(w, list) or len(w) != 5 or data.get('version') != 1
            or data.get('anchor') != anchor
            or not all(type(v) in (float, int) and math.isfinite(v) for v in w)):
        raise ValueError('Ungültige Rückfragegewichte.')
    return tuple(w)


def unique_fields(pairs):
    record = dict(pairs)
    if len(record) != len(pairs):
        raise ValueError('Doppelte Angabe in der Notiz.')
    return record


class Conversation:
    """One local scratch note. Only explicit save persists a structured task."""
    def __init__(self, path, anchor, reader, weights, *, parser=parse_task):
        self.parser = parser
        self.path = Path(path) if path is not None else None
        self.anchor, self.reader, self.weights = anchor, reader, weights
        self.clear()

    def clear(self):
        self.frame, self.style, self.pending = None, 'plain', None
        self.loaded = None

    def choose(self, options):
        return select(options, self.weights)

    def execute(self, text):
        content, style = strip_style(text)
        command, _, rest = content.casefold().partition(' ')
        if command in ('merken', 'öffnen', 'widerruf') and (self.path is None or content != text.strip()):
            raise ValueError('Notizbefehle nur einzeln und ohne Zusätze eingeben.')
        if command in ('merken', 'angabe', 'korrektur', 'widerruf') and self.loaded is not None:
            if not self.path.is_file() or self.path.read_bytes() != self.loaded:
                self.clear()
                raise ValueError('Notiz geändert oder widerrufen. Bitte erneut öffnen.')
        if command == 'widerruf' and not rest:
            self.path.unlink(missing_ok=True)
            self.clear()
            return dict(kind='info', reply='Notiz und aktueller Fall gelöscht.')
        if command == 'merken' and not rest:
            if self.frame is None:
                raise ValueError('Keine aktive Aufgabe.')
            payload = dict(version=1, anchor=self.anchor, family=self.frame.family,
                           facts=self.frame.facts, vector=self.frame.vector)
            data = json.dumps(payload, allow_nan=False).encode()
            tmp = tempfile.NamedTemporaryFile(dir=self.path.parent, delete=False)
            try:
                with tmp:
                    tmp.write(data)
                Path(tmp.name).replace(self.path)
                self.loaded = data
            finally:
                Path(tmp.name).unlink(missing_ok=True)
            return dict(kind='info', reply='Aktuellen Fall lokal gespeichert.')
        if command == 'öffnen' and not rest:
            self.clear()
            if not self.path.exists():
                return dict(kind='unknown', reply='Keine Notiz vorhanden.')
            raw = self.path.read_bytes()
            d = json.loads(raw, object_pairs_hook=unique_fields)
            if (not isinstance(d, dict) or set(d) != {'version','anchor','family','facts','vector'}
                    or type(d['version']) is not int or d['version'] != 1 or d['anchor'] != self.anchor
                    or not isinstance(d['family'], str) or not isinstance(d['vector'], list)):
                raise ValueError('Notiz gehört zu einem anderen Lernstand.')
            self.frame = Frame(d['family'], d['facts'], tuple(d['vector']))
            self.loaded = raw
        elif command in ('angabe', 'korrektur'):
            key, _, raw = rest.strip().partition(' ')
            if self.frame is None or (command == 'angabe' and key != self.pending):
                raise ValueError('Keine passende Rückfrage.')
            if command == 'korrektur' and key not in self.frame.facts:
                raise ValueError('Noch keine solche Angabe im aktuellen Fall.')
            self.frame = self.frame.updated(key, datum(key, raw))
        else:
            self.clear()
            self.style = style
            try:
                self.frame = self.parser(content)
            except ValueError:
                return dict(kind='unknown', reply=display('Keine eindeutige bekannte Aufgabe.', style))
        if style != 'plain':
            self.style = style
        result = decide(self.frame, self.reader, self.weights, self.style, chooser=self.choose)
        self.pending = result.get('field')
        if self.pending:
            example = {'achse': 'X', 'ausgang': 'Plus', 'halt': 'nie'}.get(self.pending)
            example = example or '2 ' + UNITS[self.pending]
            result['reply'] = display(QUESTIONS[self.pending] + ' Beispiel „Angabe ' +
                                      self.pending + ' ' + example + '“', self.style)
        return result
