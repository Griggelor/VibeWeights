"""Frozen independent PT06 holdout. Run only after the test design is fixed."""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from vibeweights.link_chat import Classroom
from vibeweights.dialogue06 import Tutor

UNKNOWN = 'Unbekannt.'
PACKAGE = [
    'In Nord trägt Paket Mira das Zeichen Stern.', 'In Nord hat Paket Mira die Farbe Rot.',
    'In Nord führt Stern im Standardversand nach Berlin.', 'In Nord führt Stern im Expressversand nach Köln.',
    'In Nord führt Rot im Standardversand nach Bonn.', 'In Nord führt Rot im Expressversand nach Mainz.',
    'In Nord trägt Paket Luna das Zeichen Mond.', 'In Nord hat Paket Luna die Farbe Blau.',
    'In Nord führt Mond im Standardversand nach Kiel.', 'In Nord führt Mond im Expressversand nach Dresden.',
    'In Nord führt Blau im Standardversand nach Ulm.', 'In Nord führt Blau im Expressversand nach Trier.',
]
ANIMAL = [
    'In Wald hat Tier Fina das Futter Heu.', 'In Wald hat Tier Fina das Spielzeug Ball.',
    'In Wald führt Heu am Morgen zu Anna.', 'In Wald führt Heu am Abend zu Erik.',
    'In Wald führt Ball am Morgen zu Ida.', 'In Wald führt Ball am Abend zu Finn.',
    'In Wald hat Tier Lilo das Futter Klee.', 'In Wald hat Tier Lilo das Spielzeug Seil.',
    'In Wald führt Klee am Morgen zu Emma.', 'In Wald führt Klee am Abend zu Paul.',
    'In Wald führt Seil am Morgen zu Tina.', 'In Wald führt Seil am Abend zu Hugo.',
]
# Each tuple: domain, new wording, PT05 equivalent, old query, exact result.
STATEMENTS = [
 ('Paket','Das Zeichen von Paket Mira ist in Nord Stern.','In Nord trägt Paket Mira das Zeichen Stern.','Welches Zeichen trägt Paket Mira in Nord?','Stern'),
 ('Paket','Paket Mira hat in Nord die Farbe Rot.','In Nord hat Paket Mira die Farbe Rot.','Welche Farbe hat Paket Mira in Nord?','Rot'),
 ('Paket','Im Standardversand führt Stern in Nord nach Berlin.','In Nord führt Stern im Standardversand nach Berlin.','Wohin führt Stern im Standardversand in Nord?','Berlin'),
 ('Paket','Bitte, in Nord führt Stern im Expressversand nach Köln.','In Nord führt Stern im Expressversand nach Köln.','Wohin führt Stern im Expressversand in Nord?','Köln'),
 ('Tier','Das Futter von Tier Fina ist in Wald Heu.','In Wald hat Tier Fina das Futter Heu.','Was frisst Tier Fina in Wald?','Heu'),
 ('Tier','Tier Fina hat in Wald das Spielzeug Ball.','In Wald hat Tier Fina das Spielzeug Ball.','Womit spielt Tier Fina in Wald?','Ball'),
 ('Tier','Am Morgen führt Heu in Wald zu Anna.','In Wald führt Heu am Morgen zu Anna.','Wohin führt Heu am Morgen in Wald?','Anna'),
 ('Tier','Bitte, in Wald führt Ball am Abend zu Finn.','In Wald führt Ball am Abend zu Finn.','Wohin führt Ball am Abend in Wald?','Finn'),
]
# Different learned targets select each of the four possible paths, then test another entity.
EXAMPLES = [
 ('Paket','Beispiel: Das Paket Mira geht in Nord nach Berlin.','Beispiel: In Nord geht Paket Mira nach Berlin.','Wohin geht Paket Luna in Nord?','Kiel'),
 ('Paket','Als Beispiel geht in Nord Paket Mira nach Köln.','Beispiel: In Nord geht Paket Mira nach Köln.','Wohin geht Paket Luna in Nord?','Dresden'),
 ('Paket','Beispiel: Nach Bonn geht Paket Mira in Nord.','Beispiel: In Nord geht Paket Mira nach Bonn.','Wohin geht Paket Luna in Nord?','Ulm'),
 ('Paket','Bitte lerne als Beispiel: In Nord geht Paket Mira nach Mainz.','Beispiel: In Nord geht Paket Mira nach Mainz.','Wohin geht Paket Luna in Nord?','Trier'),
 ('Tier','Beispiel: Das Tier Fina wird in Wald von Anna betreut.','Beispiel: In Wald betreut Anna das Tier Fina.','Wer betreut Tier Lilo in Wald?','Emma'),
 ('Tier','Als Beispiel betreut Erik in Wald das Tier Fina.','Beispiel: In Wald betreut Erik das Tier Fina.','Wer betreut Tier Lilo in Wald?','Paul'),
 ('Tier','Beispiel: In Wald wird das Tier Fina von Ida betreut.','Beispiel: In Wald betreut Ida das Tier Fina.','Wer betreut Tier Lilo in Wald?','Tina'),
 ('Tier','Bitte lerne als Beispiel: In Wald betreut Finn das Tier Fina.','Beispiel: In Wald betreut Finn das Tier Fina.','Wer betreut Tier Lilo in Wald?','Hugo'),
]
# Canonical lesson and question make each expected inference independently reproducible.
QUESTIONS = [
 ('Paket','Wohin geht das Paket Luna in Nord?','Beispiel: In Nord geht Paket Mira nach Berlin.','Wohin geht Paket Luna in Nord?','Kiel'),
 ('Paket','In Nord, wohin geht Paket Luna?','Beispiel: In Nord geht Paket Mira nach Köln.','Wohin geht Paket Luna in Nord?','Dresden'),
 ('Paket','Bitte sage mir, wohin Paket Luna in Nord geht.','Beispiel: In Nord geht Paket Mira nach Bonn.','Wohin geht Paket Luna in Nord?','Ulm'),
 ('Paket','An welchen Ort geht das Paket Luna in Nord?','Beispiel: In Nord geht Paket Mira nach Mainz.','Wohin geht Paket Luna in Nord?','Trier'),
 ('Tier','Wer kümmert sich in Wald um Tier Lilo?','Beispiel: In Wald betreut Anna das Tier Fina.','Wer betreut Tier Lilo in Wald?','Emma'),
 ('Tier','In Wald, wer betreut Tier Lilo?','Beispiel: In Wald betreut Erik das Tier Fina.','Wer betreut Tier Lilo in Wald?','Paul'),
 ('Tier','Bitte sage mir, wer das Tier Lilo in Wald betreut.','Beispiel: In Wald betreut Ida das Tier Fina.','Wer betreut Tier Lilo in Wald?','Tina'),
 ('Tier','Von wem wird Tier Lilo in Wald betreut?','Beispiel: In Wald betreut Finn das Tier Fina.','Wer betreut Tier Lilo in Wald?','Hugo'),
]


