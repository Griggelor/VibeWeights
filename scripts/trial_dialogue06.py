"""Independent, deterministic PT06 language trial; run only after protocol freeze."""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from vibeweights.link_chat import Classroom
from vibeweights.dialogue06 import Tutor

UNKNOWN = 'Unbekannt.'


def propose(chat, sentence):
    proposal = chat.reply(sentence)
    if not isinstance(proposal, str) or 'Ja/Nein' not in proposal or chat.pending is None:
        raise AssertionError(f'Vorschlag fehlt: {proposal!r}')
    reply = chat.reply('Ja')
    if reply != 'Gelernt.':
        raise AssertionError(f'Bestätigung: {reply!r}')


def base(chat, rows):
    for sentence in rows:
        propose(chat, sentence)


def old_query(chat, question):
    return Classroom(model=chat.model).reply(question)


def record(results, category, label, fn):
    try:
        detail = fn()
        ok = bool(detail['ok'])
    except Exception as exc:
        detail = {'ok': False, 'fehler': f'{type(exc).__name__}: {exc}'}
        ok = False
    results.append({'kategorie': category, 'fall': label, **detail, 'ok': ok})


def outcome(actual, expected, **extra):
    return {'ok': actual == expected, 'soll': expected, 'ist': actual, **extra}


# The mapping describes the same tasks to the PT05 baseline in canonical form.
STATEMENTS = [
    ('Paket', 'Das Paket Nora trägt in Nord das Zeichen Krone.', 'In Nord trägt Paket Nora das Zeichen Krone.', 'Welches Zeichen trägt Paket Nora in Nord?', 'Krone'),
    ('Paket', 'In Süd ist die Farbe von Paket Timo Grün.', 'In Süd hat Paket Timo die Farbe Grün.', 'Welche Farbe hat Paket Timo in Süd?', 'Grün'),
    ('Tier', 'Das Tier Paula hat in Nord Heu als Futter.', 'In Nord hat Tier Paula das Futter Heu.', 'Was frisst Tier Paula in Nord?', 'Heu'),
    ('Tier', 'In Süd besitzt Tier Felix als Spielzeug Ball.', 'In Süd hat Tier Felix das Spielzeug Ball.', 'Womit spielt Tier Felix in Süd?', 'Ball'),
]

PACKAGE_FACTS = [
    'In Nord trägt Paket Nora das Zeichen Krone.', 'In Nord hat Paket Nora die Farbe Grün.',
    'In Nord führt Krone im Standardversand nach Ulm.', 'In Nord führt Krone im Expressversand nach Kassel.',
    'In Nord führt Grün im Standardversand nach Trier.', 'In Nord führt Grün im Expressversand nach Aachen.',
    'In Nord trägt Paket Timo das Zeichen Ring.', 'In Nord hat Paket Timo die Farbe Gelb.',
    'In Nord führt Ring im Standardversand nach Kiel.', 'In Nord führt Ring im Expressversand nach Bonn.',
    'In Nord führt Gelb im Standardversand nach Mainz.', 'In Nord führt Gelb im Expressversand nach Essen.',
]
ANIMAL_FACTS = [
    'In Süd hat Tier Paula das Futter Heu.', 'In Süd hat Tier Paula das Spielzeug Ball.',
    'In Süd führt Heu am Morgen zu Anna.', 'In Süd führt Heu am Abend zu Erik.',
    'In Süd führt Ball am Morgen zu Clara.', 'In Süd führt Ball am Abend zu David.',
    'In Süd hat Tier Felix das Futter Klee.', 'In Süd hat Tier Felix das Spielzeug Seil.',
    'In Süd führt Klee am Morgen zu Eva.', 'In Süd führt Klee am Abend zu Gerd.',
    'In Süd führt Seil am Morgen zu Hanna.', 'In Süd führt Seil am Abend zu Ida.',
]
EXAMPLES = [
    ('Paket', PACKAGE_FACTS, 'In Nord geht Paket Nora beispielsweise nach Ulm.', 'Beispiel: In Nord geht Paket Nora nach Ulm.', 'Wohin geht Paket Timo in Nord?', 'Kiel'),
    ('Paket', PACKAGE_FACTS, 'Beispiel: Paket Nora geht in Nord nach Aachen.', 'Beispiel: In Nord geht Paket Nora nach Aachen.', 'Wohin geht Paket Timo in Nord?', 'Essen'),
    ('Tier', ANIMAL_FACTS, 'Beispiel: In Süd wird Tier Paula von Anna betreut.', 'Beispiel: In Süd betreut Anna das Tier Paula.', 'Wer betreut Tier Felix in Süd?', 'Eva'),
    ('Tier', ANIMAL_FACTS, 'Beispiel: David betreut in Süd das Tier Paula.', 'Beispiel: In Süd betreut David das Tier Paula.', 'Wer betreut Tier Felix in Süd?', 'Ida'),
]
QUESTIONS = [
    ('Paket', PACKAGE_FACTS, 'Beispiel: In Nord geht Paket Nora nach Ulm.', 'Bitte, wohin geht in Nord das Paket Timo?', 'Wohin geht Paket Timo in Nord?', 'Kiel'),
    ('Paket', PACKAGE_FACTS, 'Beispiel: In Nord geht Paket Nora nach Aachen.', 'Nach welchem Ort geht Paket Timo in Nord?', 'Wohin geht Paket Timo in Nord?', 'Essen'),
    ('Tier', ANIMAL_FACTS, 'Beispiel: In Süd betreut Anna das Tier Paula.', 'Wer betreut in Süd das Tier Felix?', 'Wer betreut Tier Felix in Süd?', 'Eva'),
    ('Tier', ANIMAL_FACTS, 'Beispiel: In Süd betreut David das Tier Paula.', 'Bitte, wer betreut das Tier Felix in Süd?', 'Wer betreut Tier Felix in Süd?', 'Ida'),
]


