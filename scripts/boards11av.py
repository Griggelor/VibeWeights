"""Numerical teachers. Each exercise has several descriptions and an unseen pair."""
import numpy as np

# Training and exam language are disjoint. No labels or numbers are encoded in images
# other than the actual operand glyphs. All rows use the same distribution of fields.
SCHOOL={
 'grundschule': [
  ('gesamt','Mengen zusammen addieren|Summe der beiden ersten Felder|Anzahl insgesamt','Wie viel kommt beim Addieren insgesamt heraus|Finde die Summe aus den ersten beiden Werten',lambda a,b,c,d:a+b),
  ('rest','Rest nach Abzug|Zweite Zahl abziehen|Differenz der ersten beiden Werte','Was bleibt nach dem Abziehen übrig|Bilde die Differenz der beiden ersten Zahlen',lambda a,b,c,d:a-b),
  ('gruppen','Produkt zweier Zahlen|Anzahl in gleich großen Gruppen|Erste Zahl mit zweiter multiplizieren','Wie viele Stücke enthalten die Gruppen zusammen|Multipliziere die beiden ersten Einträge',lambda a,b,c,d:a*b),
  ('doppelt','Erste Menge verdoppeln|Doppelte Anzahl|Zweimal der erste Wert','Wie viel ist das Doppelte der Startzahl|Verdopple den ersten Eintrag',lambda a,b,c,d:2*a)],
 'mittelstufe': [
  ('mittel','Mittelwert der ersten drei Zahlen|Durchschnitt von drei Werten|Arithmetisches Mittel','Berechne den durchschnittlichen Wert der drei Zahlen|Was ist das Mittel der ersten drei Einträge',lambda a,b,c,d:(a+b+c)/3),
  ('umfang','Umfang Rechteck|Länge des Randes eines Rechtecks|Zaun um rechteckigen Garten','Welchen Umfang hat der Garten|Wie lang ist der gesamte Zaun um das Rechteck',lambda a,b,c,d:2*(a+b)),
  ('dreieck','Fläche eines Dreiecks|Dreiecksfläche bei Grundseite und Höhe|Halbes Produkt aus Grundlinie und Höhe','Wie groß ist die Fläche des Dreiecks|Bestimme die Dreiecksfläche',lambda a,b,c,d:a*b/2),
  ('tempo','Tempo aus Strecke und Zeit|Geschwindigkeit auf der Strecke|Strecke durch Zeit teilen','Wie schnell war die Fahrt im Durchschnitt|Bestimme die Geschwindigkeit bei gegebener Fahrzeit',lambda a,b,c,d:a/b)],
 'oberstufe': [
  ('parabel','Wert der quadratischen Funktion|Parabel an der Stelle im letzten Feld|Funktionswert bei drei Koeffizienten','Werte die Parabel an der angegebenen Stelle aus|Welchen Funktionswert hat der quadratische Ausdruck',lambda a,b,c,d:a*d*d+b*d+c),
  ('steigung','Steigung der Parabel|Ableitung der quadratischen Funktion|Tangentensteigung am letzten Wert','Berechne die Steigung der Tangente|Wie groß ist die Ableitung an dieser Stelle',lambda a,b,c,d:2*a*d+b),
  ('integral','Integral der Geraden ab Null|Fläche unter der linearen Funktion|Bestimmtes Integral einer Geraden','Integriere die Gerade vom Ursprung bis zum letzten Wert|Bestimme das Integral ab dem Nullpunkt',lambda a,b,c,d:a*d*d/2+b*d),
  ('skalar','Skalarprodukt der beiden Vektoren|Inneres Produkt zweier Vektoren|Paarweise Produkte der Vektorkomponenten addieren','Finde das Skalarprodukt dieser Zeilen|Wie groß ist das innere Produkt',lambda a,b,c,d:a*c+b*d)],
 'studium': [
  ('det','Determinante der Matrix|Orientierter Flächenfaktor|Hauptdiagonale malnehmen und Nebenprodukt abziehen','Berechne die Determinante der Tafel|Welchen orientierten Flächenfaktor hat die Abbildung',lambda a,b,c,d:a*d-b*c),
  ('spur','Spur der Matrix|Summe auf der Diagonalen|Diagonaleinträge addieren','Wie groß ist die Spur dieser Tabelle|Ermittle die Summe der Diagonalelemente',lambda a,b,c,d:a+d),
  ('gewinn','Gewinn nach Kosten|Erlös abzüglich variabler und fixer Kosten|Überschuss des Unternehmens','Welcher Gewinn bleibt dem Betrieb|Berechne den Überschuss nach Abzug aller Kosten',lambda a,b,c,d:(a-b)*c-d),
  ('schleife','Durchläufe einer Dreiecksschleife|Dreieckszahl für den ersten Eintrag|Schleifenaufrufe bis zur ersten Zahl','Wie oft läuft die Dreiecksschleife insgesamt|Finde die passende Dreieckszahl',lambda a,b,c,d:a*(a+1)/2)],
 'werkstatt': [
  ('platten','Flächen beider Rechtecke zusammen|Gesamtfläche zweier Platten|Flächen der zwei Platten addieren','Welche Gesamtfläche haben beide Platten|Wie groß sind die zwei Rechtecke zusammen',lambda a,b,c,d:a*b+c*d),
  ('versand','Preis mal Stückzahl plus Porto und Gebühr|Bestellwert inklusive Versand und Gebühr|Warenwert mit Porto und Gebühr summieren','Wie viel kostet die Bestellung mit Versand und Gebühr|Welcher Betrag ergibt sich einschließlich Porto und Gebühr',lambda a,b,c,d:a*b+c+d),
  ('rahmen','Umfang beider Rahmen addieren|Gesamtlänge für zwei Rahmen|Randlängen von zwei Rechtecken zusammen','Wie viel Leiste brauchen beide Rahmen insgesamt|Berechne die Gesamtlänge der beiden Ränder',lambda a,b,c,d:2*(a+b+c+d)),
  ('abstand','Abstandsquadrat zwischen zwei Punkten|Quadrat der Entfernung in der Ebene|Quadratische Distanz der Punkte','Welches Abstandsquadrat haben diese Punkte|Quadriere die Distanz der zwei Positionen',lambda a,b,c,d:(a-c)**2+(b-d)**2)]
}
# These families are never offered by the agenda. Reveal a solved lesson only on copies.
UNSEEN={
 'wasser':lambda a,b,c,d:a*b*c+d,
 'preise':lambda a,b,c,d:a*b-c*d,
 'bilanz':lambda a,b,c,d:a+b+c-d,
 'mischung':lambda a,b,c,d:(a+b)*(c+d)
}
LESSONS=['det','spur','skalar']
BY_NAME={item[0]:item for rows in SCHOOL.values() for item in rows}


def answers(name,x):
    return (BY_NAME[name][3] if name in BY_NAME else UNSEEN[name])(*x.T)


def prompts(name,exam):
    return BY_NAME[name][1+int(exam)].split('|')


def combinations():
    x=np.indices((9,)*4).reshape(4,-1).T.astype(float)+1.
    order=np.random.default_rng(11621).permutation(len(x))
    return x[order[1536:]],x[order[:1536]]