def teach(chat, sentence, trace):
    proposal = chat.reply(sentence)
    trace.append({'eingabe': sentence, 'antwort': proposal, 'pending': chat.pending is not None})
    if not isinstance(proposal, str) or 'Ja/Nein' not in proposal or chat.pending is None:
        raise AssertionError('Vorschlag mit Ja/Nein und pending erwartet')
    reply = chat.reply('Ja')
    trace.append({'eingabe': 'Ja', 'antwort': reply, 'pending': chat.pending is not None})
    if reply != 'Gelernt.':
        raise AssertionError('Gelernt. erwartet')


def query(chat, sentence, trace):
    result = chat.reply(sentence)
    trace.append({'eingabe': sentence, 'antwort': result})
    return result


def run_case(kind, row, baseline):
    domain, phrase, canonical, question, expected = row
    result = {'kategorie': 'PT05' if baseline else kind, 'domaene': domain,
              'eingabe': phrase, 'pt05_referenz': canonical,
              'prueffrage': question, 'soll': expected, 'ist': None, 'ablauf': [], 'ok': False}
    trace = result['ablauf']
    try:
        chat = Classroom() if baseline else Tutor()
        if kind in ('Beispiel', 'Frage'):
            for fact in PACKAGE if domain == 'Paket' else ANIMAL:
                teach(chat, fact, trace)
        if kind == 'Aussage':
            teach(chat, canonical if baseline else phrase, trace)
        elif kind == 'Beispiel':
            teach(chat, canonical if baseline else phrase, trace)
        else:
            teach(chat, canonical, trace)
        # PT05 classroom queries directly against the same state to verify semantics.
        text = (question if baseline or kind != 'Frage' else phrase)
        actual = query(chat if baseline or kind == 'Frage' else Classroom(model=chat.model), text, trace)
        result['ist'] = actual
        result['ok'] = actual == expected
    except Exception as exc:
        result['fehler'] = f'{type(exc).__name__}: {exc}'
    return result


