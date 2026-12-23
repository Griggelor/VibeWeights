"""Ask for numerical demonstrations and remember the inferred routes, without exam feedback."""
from pathlib import Path
import argparse
import json
import numpy as np
from worksheet11aw import exam,HERE, SEEDS, Pupil, Leaves, require, good, basis, read, write, seal
from paper11aw import TASKS, sheet,N
from vibeweights.sheet11aw import scan,recognize,similarity

TEXTS=[
 'Zähle die beiden vorderen Mengen zusammen|Wie viele Dinge sind es insgesamt',
 'Ziehe die zweite Menge von der ersten ab|Was bleibt von der ersten Anzahl nach Abzug der zweiten',
 'Bestimme die Stückzahl in gleich großen Packungen|Multipliziere vorne die zwei Zahlen miteinander',
 'Vergrößere die erste Zahl auf das Doppelte|Addiere den Startwert zu sich selbst',
 'Was ist der Mittelwert der drei Messungen|Drei Noten zählen gleich viel, wie lautet der Schnitt',
 'Alle vier Seiten des rechteckigen Beets werden eingezäunt|Wie lang ist der Rand dieser rechteckigen Fläche',
 'Welchen Flächeninhalt besitzt das dreieckige Segel|Halbiere das Produkt von Grundseite und Höhe',
 'Wie viele Kilometer schafft der Wagen pro Stunde|Gesucht ist das mittlere Tempo für die ganze Strecke',
 'Setze die letzte Zahl in das quadratische Polynom ein|Bestimme die Höhe der Parabel an dieser Stelle',
 'Welche Steigung hat der Graph im letzten Punkt|Differenziere die quadratische Funktion an der angegebenen Stelle',
 'Integriere die lineare Funktion zwischen null und der Obergrenze|Wie groß ist die Fläche unter dem Geradenstück ab null',
 'Addiere die Produkte entsprechender Komponenten der beiden Vektoren|Was liefert die skalare Multiplikation der Vektoren',
 'Welchen Wert hat die Determinante des Zahlenquadrats|Finde den orientierten Flächeninhalt des aufgespannten Parallelogramms',
 'Ermittle die Spur dieser quadratischen Matrix|Bilde die Summe der beiden Zahlen auf der Hauptdiagonale',
 'Welcher Überschuss ergibt sich nach den Fixkosten|Was bleibt der Firma vom Erlös nach allen Kosten',
 'Wie oft wird der innere Befehl in der Dreiecksschleife ausgeführt|Summiere alle natürlichen Zahlen bis zum ersten Feld',
 'Zwei Platten liegen nebeneinander, wie groß ist ihre Fläche|Addiere die beiden Rechteckflächen',
 'Zum Warenwert kommen Porto und eine Bearbeitungsgebühr|Welchen Betrag bezahle ich mit beiden Versandkosten',
 'Beide Bilder brauchen einen Rahmen, berechne die gesamte Leistenlänge|Wie lang sind die Ränder der beiden Rechtecke zusammen',
 'Bestimme die quadrierte Entfernung der Punkte|Was ist das Quadrat des Abstands in der Ebene',
 'Alle sechs Seiten der Schachtel werden beklebt, wie viel Papier wird benötigt|Welche Oberfläche hat dieser Quader',
 'Jeden der vier Messwerte quadrieren und die Ergebnisse addieren|Bilde die Quadratsumme aus allen Feldern',
 'Zum Einkauf kommt Pfand und ein Rabatt geht ab|Was zeigt der Kassenbon nach allen Zu- und Abschlägen',
 'Für zwei Bahnen Stoff wird zusätzlich Verschnitt eingeplant|Wie viel Fläche brauchen beide Stoffstreifen plus Reserve',
 'Wie viele Meter Rahmen braucht man für drei gleiche Bilder|Bestimme die Länge aller Kanten von drei identischen Rechtecken',
 'Zwei Posten auf dem Kassenbon werden zum halben Preis verkauft|Beide Artikel kosten heute die Hälfte des normalen Gesamtbetrags',
 'Ein Fahrzeug startet mit Vorsprung und fährt zwei Abschnitte mit konstantem Tempo|Berechne die Gesamtstrecke nach beiden Fahrzeiten samt Anfangsstrecke',
 'Quadriere den Unterschied zwischen den zwei Paarsummen|Erst beide Paare addieren, dann die Differenz zum Quadrat nehmen',
 'Das Volumen einer Schachtel bei verdoppelter Höhe wird gesucht|Eine Kiste wird doppelt so hoch, wie viel passt danach hinein',
 'Ein Theater verkauft an zwei Abenden Karten und bezahlt den Saal|Welcher Betrag bleibt von den Eintrittsgeldern nach Abzug der Hallenmiete']
QUERIES=[q for row in TEXTS for q in row.split('|')]


def future(d):
    # Independent layouts, test characters and number combinations. Text supplied separately.
    rng=np.random.default_rng(4307)
    ids=np.repeat(np.arange(N),256)
    variants=np.tile(np.repeat([0,1],128),N)
    order=rng.permutation(len(ids))
    ids,variants=ids[order],variants[order]
    observed=[]
    truth=[]
    for j in range(0,len(ids),64):
        (page,refs,_),teacher=sheet(d,rng,'querbeet',True,ids[j:j+64],variants[j:j+64])
        ink,valid=scan(page,refs)
        observed.append((np.rint(ink*255).astype(np.uint8),valid))
        truth.append(teacher['y'])
    undo=order.argsort()
    return np.vstack([v[0] for v in observed])[undo],np.concatenate([v[1] for v in observed])[undo],np.concatenate(truth)[undo]


