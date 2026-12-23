"""Worksheet environment. Draw full pages. Only pixels and questions cross the interface."""
from functools import lru_cache
import numpy as np
from boards11av import BY_NAME
from continue11av import MORE

# Four prompts for mixed study and three never used for teaching. No grouping is sent.
FRESH={
 'rand':('Rahmen um drei gleiche Rechtecke|Gesamter Rand dreier gleicher Rechtecke|Dreimal den Rechteckumfang bestimmen|Leisten für drei gleich große Rahmen',
         'Wie lang sind die Leisten für drei gleiche Rahmen|Umfang aller drei Rechtecke|Was misst der Rand dreier identischer Tafeln',
         lambda a,b,c,d:6*(a+b)),
 'preis':('Zwei Waren mit jeweils eigenem Stückpreis nach Halbierung|Halbe Kosten beider Einkäufe mit getrennten Stückpreisen|Zwei Rechnungspositionen zum halben Preis bezahlen|Kaufbetrag zweier Waren halbieren',
          'Was kosten beide Waren zusammen zum halben Preis|Halbierter Gesamtbetrag der zwei Rechnungspositionen|Wie viel zahlen wir für beide Einkäufe nach Halbierung',
          lambda a,b,c,d:(a*b+c*d)/2),
 'weg':('Gesamtweg mit Anfangsstrecke und zwei Fahrzeiten bei gleichem Tempo|Startweg plus Geschwindigkeit mal Summe der Zeiten|Anfangsstrecke und zwei Fahrabschnitte addieren|Zurückgelegter Weg mit Startvorsprung',
        'Welcher Weg ergibt sich mit Startvorsprung|Gesamtweg bei gleichem Tempo für beide Zeiten|Ermittle die Strecke samt Startweg',
        lambda a,b,c,d:a+b*(c+d)),
 'delta':('Quadrat der Differenz beider Summen|Abweichung der zwei Paarsummen quadrieren|Quadratische Differenz zweier Summen|Paarsummen voneinander abziehen und quadrieren',
          'Wie groß ist die quadrierte Differenz der Summen|Berechne die Abweichung der Paarsummen zum Quadrat|Finde das Quadrat nach Abzug der zweiten Summe',
          lambda a,b,c,d:(a+b-c-d)**2),
 'schachtel':('Schachtelvolumen nach Verdoppelung der Höhe|Rauminhalt einer Kiste mit doppelter Höhe|Doppeltes Volumen des Quaders|Zweifacher Rauminhalt der Schachtel',
              'Wie groß ist das doppelte Volumen der Kiste|Rauminhalt nach Verdoppelung der Höhe|Bestimme für diese Schachtel den zweifachen Inhalt',
              lambda a,b,c,d:2*a*b*c),
 'erlös':('Einnahmen beider Tage mit gemeinsamem Eintrittspreis abzüglich Miete|Ticketpreis mal Besucher beider Tage minus Saalmiete|Überschuss des Theaters nach Miete|Eintrittsgelder beider Tage nach Mietabzug',
          'Was bleibt dem Theater nach der Saalmiete|Berechne die Eintrittsgelder abzüglich Miete|Wie hoch ist der Überschuss aus den Tickets beider Tage',
          lambda a,b,c,d:a*(b+c)-d)
}
# Alternate phrasings for every previous family. No previous exam cue becomes teaching data.
ALTERNATE=[
 'Beide Anzahlen zusammenzählen','Wie viel bleibt beim Subtrahieren','Wieviel ergibt das Produkt der beiden ersten Zahlen',
 'Nimm die erste Menge zweimal','Drei Zahlen im Durchschnitt','Umzäunung eines rechteckigen Feldes',
 'Bestimme den Flächeninhalt des Dreiecks','Welche Strecke ergibt sich je Zeiteinheit',
 'Quadratische Funktion am letzten Argument auswerten','Bestimme die Steigung des Graphen der Parabel',
 'Welchen Inhalt schließt die Gerade ab Null ein','Wie lautet das innere Produkt beider Zeilen',
 'Wie lautet die Determinante der Matrix','Addiere die Diagonaleinträge der Matrix',
 'Erlös nach Abzug sämtlicher Kosten','Anzahl der Schleifenaufrufe der Dreiecksschleife',
 'Addiere den Flächeninhalt beider Platten','Was ist der Bestellwert mit Versand und Gebühr',
 'Wie viel Rand benötigen zwei Bilderrahmen','Finde den quadrierten Abstand beider Punkte',
 'Oberflächeninhalt des Quaders','Errechne die Summe der vier quadrierten Messwerte',
 'Der Kaufbetrag mit Rabatt und Pfand wird gesucht','Wie viel Stoff samt Verschnitt wird benötigt']
