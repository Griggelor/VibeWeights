"""Direkte Gewichtsübernahme, Weiterlernen und Rücknahme an künstlichen Signalen."""
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[4]
sys.path[:0] = [str(ROOT/'src'), str(ROOT)]
for key in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS'):
    os.environ[key] = '1'

import numpy as np
from scripts import prior11lg as trial
from vibeweights import prior11lg as lg, cumulative11le as le, compact11lh as lh
from vibeweights.intent11jo import unit
from vibeweights.portable11jo import predict, pack


def example():
    # Three kinds of signals. Only the donor associates the third cue (6+k)
    # with a class. A weak cue for class 0 avoids accidental top-score ties.
    x = np.zeros((3,26,128), dtype=np.int64)
    rows = np.zeros((3,128), dtype=np.int64)
    questions = np.zeros_like(rows)
    for k in range(3):
        x[k,:,k] = np.arange(900,926)
        x[k,2:6,k] = 0
        x[k,2:6,0] = 120
        x[k,2:6,3+k] = np.arange(801,805)
        rows[k,[k,3+k,6+k]] = [8,18,18]
        questions[k,[0,6+k]] = [32,1024]
    return x, unit(rows)[[1,2,0]], questions


def run():
    x, bank, questions = example()
    initial = x[:,:6]
    selected = lg.links(initial,bank)['selected']
    if selected.tolist() != [-1,0,1] or x[:,:,6:9].any():
        raise ArithmeticError('Unerwartete Paarung oder vorweggenommene Prüfsignale.')
    term = lg.impulse(initial,bank,selected)
    state = lg.Student.start(initial,np.stack([np.zeros_like(term),term],axis=1))
    # Independent LE hard-label state. LH stores only occupied columns.
    local = le.State.start(initial,np.empty((0,*bank.shape),dtype=np.int64))
    compact = lh.load(lh.dump(lh.Compact.from_state(local)))
    if compact.expand().dump() != local.dump():
        raise ArithmeticError('Abweichender kompakter Eigenstand.')
    print('1. Drei Klassen, sechs eigene Beispiele je Klasse. Zwei Geberzeilen helfen im Vergleich.')
    print('2. Der Schüler übernimmt diese zwei Richtungen einmalig. Die lokale Spur bleibt getrennt.')
    del bank, term, initial, local
    # The LG worker receives only student statistics and the later lessons.
    retained = trial.detached(state,x[:,6:])
    clean = trial.detached(state.withdraw(),x[:,6:])
    print('3. Neustart ohne Geber. Beide Wege lernen zehn weitere Lektionen aus eigenen Beispielen.')
    for step, ((hard,active),(withdrawn,)) in enumerate(zip(retained,clean,strict=True)):
        n = 6+2*step
        if step:
            compact = compact.advance(x[:,n-2:n])
            state = state.advance(x[:,n-2:n])
        expected = pack(trial.kl.teach(x[:,:n]))
        if any(pack(w) != expected for w in (hard, withdrawn, state.withdraw().heads()[0],
                                                compact.expand().heads()[0])):
            raise ArithmeticError('Rücknahme weicht von rein lokaler Lehre ab.')
        if step in (0,10):
            scores = []
            for head, want in ((hard,[0,0,0]),(active,[0,1,2])):
                answers, ties = predict(questions,head)
                scores.append(int((answers == np.arange(len(questions))).sum()))
                if answers.tolist() != want or ties:
                    raise ArithmeticError('Unerwartete Antwort auf das künstliche Prüfsignal.')
            print(f'   Nach {step:2} weiteren Lektionen waren lokal {scores[0]} von 3 Antworten richtig, '
                  f'mit Übernahme {scores[1]} von 3.')
    print('4. Nach Rücknahme stimmen alle elf Köpfe bytegenau mit rein lokaler Neulehre überein.')
    print('OK. Die Beispiele prüfen den Ablauf. Sie belegen keinen allgemeinen Vorteil.')


if __name__ == '__main__':
    run()
