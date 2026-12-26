"""Experimental, bounded German reader. Produces facts, never answers."""
import re
import unicodedata

from .questions11bc import Frame


def _fold(text):
    return (unicodedata.normalize('NFC', text).casefold().replace('ä', 'ae')
            .replace('ö', 'oe').replace('ü', 'ue'))


# Positive vocabulary per domain. An unrecognised condition can change the
# answer even if every number in the sentence has a plausible unit.
_COMMON = """
der die das den dem des ein eine einen einer einem eines mein meine meinen meiner meinem
unser unsere unseren unserer sein seine ihr ihre dieser diese dieses diesem ich mich mir wir uns
er sie es was wie viel viele hoch groß welche welcher welches welchen ist sind war hat habe
an auf bei für im in zu zur zum mit von vom und wenn dann dabei da genau jetzt hier als
liegt beträgt betragen gibt steht bekannt unbekannt fehlt offen bitte berechne berechnen gesucht
"""
_WORDS = {
    'versand': """
porto versand paketversand versandkosten versandgebühr versandpreis lieferkosten liefergebühr
portokosten paket pakets bestellung bestellwert warenwert einkaufswert bestellsumme warenkorb
einkauf waren warenkorbwert auftragswert wert mindestbestellwert mindestwert freigrenze grenze
versandfreigrenze schwelle portofreigrenze ab unter darunter sonst bis regulär reguläre reguläres
normal normaler normales normale normalerweise gewöhnlich pauschal standardporto üblich übliches
kostenlos kostenloser kostenlose gratis frei freier freien portofrei versandkostenfrei entfällt
fallen fällt kosten kostet zahle zahlen bezahle bezahlen muss bezahlt zuzüglich shop laden händler
verschickt versendet liefert verlangt berechnet man bestelle bestellt kaufe gekauft über aus macht
kauf kaufwert bestellbetrag gesamtwert shopbetreiber versandpauschale portogebühr enthält
versandfrei fällig wird werden höhe teuer lieferung
""",
    'fahrt': """
wagen auto bus zug lore lieferwagen fahrzeug radfahrer fahrrad schlitten roller roboter
fahrt fährt fahren fuhr rollt rollen rollte bewegt sich startet los start abfahrt seit ende bis
strecke weg entfernung fahrstrecke meter metern weit legt legen zurück zurückgelegt zurücklegen
kommt kam gekommen schafft zurückgelegte ergibt haben lang nach
beobachte beobachtet beobachten beobachtung beobachtungszeit dauer zeit insgesamt während
tempo geschwindigkeit gleichmäßig gleichmäßiger konstant konstanter konstante gleichbleibend
gleichbleibender durchgehend unverändert stetig hält halten anhält halt stop stopp stoppt
stehen still stillstand bleibt stehenbleibt stehenbleiben durch anhalten endet
beobachtungsdauer fahrzeit zeitpunkt betrachtet betrachten betrachte gemessen
bahn straßenbahn triebwagen spielzeugauto motorrad kugel erreicht zurücklegte
""",
    'messnotiz': """
messung messnotiz messe messen messgerät gerät messachse achse entlang richtung auf x y z
blochvektor bloch vektor zustand ausgang ausgänge beide messausgang ergebnis plus minus
anzeige zeigt an lese ab ablesen angezeigt wird wahrscheinlich wahrscheinlichkeit chance
anzeigefehler fehler fehlerquote fehlerrate irrt verwechselt verwechslung vertauscht vertauschung
symmetrisch symmetrischem symmetrischen symmetrischer symmetrische fälle unbekannten vor kommt
symmetrisches messfehler lesefehler
auslesefehler fehlerwahrscheinlichkeit auslese erscheint ergibt erhalten
""",
}
_LEXICON = {name: set(_fold(_COMMON + words).split()) for name, words in _WORDS.items()}
_QUANTITY = re.compile(
    r'(?<!\w)([0-9]{1,3}(?:[.,][0-9]{1,2})?)\s*'
    r'(meter pro sekunde|m\s*/\s*s|sekunden?|sek|s|euro|eur|€|prozent|%)(?!\w)')