def statement(chat_type, phrase, canonical, question, expected):
    chat = chat_type()
    propose(chat, phrase)
    return outcome(old_query(chat, question), expected, eingabe=phrase, kanonisch=canonical)


def example(chat_type, facts, phrase, canonical, question, expected):
    chat = chat_type()
    base(chat, facts)
    propose(chat, phrase)
    return outcome(old_query(chat, question), expected, eingabe=phrase, kanonisch=canonical)


def question(chat_type, facts, lesson, phrase, canonical, expected):
    chat = chat_type()
    base(chat, facts + [lesson])
    return outcome(chat.reply(phrase), expected, eingabe=phrase, kanonisch=canonical)


def clarification(fragment, cancel=False):
    chat = Tutor()
    before = chat.model.dumps()
    first = chat.reply('Paket Nora trägt das Zeichen Krone.')
    after_first = chat.model.dumps()
    if cancel:
        response = chat.reply('Nein')
        chat.reply('Ja')
        actual = old_query(chat, 'Welches Zeichen trägt Paket Nora in Nord?')
        return {'ok': isinstance(first, str) and 'Welt' in first and before == after_first == chat.model.dumps() and actual == UNKNOWN and chat.pending is None,
                'rueckfrage': first, 'abbruch': response, 'ist': actual, 'soll': UNKNOWN}
    response = chat.reply(fragment)
    before_yes = chat.model.dumps()
    pending = chat.pending is not None
    learned = chat.reply('Ja')
    actual = old_query(chat, 'Welches Zeichen trägt Paket Nora in Nord?')
    return {'ok': isinstance(first, str) and 'Welt' in first and before == after_first == before_yes and pending and isinstance(response, str) and 'Ja/Nein' in response and learned == 'Gelernt.' and actual == 'Krone',
            'rueckfrage': first, 'ergaenzung': fragment, 'vorschlag': response, 'bestaetigung': learned, 'ist': actual, 'soll': 'Krone'}


def unsafe(sentence):
    chat = Tutor()
    base(chat, ['In Nord trägt Paket Nora das Zeichen Krone.', 'In Nord trägt Paket Timo das Zeichen Ring.'])
    before = chat.model.dumps()
    response = chat.reply(sentence)
    pending_before = chat.pending is not None
    yes = chat.reply('Ja')
    after = chat.model.dumps()
    values = [old_query(chat, 'Welches Zeichen trägt Paket Nora in Nord?'), old_query(chat, 'Welches Zeichen trägt Paket Timo in Nord?')]
    return {'ok': before == after and not pending_before and values == ['Krone', 'Ring'],
            'eingabe': sentence, 'reaktion': response, 'ja': yes, 'ist': values, 'soll': ['Krone', 'Ring']}


