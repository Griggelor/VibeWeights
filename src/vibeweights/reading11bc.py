"""Experimental German quantity reader, separate from the frozen BC study."""
import re

from .questions11bc import Frame

QTY = re.compile(r'(?<![\w+−-])(\d+(?:[.,]\d+)?)\s*'
                 r'(meter pro sekunde|m/s|sekunden?|sek|s|euro|€|prozent|%)(?!\w)')
AXIS = re.compile(r'\b[xyz]\b')
SIGN = re.compile(r'\b(?:plus|minus)\b')
HALT = re.compile(r'\b(?:hält|halt|stillstand|stopp\w*|stehen|still|anhält|bremst)\b')


def decimal(raw):
    return float(raw.replace(',', '.'))


def assign(facts, name, value):
    if name in facts:
        raise ValueError('Mehrfache Größe')
    facts[name] = value


def shipping(text, quantities):
    if not re.search(r'wie (?:viel|hoch)|kostet|welche[sr]? (?:porto|versand|gebühr)|'
                     r'zahle ich|zahlen muss ich|versandkosten\?|porto\?|berechne', text):
        raise ValueError('Keine Preisfrage')
    facts = {}
    pending = []
    for amount, unit, before, after in quantities:
        if unit not in ('euro', '€'):
            raise ValueError('Währung')
        if re.search(r'(?:\bab(?: einem (?:einkaufs|waren|bestell)wert von)?|'
                     r'\b(?:freigrenze|mindest\w*) (?:von|liegt bei))\s*$', before):
            field = 'freigrenze'
        elif (re.search(r'^(?:\s*(?:porto|versandkosten|versandgebühr))\b', after)
              or re.search(r'(?:sonst|normalerweise|regulär|darunter|'
                           r'(?:porto|versand\w*|gebühr)(?:\s+\w+){0,3})\s*$', before)):
            field = 'porto'
        elif (re.search(r'^(?:\s*(?:warenwert|bestellwert))\b', after)
              or re.search(r'(?:ich|mein\w*|waren\w*|bestell\w*|einkauf\w*|kaufe)(?:\s+\w+){0,5}\s*$', before)):
            field = 'warenwert'
        else:
            pending.append(amount)
            continue
        assign(facts, field, amount)
    if pending:
        if len(pending) != 1 or len(facts) != 2:
            raise ValueError('Betrag nicht zugeordnet')
        assign(facts, next(k for k in ('porto', 'warenwert', 'freigrenze') if k not in facts), pending[0])
    if 'freigrenze' in facts and not re.search(r'frei|kostenlos|entfällt|gratis|ohne (?:versandkosten|porto)', text):
        raise ValueError('Unklare Ausnahme')
    return Frame('versand', facts)


def journey(text, quantities):
    if not re.search(r'wie weit|(?:wie )?viele? meter|\w*strecke|\bweg\b|zurück\w*|entfernung', text):
        raise ValueError('Keine Wegfrage')
    facts = {}
    times = []
    for value, unit, before, after in quantities:
        if unit in ('m/s', 'meter pro sekunde'):
            assign(facts, 'tempo', value)
        elif unit in ('s', 'sek', 'sekunde', 'sekunden'):
            strength = int(bool(HALT.search(before[-22:]))) + int(bool(HALT.search(after[:22])))
            times.append((strength, value))
        else:
            raise ValueError('Zeit oder Tempo')
    cleaned = re.sub(r'ohne (?:einen )?(?:halt|stopp)|hält (?:sein|das) tempo', '', text)
    if HALT.search(cleaned):
        times.sort(reverse=True)
        if not times or len(times) > 2 or (len(times) == 2 and times[0][0] == times[1][0]):
            raise ValueError('Unklarer Halt')
        assign(facts, 'halt', times.pop(0)[1])
    elif re.search(r'gleichmäßig|gleichbleibend|konstant|ohne (?:halt|stopp)|'
                   r'hält (?:sein|das) tempo|unverändert|durchgehend|stetig', text):
        assign(facts, 'halt', 'nie')
    for _, seconds in times:
        assign(facts, 'zeit', seconds)
    return Frame('fahrt', facts)


def prose(raw):
    text = ' '.join(raw.casefold().split())
    if not 1 <= len(text) <= 500 or re.search(r'\b(?:nicht|statt|entweder|oder|kein\w*|außer)\b', text):
        raise ValueError('Alternative oder Negation')
    desc, sep, vector = text.partition('|')
    if re.search(r'\d', QTY.sub('', desc)):
        raise ValueError('Nicht erfasste Zahl')
    facts = {}
    quantities = [(decimal(m[1]), m[2], desc[:m.start()], desc[m.end():]) for m in QTY.finditer(desc)]
    if sep and re.search(r'mess\w*|ausgang|wahrscheinlichkeit|anzeigefehler', desc):
        if not re.fullmatch(r'\s*(?:[+-]?\d+(?:[.,]\d+)?\s+){2}[+-]?\d+(?:[.,]\d+)?\s*', vector):
            raise ValueError('Vektor')
        for axis in AXIS.findall(desc):
            assign(facts, 'achse', axis.upper())
        for sign in SIGN.findall(desc):
            assign(facts, 'ausgang', sign.capitalize())
        for n, unit, _, _ in quantities:
            if unit not in ('%', 'prozent'):
                raise ValueError('Fehlereinheit')
            assign(facts, 'fehler', n)
        return Frame('messnotiz', facts, tuple(map(decimal, vector.split())))
    if sep or not quantities:
        raise ValueError('Fehlender Kontext')
    if re.search(r'versand|porto|lieferkosten', desc):
        return shipping(desc, quantities)
    if re.search(r'fährt|fahr\w*|wagen|rollt|bewegt|auto|bus|zug|tempo|legt.*zurück', desc):
        return journey(desc, quantities)
    raise ValueError('Anderes Fach')