_VECTOR = re.compile(r'(?:[+-]?[0-9]+(?:[.,][0-9]+)? ){2}[+-]?[0-9]+(?:[.,][0-9]+)?')
_CLAUSE = re.compile(r'[.,;?!]|\bund\b')
_FEE = r'(?:porto|standardporto|portokosten|portogebuehr|(?:paket)?versand(?:kosten|gebuehr|preis|pauschale)?|liefer(?:kosten|gebuehr))'
_PURCHASE = r'(?:(?:waren|einkaufs|bestell|auftrags|warenkorb|kauf|gesamt)wert|warenkorb|bestellung|einkauf|kauf|bestellsumme|bestellbetrag)'
_FREE = r'\b(?:frei(?:er|en)?|kostenlos\w*|gratis|versand(?:kosten)?frei|portofrei|entfaellt)\b'
_LIMIT = r'(?:freigrenze|portofreigrenze|versandfreigrenze|grenze|schwelle|mindest(?:bestell)?wert)'


def _add(facts, role, value):
    if role in facts:
        raise ValueError('Mehrfache oder widersprüchliche Angabe.')
    facts[role] = value


def _number(raw):
    return float(raw.replace(',', '.'))


def _amounts(text):
    """Keep clause positions while replacing each unit-bearing quantity by its type."""
    values = []

    def token(match):
        values.append(_number(match[1]))
        unit = match[2]
        if unit.startswith('m'):
            return '@'
        if unit.startswith('s'):
            return '~'
        return '%' if unit in ('prozent', '%') else '€'

    if re.search(r'[@~]|[.,][0-9]+[.,][0-9]|(?:^|\s)[.,][0-9]', text):
        raise ValueError('Ungültige Zahl.')
    body = _QUANTITY.sub(token, text)
    if not re.fullmatch(r'[a-z .,;:?!€%@~]+', body) or len(values) != len(re.findall('[€%@~]', body)):
        raise ValueError('Unbekannte Zahl, Einheit oder Schreibweise.')
    return ' '.join(body.replace(':', ' ').split()), iter(values)


def _shipping(text, values):
    target = (r'(?:wie viel|was|wie hoch|wie teuer|welche[rs]?|berechne)\b'
              r'(?: (?:ist|sind|kosten|kostet|zahle|bezahle|muss|ich|mich|mir|fuer|an|der|den|das|die|mein|meine|'
              rf'fallen|faellt|zu|zahlen|bezahlen|wird|werden)){{0,8}} {_FEE}\b')
    if not re.search(rf'\b{target}|(?:^|[.;])\s*{_FEE}\s*\?', text):
        raise ValueError('Keine eindeutige Versandkostenfrage.')
    facts = {}
    limits = {}
    for part in _CLAUSE.split(text):
        if re.search(_FREE, part) and not re.search(rf'\b(?:ab|{_LIMIT})\b', part):
            raise ValueError('Versandfreiheit ohne zugehörige Grenze.')
        for m in re.finditer('€', part):
            amount = next(values)
            left, right = part[:m.start()].strip(), part[m.end():].strip()
            bound = re.search(rf'\b(ab|unter)(?: einem)?(?: (?:{_PURCHASE}|{_LIMIT}))?(?: von)?$', left)
            label = re.search(rf'\b{_LIMIT}(?: liegt| ist| betraegt)?(?: bei| von)?$', left)
            if bound or label:
                role = bound[1] if bound else 'label'
                if role == 'unter' and (re.search(_FREE, left) or re.search(_FREE, right.split('€')[0])):
                    raise ValueError('Umgekehrte Tarifregel.')
                if role == 'ab' and not re.search(_FREE, part):
                    raise ValueError('Keine belegte Versandfreiheit.')
                _add(limits, role, amount)
                continue
            if re.search(r'\b(?:ab|unter|bis|ueber)\b[^€]*$', left) and not re.search(r'\bbestellung ueber$', left):
                raise ValueError('Unklare Betragsgrenze.')
            # Explicit labels govern the adjacent amount. Never fill a last
            # open slot just because two other amounts are known.
            purchase = (re.match(rf'(?:{_PURCHASE}|bestellt|gekauft)\b', right) or
                        re.search(rf'\b{_PURCHASE}(?: (?:von|liegt|bei|steht|kostet|betraegt|ist|ueber|fuer|genau|im|wert|in|hoehe|hat|einen)){{0,5}}$', left)
                        or re.search(r'\b(?:kaufe|bestelle|gekauft|bestellt|waren)(?: fuer| im wert von)?$', left))
            fee = (re.match(rf'{_FEE}\b', right) or
                   re.search(rf'\b(?:{_FEE}|sonst|darunter|regulaer|normalerweise|gewoehnlich)'
                             r'(?: (?:ist|liegt|bei|an|fuer|es|er|kostet|kosten|betragen|betraegt|von|normal|pauschal|regulaer|gewoehnlich)){0,5}$', left))
            if re.search(rf'\b{_FEE} (?:bei|fuer)(?: genau)?$', left) and re.match(rf'{_PURCHASE}\b', right):
                fee = False
            if bool(purchase) == bool(fee):
                raise ValueError('Betrag ohne eindeutige Rolle.')
            _add(facts, 'warenwert' if purchase else 'porto', amount)
    if limits:
        if len(set(limits.values())) != 1 or limits.keys() == {'unter'}:
            raise ValueError('Unvollständige oder abweichende Tarifgrenze.')
        facts['freigrenze'] = next(iter(limits.values()))
    return Frame('versand', facts)