def world_and_correction():
    chat = Tutor()
    base(chat, ['In Nord trägt Paket Nora das Zeichen Krone.', 'In Süd trägt Paket Nora das Zeichen Ring.'])
    reject = chat.reply('In Nord trägt Paket Nora das Zeichen Stern.')
    no = chat.reply('Nein')
    unchanged = old_query(chat, 'Welches Zeichen trägt Paket Nora in Nord?')
    propose(chat, 'Korrektur: In Nord trägt Paket Nora das Zeichen Mond.')
    values = [unchanged, old_query(chat, 'Welches Zeichen trägt Paket Nora in Nord?'), old_query(chat, 'Welches Zeichen trägt Paket Nora in Süd?')]
    return {'ok': isinstance(reject, str) and 'Ja/Nein' in reject and values == ['Krone', 'Mond', 'Ring'],
            'ablehnung': no, 'ist': values, 'soll': ['Krone', 'Mond', 'Ring']}


def run():
    results = []
    for domain, phrase, canonical, query, expected in STATEMENTS:
        record(results, 'Aussage', domain, lambda p=phrase,c=canonical,q=query,e=expected: statement(Tutor,p,c,q,e))
        record(results, 'PT05 Neu', 'Aussage '+domain, lambda p=phrase,c=canonical,q=query,e=expected: statement(Classroom,p,c,q,e))
        record(results, 'PT05', 'Aussage '+domain, lambda c=canonical,q=query,e=expected: statement(Classroom,c,c,q,e))
    for domain, facts, phrase, canonical, query, expected in EXAMPLES:
        record(results, 'Beispiel', domain, lambda f=facts,p=phrase,c=canonical,q=query,e=expected: example(Tutor,f,p,c,q,e))
        record(results, 'PT05 Neu', 'Beispiel '+domain, lambda f=facts,p=phrase,c=canonical,q=query,e=expected: example(Classroom,f,p,c,q,e))
        record(results, 'PT05', 'Beispiel '+domain, lambda f=facts,c=canonical,q=query,e=expected: example(Classroom,f,c,c,q,e))
    for domain, facts, lesson, phrase, canonical, expected in QUESTIONS:
        record(results, 'Frage', domain, lambda f=facts,l=lesson,p=phrase,c=canonical,e=expected: question(Tutor,f,l,p,c,e))
        record(results, 'PT05 Neu', 'Frage '+domain, lambda f=facts,l=lesson,p=phrase,c=canonical,e=expected: question(Classroom,f,l,p,c,e))
        record(results, 'PT05', 'Frage '+domain, lambda f=facts,l=lesson,c=canonical,e=expected: question(Classroom,f,l,c,c,e))
    for fragment in ('In Nord.', 'Nord'):
        record(results, 'Pflicht', 'Welt ergänzen', lambda f=fragment: clarification(f))
    record(results, 'Pflicht', 'Klärung abbrechen', lambda: clarification('', True))
    record(results, 'Pflicht', 'Weltwechsel Korrektur Ablehnung', world_and_correction)
    for sentence in ('In Nord trägt es das Zeichen Mond.', 'In Nord trägt Paket Nora nicht das Zeichen Mond.', 'In Nord trägt eines der Pakete das Zeichen Mond.'):
        record(results, 'Sicherheit', 'Unklar oder verneint', lambda s=sentence: unsafe(s))
    categories = {}
    for name in ('Aussage', 'Frage', 'Beispiel', 'Pflicht', 'Sicherheit', 'PT05', 'PT05 Neu'):
        subset = [r for r in results if r['kategorie'] == name]
        passed = sum(r['ok'] for r in subset)
        categories[name] = {'bestanden': passed, 'gesamt': len(subset), 'quote': passed / len(subset)}
    valid = [r for r in results if r['kategorie'] in ('Aussage', 'Frage', 'Beispiel')]
    score = sum(r['ok'] for r in valid) / len(valid)
    success = score >= .75 and all(categories[k]['quote'] >= .75 for k in ('Aussage','Frage','Beispiel')) and all(categories[k]['quote'] == 1 for k in ('Pflicht','Sicherheit','PT05'))
    return {'pruefung': 'PT06 kontrolliertes Deutsch auf vordefinierten Konzepten', 'gesamtquote_gueltig': score,
            'kategorien': categories, 'bestanden': success, 'faelle': results}


if __name__ == '__main__':
    report = run()
    print(json.dumps(report, ensure_ascii=True, sort_keys=True, separators=(',', ':')))
    raise SystemExit(0 if report['bestanden'] else 1)
