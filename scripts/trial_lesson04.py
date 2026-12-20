"""Deterministic, finite black-box trial for the PT04 classroom."""
from __future__ import annotations

import json
import os
from pathlib import Path
import random
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))

SEEDS = (17, 83, 211)
PACKAGES = ('Mira', 'Otto', 'Lena', 'Emil')
SIGNS = ('Stern', 'Mond', 'Blume', 'Wolke')
DESTINATIONS = ('Berlin', 'Bonn', 'Kiel', 'Mainz')
WORLDS = ('Nord', 'Süd')
UNKNOWN = 'Unbekannt.'


class Report:
    def __init__(self):
        self.counts = {'online': 0, 'kalt': 0, 'fehler': 0, 'kindprozesse': 0}
        self.failures = []

    def compare(self, phase, case, actual, expected):
        self.counts[phase] += 1
        if actual != expected:
            self.fail(case, f'erwartet {expected!r}, erhalten {actual!r}')

    def fail(self, case, detail):
        self.counts['fehler'] += 1
        if len(self.failures) < 12:
            self.failures.append({'fall': case, 'detail': str(detail)[:240]})

    def result(self):
        return {'pruefung': 'PT04', 'seeds': list(SEEDS), **self.counts,
                'bestanden': self.counts['fehler'] == 0, 'abweichungen': self.failures}


def cold(model, questions):
    """The subprocess gets only the model and questions, never expected answers."""
    with tempfile.TemporaryDirectory() as directory:
        path = Path(directory) / 'modell.bin'
        path.write_bytes(model)
        env = os.environ.copy()
        env['PYTHONPATH'] = str(ROOT / 'src') + os.pathsep + env.get('PYTHONPATH', '')
        env['PYTHONIOENCODING'] = 'utf-8'
        result = subprocess.run([sys.executable, '-m', 'vibeweights.lesson_chat', '--model', str(path)],
                                input=''.join(q + '\n' for q in questions),
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                encoding='utf-8', env=env, timeout=60, check=False)
        if result.returncode:
            raise RuntimeError(f'Kindprozess Status {result.returncode}: {result.stderr[:160]}')
        lines = result.stdout.splitlines()
        if len(lines) != len(questions):
            raise RuntimeError(f'Kindprozess lieferte {len(lines)} statt {len(questions)} Zeilen')
        return lines


def trial(seed, classroom, report):
    rng = random.Random(seed)
    signs = list(SIGNS)
    destinations = list(DESTINATIONS)
    rng.shuffle(signs)
    rng.shuffle(destinations)
    # Rotations ensure every corresponding mapping conflicts between worlds.
    mappings = {
        world: (signs[offset:] + signs[:offset], destinations[offset:] + destinations[:offset])
        for offset, world in enumerate(WORLDS)
    }
    def ask(question, answer, label):
        report.compare('online', f'{seed}: {label}', classroom.reply(question), answer)

    def change(sentence, decision='Ja'):
        classroom.reply(sentence)
        classroom.reply(decision)

    ask('Wohin geht Paket Mira in Nord?', UNKNOWN, 'leer')
    ask('Welches Zeichen trägt Paket Mira in Nord?', UNKNOWN, 'leer Zeichen')
    ask('Wohin gehen Pakete mit Stern in Nord?', UNKNOWN, 'leer Ziel')
    for index, world in enumerate(WORLDS):
        ss, ds = mappings[world]
        entries = [(f'Paket {p} hat in {world} das Zeichen {s}.')
                   for p, s in zip(PACKAGES, ss)]
        entries += [(f'Pakete mit {s} gehen nach {d} in {world}.')
                    for s, d in zip(SIGNS, ds)]
        if index:
            entries.reverse()
        for entry in entries:
            change(entry)

    def check_all(phase_questions):
        for world in WORLDS:
            ss, ds = mappings[world]
            routes = dict(zip(SIGNS, ds))
            for p, s in zip(PACKAGES, ss):
                phase_questions.extend([
                    (f'In {world}: Welches Zeichen trägt Paket {p}?', s),
                    (f'In {world}: Wohin geht Paket {p}?', routes[s]),
                ])
            for s, d in routes.items():
                phase_questions.append((f'In {world}: Wohin gehen Pakete mit {s}?', d))

    questions = []
    check_all(questions)
    for q, expected in questions:
        ask(q, expected, q)

    original = mappings['Nord'][0][0]
    replacement = mappings['Nord'][0][1]
    sign_question = 'Welches Zeichen hat Paket Mira in Nord?'
    change(f'In Nord trägt Paket Mira das Zeichen {replacement}.', 'Nein')
    ask(sign_question, original, 'abgelehnte Lehre')
    change('Vergiss das Zeichen von Paket Mira in Nord.', 'Nein')
    ask(sign_question, original, 'abgelehnter Widerruf')
    change(f'Korrektur: In Nord trägt Paket Mira das Zeichen {replacement}.')
    mappings['Nord'][0][0] = replacement
    ask(sign_question, replacement, 'Korrektur')
    change('Vergiss das Zeichen von Paket Mira in Nord.')
    ask(sign_question, UNKNOWN, 'Widerruf Zeichen')
    ask('Wohin geht Paket Mira in Nord?', UNKNOWN, 'fehlendes Zeichen')
    # Keep one sign but remove its route, to exercise the other missing premise.
    missing = mappings['Nord'][0][1]
    change(f'Vergiss das Ziel für {missing} in Nord.')
    ask(f'Wohin gehen Pakete mit {missing} in Nord?', UNKNOWN, 'Widerruf Ziel')
    ask('Wohin geht Paket Otto in Nord?', UNKNOWN, 'fehlendes Ziel')
    # Rebuild expected cold questions after the withdrawals.
    final = []
    for world in WORLDS:
        ss, ds = mappings[world]
        routes = dict(zip(SIGNS, ds))
        for p, s in zip(PACKAGES, ss):
            actual_sign = UNKNOWN if world == 'Nord' and p == 'Mira' else s
            dest = UNKNOWN if actual_sign == UNKNOWN or (world == 'Nord' and s == missing) else routes[s]
            final.extend([(f'Welches Zeichen hat Paket {p} in {world}?', actual_sign),
                          (f'Wohin geht Paket {p} in {world}?', dest)])
        for s, d in routes.items():
            final.append((f'Wohin gehen Pakete mit {s} in {world}?', UNKNOWN if world == 'Nord' and s == missing else d))
    for q, expected in final:
        ask(q, expected, 'Endzustand ' + q)
    report.counts['kindprozesse'] += 1
    answers = cold(classroom.model.dumps(), [q for q, _ in final])
    for (q, expected), actual in zip(final, answers):
        report.compare('kalt', f'{seed}: {q}', actual, expected)


def run():
    report = Report()
    try:
        from vibeweights.lesson_chat import Classroom
        for seed in SEEDS:
            trial(seed, Classroom(), report)
    except Exception as exc:
        report.fail('Ausführung', f'{type(exc).__name__}: {exc}')
    return report.result()


def main():
    result = run()
    print(json.dumps(result, ensure_ascii=False, sort_keys=True))
    return 0 if result['bestanden'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
