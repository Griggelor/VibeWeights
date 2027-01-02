"""Replay in memory without the prospective examiner, masks or reference file."""
from pathlib import Path
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from traum import read
from vibeweights.dream_cycle import Lesson
from vibeweights.dream_offline import Experience, rehearse
from vibeweights.dream_search import START


def history(pair):
    pool, rows = pair
    return Experience(tuple(pool), tuple(map(tuple, rows)))


def night():
    data = read('Erfahrungen64.json')
    lessons = [history(pair) for pair in data['lessons']]
    result = rehearse(lessons, data['bank'], 6401)
    log = ['N64B | 16 Lernverläufe, je 16 Beobachtungen und 8 spätere Antworten.',
           'Jede Generation behält vier Eltern und erzeugt vier neue Programme.']
    for i, (scores, errors, parents, children) in enumerate(result.generations, 1):
        leader = parents[0]
        log.append(f'Generation {i} | bestes Programm {" → ".join(leader)} '
                   f'({dict(scores)[leader]}/128 Fehler) | gewählte Vorschläge {errors}/128 Fehler')
        log.append('  Neu | ' + ' · '.join(' → '.join(p) for p in children))
    old, new = result.validation
    log.append(f'{result.proposals} Programmaufrufe und {result.steps} einzelne Operationen.')
    log.append(f'Acht getrennte Prüfverläufe | feste Programme {old}/64 Fehler | neue {new}/64 Fehler')
    log.append('Freigabe im Versuch. Die neuen Programme machen weniger Fehler.'
               if result.released != START else 'Keine Freigabe. Die festen Programme bleiben.')
    log.append('Das Ergebnis gilt für diese Verläufe. Das Paket bleibt unverändert.')
    return dict(log=log, learned=vars(result))


def demo(i):
    title, pair = read('Uebungen64.json')[i]
    practice = history(pair)
    lesson = Lesson(practice.pool, read('Erfahrungen64.json')['bank'], 6401+i, START)
    log = [f'N64A | Übungsaufgabe {i+1} | {title}']
    for j, (x, y) in enumerate(practice.rows, 1):
        if lesson.issue() != x:
            raise ValueError('unexpected question')
        lesson.reply(x,y)
        stage = 'Lernen' if j <= 16 else 'Widerspruch' if j <= 20 else 'Kontrolle'
        log.append(f'{j:2} | {stage} | {x} → {y}')
        if j == 16:
            dream = lesson.dream
            log.append(f'Traum | {dream.size} verschiedene Vorschläge | '
                       f'Programm {" → ".join(START[dream.best[2]])} steht fest.')
    r = lesson.result()
    log.append(f'Kontrollfehler | lokal {r.checks[0]}/4 | Traum {r.checks[1]}/4')
    log.append('Auswahl nach 24 Antworten | ' + ('Traum' if r.adopted else 'lokales Wachstum'))
    return dict(log=log)


if __name__ == '__main__':
    if sys.argv[1:] == ['nacht']:
        print(json.dumps(night()))
    elif len(sys.argv) == 3 and sys.argv[1] == 'demo' and 1 <= int(sys.argv[2]) <= 24:
        print(json.dumps(demo(int(sys.argv[2])-1)))
    else:
        raise ValueError('invalid command')