def _journey(text, values):
    if not re.search(r'\b(?:wie weit|wie viele? meter|(?:welche[rs]?|berechne|gesucht ist|wie (?:lang|gross) ist)'
                     r' (?:die |der |den )?(?:zurueckgelegte )?(?:fahrstrecke|strecke|weg|entfernung))\b', text):
        raise ValueError('Keine Wegfrage.')
    facts = {}
    nonstop = bool(re.search(r'\b(?:durch|durchgehend)\b', text))
    text = re.sub(r'\bhaelt (?:sein|das) tempo\b', 'konstant', text)
    steady = re.search(r'\b(?:gleichmaessig\w*|gleichbleibend\w*|konstant\w*|unveraendert|stetig)\b', text)
    for part in _CLAUSE.split(text):
        halt = re.search(r'\b(?:haelt|anhalten|anhaelt|halt|stopp?|stoppt|stillstand|stehen|stehenbleibt)\b', part)
        for m in re.finditer('[@~]', part):
            value = next(values)
            if m[0] == '@':
                _add(facts, 'tempo', value)
                continue
            left, right = part[:m.start()].strip(), part[m.end():].strip()
            after_start = re.match(r'nach (?:dem |der )?(?:start|abfahrt)\b', right)
            stopping = halt and (
                after_start or re.search(r'\bnach$', left)
                or re.match(r'(?:zum (?:halt|stillstand)|haelt|stoppt|bleibt)\b', right)
                or re.search(r'\b(?:halt|stopp?|stillstand)(?: bei)?$', left))
            if halt and not stopping and not (
                    re.search(r'\b(?:in|fuer|insgesamt)$', left) or right.startswith('lang')):
                raise ValueError('Unklare Zeitrolle.')
            _add(facts, 'halt' if stopping else 'zeit', value)
        if halt and '~' not in part and not ('halt' in facts and re.search(r'bleibt stehen|steht still', part)):
            raise ValueError('Halt ohne eindeutige Zeit.')
    if 'halt' in facts and nonstop:
        raise ValueError('Widersprüchliche Fahrt.')
    if 'halt' not in facts:
        if re.search(r'\b(?:haelt|anhaelt|halt|stopp?|stoppt|stillstand|stehen|still)\b', text):
            raise ValueError('Haltzeit unklar.')
        if steady or nonstop:
            facts['halt'] = 'nie'
    return Frame('fahrt', facts)


