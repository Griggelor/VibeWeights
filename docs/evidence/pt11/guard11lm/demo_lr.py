"""Zwei künstliche Upgrades, isolierter LP-Neustart und späterer Einzelwiderruf."""
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[4]
sys.path[:0] = [str(ROOT/'src'), str(ROOT)]
for key in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS'):
    os.environ[key] = '1'

import numpy as np
from docs.evidence.pt11.peer11kx.demo_li import example
from scripts import prior11lg as trial
from vibeweights import compact11lp as lp, prior11lg as lg
from vibeweights.portable11jo import predict
from vibeweights.retention11lm import Guard
from vibeweights.upgrades11lo import Ledger, Upgrade

SPACE = 'LI-Signale/128/012'


def transfers(initial, bank):
    # The two synthetic offers differ in which direction can be matched.
    for name, missing, expected in [('A', 1, [-1, 0, -1]), ('B', 0, [-1, -1, 1])]:
        offer = bank.copy()
        offer[missing] = 0
        offer[missing, 12+missing] = 32768
        selected = lg.links(initial, offer)['selected']
        if selected.tolist() != expected:
            raise ArithmeticError('Abweichende Geberzeile.')
        yield Upgrade(name, 1, lg.impulse(initial, offer, selected))


def restart(packet):
    # A fresh process receives only the LP student, never the source registry.
    script = """
import sys
sys.path.insert(0, sys.argv[1])
from vibeweights.compact11lp import load
sys.stdout.buffer.write(load(sys.stdin.buffer.read()).dump())
"""
    with TemporaryDirectory() as work:
        result = subprocess.run([sys.executable, '-I', '-B', '-W', 'error', '-c', script,
                                 str(ROOT/'src')], input=packet, stdout=subprocess.PIPE,
                                cwd=work, check=True, timeout=30)
    return lg.Student.load(result.stdout)


def feedback(questions, heads):
    # Two distinct cue intensities. Only the first set receives feedback.
    lesson, probe = questions.copy(), questions.copy()
    lesson[:, 0], probe[:, 0] = 300, 275
    learner = Guard(heads[0])
    before = learner.predict(lesson, *heads)['takeLearn']
    learner.teach(0, lesson, *heads, np.arange(3))
    control = Guard(heads[0]).predict(probe, *heads)['takeLearn']
    learned = learner.predict(probe, *heads)['takeLearn']
    if (before.tolist() != [0, 0, 0] or control.tolist() != [0, 0, 0]
            or learned.tolist() != [0, 1, 2]):
        raise ArithmeticError('Unerwartete Entscheidung nach der Rückmeldung.')
    print('3. Bei unveränderten Gewichten löst die Auswahl auf neuen Signalen '
          'ohne Rückmeldung 1 von 3 Aufgaben, nach einer aufgelösten Lektion 3 von 3.')


def run():
    x, bank, questions = example()
    initial = x[:, :6]
    a, b = transfers(initial, bank)
    ledger = Ledger.start(initial, SPACE).apply(a, SPACE).apply(b, SPACE)
    del bank
    original = ledger.student()
    if x[:, :, 6:9].any() or not original.signed[[7, 8], 1].any(axis=1).all():
        raise ArithmeticError('Keine getrennten Gebermerkmale.')
    print('1. Zwei Quellen steuern je eine Gewichtsrichtung bei.')
    packet = lp.dump(original)
    detached = restart(packet)
    if detached.dump() != original.dump():
        raise ArithmeticError('LP-Neustart verändert die Statistik.')
    print(f'2. Ein neuer Prozess stellt beide Lernspuren aus {len(packet)} Bytes '
          'ohne Geber und ohne Register wieder her.')
    feedback(questions, detached.heads())
    for lesson in np.split(x[:, 6:], 10, axis=1):
        detached = detached.advance(lesson)
        ledger = ledger.advance(lesson)
        if not np.array_equal(detached.heads(), ledger.student().heads()):
            raise ArithmeticError('Getrenntes Weiterlernen weicht vom Register ab.')
    only_b = ledger.revoke('A')
    own = only_b.revoke('B')
    terms = np.stack((np.zeros_like(b.delta), b.delta), axis=1)
    if (not np.array_equal(only_b.student().heads(), trial.dual(x, terms))
            or own.local.dump() != detached.withdraw().dump()
            or not np.array_equal(own.student().heads()[1], trial.kl.teach(x))):
        raise ArithmeticError('Widerruf weicht von vollständiger Neulehre ab.')
    print('4. Nach zehn weiteren Lektionen und schrittweisem Entzug')
    for label, student, expected in [('A und B', detached, [0, 1, 2]),
                                     ('nur B', only_b.student(), [0, 0, 2]),
                                     ('rein lokal', own.student(), [0, 0, 0])]:
        answers, ties = predict(questions, student.heads()[1])
        if answers.tolist() != expected or ties:
            raise ArithmeticError('Falsche Wirkung des Widerrufs.')
        hits = int((answers == np.arange(3)).sum())
        print(f'   {label} · {hits} von 3 Antworten richtig.')
    print('Das getrennte Register erlaubt den Entzug von A und danach B. '
          'Beide Ergebnisse stimmen mit der Neulehre überein.')
    print('OK. Künstliche Funktionsprobe. Frühere Kopien bleiben nutzbar.')


if __name__ == '__main__':
    run()