TASKS=[(k,v[1].split('|'),v[2].split('|'),v[3]) for k,v in BY_NAME.items()]
TASKS.extend((k,*v) for k,v in MORE.items())
TASKS=[(k,t,e+[a],f) for (k,t,e,f),a in zip(TASKS,ALTERNATE,strict=True)]
OLD=len(TASKS)
TASKS.extend((k,t.split('|'),e.split('|'),f) for k,(t,e,f) in FRESH.items())
ROWS=('erste','zweite','dritte','vierte')
N=len(TASKS)
# Lesson choices change relative frequencies but every block remains mixed.
OFFERS={'schule':list(range(8)), 'analyse':list(range(8,16)),
        'alltag':list(range(16,24)), 'werkstatt':list(range(24,N)), 'querbeet':list(range(N))}


def draw(rng,bank,x,test):
    labels=x.astype(int)
    sizes=np.array([len(g) for g in bank.pool[test]])
    indices=rng.integers(sizes[labels])+np.r_[0,np.cumsum(sizes)[:-1]][labels]
    return np.rint(bank.pictures[test][bank.lookup[test][indices]]*255).astype(np.uint8)


def render(rng,ink,mark,test):
    n=len(ink)//4
    page=np.zeros((n,122,166),np.uint8)
    # Different spacing, offsets and leading in the exam. No boxes accompany the page.
    top=np.cumsum(rng.integers(24 if test else 21,29 if test else 26,(n,4)),1)-19
    left=np.cumsum(rng.integers(21 if test else 18,27 if test else 24,(n,4,6)),2)-16
    left+=rng.integers(0,6 if test else 15,(n,4,1))
    yy=top[:,:,None]+rng.integers(0,3,size=left.shape)
    xx=left
    b=np.arange(n)[:,None,None]
    page[b[...,None,None],yy[...,None,None]+np.arange(14)[:,None],xx[...,None,None]+np.arange(14)]=ink.reshape(n,4,6,14,14)
    # A thin underline is visible in the raster only. Separate intensity from handwriting.
    page[b[...,None],top[:,:,None,None]+17,xx[...,None]+np.arange(1,13)]=mark.reshape(n,4,6,1)*np.uint8(255)
    return page




def sheet(bank,rng,offer,test=False,ids=None,variation=None):
    if ids is None:
        ids=rng.integers(N,size=64)
        where=rng.random(64)<.55
        ids[where]=rng.choice(OFFERS[offer],size=where.sum())
    n=len(ids)
    which=rng.integers(3,size=n) if variation is None else variation
    cues=[TASKS[k][1+int(test)][j] for k,j in zip(ids,which)]
    if not test:
        cues=[str(rng.choice(TASKS[k][1])) for k in ids]
    other=[str(rng.choice(TASKS[k][1])) for k in ids]
    pool=bank.boards[int(test)]
    x=pool[rng.integers(len(pool),size=n)]
    y=np.array([TASKS[k][3](*v) for k,v in zip(ids,x)])
    row=rng.random((n//4,4)).argsort(1).ravel()
    target=np.arange(n)//4*4+row
    cols=rng.random((n,6)).argsort(1)[:,:4]
    byline=rng.random(n)<.5
    cols[byline]=np.sort(cols[byline],1)
    allx=rng.integers(1,10,(n,6))
    allx[target[:,None],cols]=x
    marks=np.zeros_like(allx,dtype=np.uint8)
    marks[target[:,None],cols]=byline[:,None]
    ink=draw(rng,bank,allx,int(test))
    pages=render(rng,ink,marks,test)
    refs=[ROWS[j]+' Zeile, '+('unterstrichen' if flag else 'Felder '+' '.join(str(v+1) for v in loc))
          for j,flag,loc in zip(row,byline,cols)]
    second=draw(rng,bank,x,int(test))
    return (pages,refs,cues),dict(x=x,y=y,ids=ids,second=second,other=other,byline=byline)
