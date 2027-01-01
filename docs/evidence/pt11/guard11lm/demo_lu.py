"""One-shot admission and revocation after saving and restoring a local register."""
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import demo_lr as lab
from vibeweights import ledger11ls as ls
from vibeweights.admit11lt import supported


def run():
    x, bank, queries = lab.example()
    pairs = lab.lg.links(x[:,:6],bank)['latest']
    chosen = supported(x[:,:6],bank,pairs)
    if chosen.tolist()!=[2,0,1]:
        raise ArithmeticError('Unvollständige Aufnahme.')
    state = lab.Ledger.start(x[:,:6],lab.SPACE)
    impulse = lab.lg.impulse(x[:,:6],bank,chosen)
    for k in (1,2):
        part = impulse*0
        part[:,k] = impulse[:,k]
        state = state.apply(lab.Upgrade(str(k),1,part),lab.SPACE)
    saved = ls.dump(state)
    del state, bank, part, impulse
    restored = ls.load(saved,lab.SPACE)
    for block in lab.np.split(x[:,6:],10,axis=1):
        restored = restored.advance(block)
    for origin, expected in ((None,[0,1,2]),('1',[0,0,2]),('2',[0,0,0])):
        if origin is not None:
            restored = ls.load(ls.dump(restored.revoke(origin)),lab.SPACE)
        answer,ties = lab.predict(queries,restored.student().heads()[1])
        if ties or answer.tolist()!=expected:
            raise ArithmeticError('Unerwartete Antwort nach Wiederaufnahme.')
        print('Aktive Beiträge',len(restored.active),'· Treffer',sum(i==a for i,a in enumerate(expected)))
    print('OK. Zwei Anteile einer künstlichen Quelle einzeln nach dem Laden entfernt.')


if __name__ == '__main__':
    run()