def probe(book,pool):
    # Prefer inputs that separate the largest number of distinct numerical answers.
    values=basis(pool)@book.w.T
    z=np.sort(values,axis=1)
    distance=np.diff(z,axis=1)
    size=1+(distance>.001).sum(axis=1)
    return int(size.argmax()),values


def ask(book,pool,seed):
    baseline,confidence=map(np.asarray,zip(*(book.route(s) for s in QUERIES)))
    selected=np.argsort(confidence,kind='stable')[:12]
    best,values=probe(book,pool)
    scores=np.zeros((len(QUERIES),len(book.w)))
    for i,q in enumerate(QUERIES):
        for s,op in book.cues.items():
            scores[i,op]=max(scores[i,op],similarity(q,s))

    def solve(ids,draw):
        chosen=baseline.copy()
        log=[]
        for i,k in zip(ids,draw):
            # Teacher sees the question and returns only a scalar.
            y=float(TASKS[i//2][3](*pool[k]))
            matches=np.flatnonzero(good(values[k],y))
            if len(matches):
                chosen[i]=matches[scores[i,matches].argmax()]
            log.append(dict(question=QUERIES[i],x=pool[k].tolist(),y=y,options=len(matches),op=int(chosen[i])))
        return chosen,log

    smart=np.full(12,best)
    picked,log=solve(selected,smart)
    routes={'none':[baseline],'chosen':[picked],'random_text':[],'random_numbers':[],'random_both':[]}
    rng=np.random.default_rng([seed,1351])
    for _ in range(32):
        ids=rng.choice(len(QUERIES),size=12,replace=False)
        draws=rng.integers(len(pool),size=12)
        for key,which,numbers in [('random_text',ids,smart),('random_numbers',selected,draws),('random_both',ids,draws)]:
            routes[key].append(solve(which,numbers)[0])
    return log,routes


def exercise(p,pack):
    require(len(TEXTS)==N and len(set(QUERIES))==2*N and not set(QUERIES).intersection(p.book.cues),'phrases')
    before=seal(*p.export())
    log,routes=ask(p.book,p.bank.images.boards[0],p.seed)
    ink,valid,y=pack
    x=np.vstack([recognize(p.hand,b).argmax(2)+1 for b in np.array_split(ink,30)]).astype(float)
    all_answers=basis(x)@p.book.w.T
    def grade(ops):
        op=np.repeat(ops,128)
        return int((valid&(op>=0)&good(all_answers[np.arange(len(y)),op],y)).sum())
    scores={name:[grade(v) for v in variants] for name,variants in routes.items()}
    require(seal(*p.export())==before,'exam mutated model')
    return dict(seed=p.seed,parent=before,lesson=log,n=len(y),scores=scores)


def learn(root,bank,i,state):
    r=json.loads((HERE/f'{SEEDS[i]}-free-16384.json').read_text())
    return Pupil.restore(root,i,bank,state/r['file'],r['token'])


def apply_lesson(p,r):
    require(seal(*p.export())==r['parent'],'wrong learner')
    for row in r['lesson']:
        if row['op']>=0:
            p.book.notes[row['question']]=row['op']


if __name__=='__main__':
    a=argparse.ArgumentParser()
    for arg in ('root','bank','state'):
        a.add_argument(arg,type=Path)
    a.add_argument('--record',action='store_true')
    opt=a.parse_args()
    bank=Leaves(opt.root,opt.bank,json.loads((HERE/'leaves.json').read_text()))
    pack=future(bank.images)
    for i,seed in enumerate(SEEDS):
        p=learn(opt.root,bank,i,opt.state)
        r=exercise(p,pack)
        apply_lesson(p,r)
        r['extended']=seal(*p.export())
        folder=opt.state
        stored=folder/f'{seed}-dialog.npz'
        if opt.record:
            require(write(stored,*p.export())==r['extended'],'write mismatch')
        q=Pupil.restore(opt.root,i,bank,stored,r['extended'])
        ref=json.loads((HERE/f'{seed}-free-16384.json').read_text())
        require(exam(q)==ref['exam'],'side effect on earlier worksheet answers')
        ink,valid,y=pack
        ops=np.repeat([q.book.route(c)[0] for c in QUERIES],128)
        x=np.vstack([recognize(q.hand,b).argmax(2)+1 for b in np.array_split(ink,30)]).astype(float)
        require(int((valid&good(q.book.solve(ops,x),y)).sum())==r['scores']['chosen'][0],'stored route drift')
        for _ in range(32):
            q.step()
            p.step()
        r['next']=seal(*q.export())
        require(r['next']==seal(*p.export()),'dialog continuation drift')
        print(seed,{k:round(np.mean(s),1) for k,s in r['scores'].items()},flush=True)
        name='dialog'+str(seed)+'.json'
        if opt.record:
            (opt.state/name).write_text(json.dumps(r,ensure_ascii=False,indent=1)+'\n')
        else:
            require(json.loads((HERE/name).read_text())==r,'dialog drift')