def safety():
    result = {'kategorie': 'Sicherheit', 'domaene': 'Paket', 'fall': 'Klärung, Abbruch, Negation, Bezug und Weltwechsel',
              'pt05_referenz': ['In Nord trägt Paket Mira das Zeichen Stern.', 'In Wald trägt Paket Mira das Zeichen Mond.', 'Welches Zeichen trägt Paket Mira in Nord?', 'Welches Zeichen trägt Paket Mira in Wald?'],
              'soll': 'Klärung vor Änderung; Abbruch und unsichere Eingaben ändern nichts; Welten bleiben getrennt',
              'ist': [], 'ok': False}
    log = result['ist']
    try:
        chat = Tutor()
        original = chat.model.dumps()
        first = query(chat, 'Paket Mira trägt das Zeichen Stern.', log)
        assert isinstance(first, str) and 'Welt' in first and chat.model.dumps() == original
        response = query(chat, 'Nord', log)
        assert isinstance(response, str) and 'Ja/Nein' in response and chat.pending is not None and chat.model.dumps() == original
        query(chat, 'Nein', log)
        query(chat, 'Ja', log)
        assert chat.pending is None and chat.model.dumps() == original
        first = query(chat, 'Paket Mira trägt das Zeichen Stern.', log)
        assert isinstance(first, str) and 'Welt' in first
        response = query(chat, 'In Nord.', log)
        assert isinstance(response, str) and 'Ja/Nein' in response and chat.pending is not None and chat.model.dumps() == original
        assert query(chat, 'Ja', log) == 'Gelernt.'
        teach(chat, 'In Wald trägt Paket Mira das Zeichen Mond.', log)
        for text in ('In Nord trägt Paket Mira nicht das Zeichen Ring.', 'In Wald trägt es das Zeichen Ring.', 'In Nord trägt eines der Pakete das Zeichen Ring.'):
            before = chat.model.dumps()
            query(chat, text, log)
            assert chat.pending is None
            query(chat, 'Ja', log)
            assert chat.model.dumps() == before and chat.pending is None
        old = Classroom(model=chat.model)
        assert query(old, 'Welches Zeichen trägt Paket Mira in Nord?', log) == 'Stern'
        assert query(old, 'Welches Zeichen trägt Paket Mira in Wald?', log) == 'Mond'
        result['ok'] = True
    except Exception as exc:
        result['fehler'] = f'{type(exc).__name__}: {exc}'
    return result


def run():
    cases = []
    for kind, rows in (('Aussage', STATEMENTS), ('Beispiel', EXAMPLES), ('Frage', QUESTIONS)):
        for row in rows:
            cases.append(run_case(kind, row, False))
            cases.append(run_case(kind, row, True))
    cases.append(safety())
    counts = {}
    for category in ('Aussage', 'Beispiel', 'Frage', 'Sicherheit', 'PT05'):
        subset = [c for c in cases if c['kategorie'] == category]
        passed = sum(c['ok'] for c in subset)
        counts[category] = {'bestanden': passed, 'gesamt': len(subset), 'quote': passed / len(subset)}
    valid = [c for c in cases if c['kategorie'] in ('Aussage', 'Beispiel', 'Frage')]
    score = sum(c['ok'] for c in valid) / len(valid)
    passed = score >= .75 and all(counts[k]['quote'] >= .75 for k in ('Aussage', 'Beispiel', 'Frage')) and all(counts[k]['quote'] == 1 for k in ('Sicherheit', 'PT05'))
    return {'pruefung': 'PT06 unabhängiger Holdout', 'gesamtquote_gueltig': score, 'kategorien': counts,
            'schwellen': {'gesamt': .75, 'je_kategorie': .75, 'pflicht_sicherheit': 1.0, 'pt05': 1.0}, 'bestanden': passed, 'faelle': cases}


if __name__ == '__main__':
    report = run()
    print(json.dumps(report, ensure_ascii=True, sort_keys=True, separators=(',', ':')))
    raise SystemExit(0 if report['bestanden'] else 1)