def _measurement(text, vector, values):
    if not _VECTOR.fullmatch(vector) or not re.search(
            r'\b(?:messung|messnotiz|messe|anzeige|messgeraet|messachse|achse|blochvektor|anzeigefehler|messfehler)\b', text):
        raise ValueError('Keine Messung mit gültigem Vektor.')
    if not (re.search(r'\b(?:wahrscheinlich|wahrscheinlichkeit|chance)\b', text)
            or (text.startswith(('messung ', 'messnotiz ')) and '?' not in text)):
        raise ValueError('Keine Wahrscheinlichkeitsfrage.')
    facts = {}
    if re.search(r'\b(?:wie wahrscheinlich ist|wahrscheinlichkeit (?:von|fuer)|chance (?:von|fuer)) '
                 r'(?:(?:ein|eine|der|die|den) )?(?:\w*fehler\w*|verwechslung|vertauschung)\b', text):
        raise ValueError('Keine Frage zum Messausgang.')
    for axis in re.findall(r'\b[xyz]\b', text):
        _add(facts, 'achse', axis.upper())
    for sign in re.findall(r'\b(?:plus|minus)\b', text):
        _add(facts, 'ausgang', sign.capitalize())
    for part in re.split(r'[.;?!]', text):
        for _ in re.finditer('%', part):
            if not re.search(r'fehler|vertausch|verwechsl|irrt|symmetrisch', part):
                raise ValueError('Prozentsatz ohne Fehlerbezug.')
            _add(facts, 'fehler', next(values))
    return Frame('messnotiz', facts, tuple(map(_number, vector.split())))


def prose(raw: str) -> Frame:
    """Parse one short task after strip_style. Ambiguity is a ValueError."""
    if not isinstance(raw, str) or not 1 <= len(raw) <= 500:
        raise ValueError('Bitte eine kurze Fachfrage stellen.')
    desc, sep, vector = ' '.join(_fold(raw).split()).partition('|')
    desc = re.sub(r'(?<=[a-z])[-‑](?=[a-z])', ' ', desc)
    desc = re.sub(r'\b(?:ohne (?:einen )?(?:halt|stopp?)|haelt nicht an|kein (?:halt|stopp?))\b', 'durch', desc)
    desc = re.sub(r'\b(?:kein porto|keine versandkosten|ohne porto|ohne versandkosten)\b', 'portofrei', desc)
    text, values = _amounts(desc.strip())
    if text.count('?') > 1:
        raise ValueError('Bitte nur eine Aufgabe stellen.')
    if sep and not re.search('[€@~]', text):
        family = 'messnotiz'
    elif not sep and '€' in text and not re.search('[@~%]', text):
        family = 'versand'
    elif not sep and re.search('[@~]', text) and not re.search('[€%]', text):
        family = 'fahrt'
    else:
        raise ValueError('Kein eindeutiges Fach.')
    if set(re.findall('[a-z]+', text)) - _LEXICON[family]:
        raise ValueError('Unbekannte oder nicht unterstützte Bedingung.')
    if family == 'messnotiz':
        frame = _measurement(text, vector.strip(), values)
    elif family == 'versand':
        frame = _shipping(text, values)
    else:
        frame = _journey(text, values)
    _check_missing(text, frame)
    return frame


def _check_missing(text, frame):
    # A missing statement is evidence too. Do not ignore a later conflict.
    labels = {'warenwert': _PURCHASE, 'porto': _FEE, 'freigrenze': _LIMIT,
              'zeit': r'(?:zeit|beobachtungszeit|dauer|beobachtungsdauer|fahrzeit)',
              'tempo': r'(?:tempo|geschwindigkeit)', 'halt': r'(?:halt|stopp)',
              'fehler': r'(?:\w*fehler\w*|fehlerrate)', 'achse': r'(?:mess)?achse',
              'ausgang': r'(?:mess)?ausgang'}
    for part in re.split(r'[.;?!,]|\bund\b', text):
        if not re.search(r'\b(?:unbekannt\w*|fehlt|offen)\b', part):
            continue
        roles = [key for key, label in labels.items()
                 if re.search(rf'\b(?:{label}(?: ist| sind)? (?:unbekannt|fehlt|offen)'
                              rf'|unbekannt\w*(?: symmetrisch\w*)? {label})\b', part)]
        if len(roles) != 1 or roles[0] in frame.facts:
            raise ValueError('Fehlende Angabe unklar oder widersprüchlich.')
