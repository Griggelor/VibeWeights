"""Teaching generators and disjoint exams. Only cues, inputs and worked targets are taught."""
import re
import numpy as np
from vibeweights.campus11au import basis, Function

# Two training prompts, one previously unseen wording and a teacher-only target.
TOPICS = {
'1-2': [
 ('Anzahl insgesamt plus','Mengen zusammen addieren','Wie viele zusammen insgesamt',lambda a,b,c,d:a+b),
 ('Anzahl übrig minus','Rest nach Abzug','Wie viele bleiben übrig',lambda a,b,c,d:a-b),
 ('Gleich große Gruppen mal','Gruppen zusammen multiplizieren','Wie viele in allen Gruppen',lambda a,b,c,d:a*b),
 ('Anzahl verdoppeln','Doppelte Menge','Wie viel ist das Doppelte',lambda a,b,c,d:2*a)],
'3-4': [
 ('Rechteck Fläche','Flächeninhalt Rechteck','Fläche eines rechteckigen Gartens',lambda a,b,c,d:a*b),
 ('Rechteck Umfang','Randlänge Rechteck','Umfang einer rechteckigen Wiese',lambda a,b,c,d:2*(a+b)),
 ('Stunden Minuten umrechnen','Zeit in Minuten insgesamt','Dauer aus Stunden und Minuten',lambda a,b,c,d:60*a+b),
 ('Rückgeld Einkauf Stückpreis','Rest nach Kauf mehrerer Stücke','Wie viel Rückgeld nach dem Kauf',lambda a,b,c,d:a-b*c)],
'5-6': [
 ('Bruch Dezimalwert','Zähler durch Nenner','Dezimalwert eines Bruchs',lambda a,b,c,d:a/b),
 ('Prozentwert Grundwert','Anteil Prozent','Welcher Anteil ergibt sich in Prozent vom Grundwert',lambda a,b,c,d:a*b/100),
 ('Mittelwert drei Werte','Durchschnitt dreier Zahlen','Durchschnitt von drei Werten',lambda a,b,c,d:(a+b+c)/3),
 ('Karte Maßstab Strecke','Entfernung aus Kartenlänge','Welche Entfernung entspricht der Karte',lambda a,b,c,d:a*b)],
'7-8': [
 ('Geschwindigkeit Weg Zeit','Tempo aus Strecke und Dauer','Tempo aus Weg und Dauer',lambda a,b,c,d:a/b),
 ('Dichte Masse Volumen','Masse je Volumen','Dichte des Körpers',lambda a,b,c,d:a/b),
 ('Lineare Funktion Wert','Gerade Steigung Achsenabschnitt Auswertung','Funktionswert auf einer Geraden',lambda a,b,c,d:a*b+c),
 ('Dreieck Fläche Grundseite Höhe','Flächeninhalt Dreieck','Dreieck mit bekannter Höhe und Grundseite',lambda a,b,c,d:a*b/2)],
'9-10': [
 ('Quadratische Funktion Wert','Parabel auswerten Koeffizienten','Wert der Parabel an einer Stelle',lambda a,b,c,d:a*d*d+b*d+c),
 ('Elektrische Leistung Spannung Strom','Leistung aus Volt Ampere','Leistung des elektrischen Geräts',lambda a,b,c,d:a*b),
 ('Freier Fall Strecke','Fallhöhe aus Beschleunigung Zeit','Weg beim freien Fallen',lambda a,b,c,d:.5*a*b*b),
 ('Zinseszins zwei Jahre','Kapital nach zwei Zinsperioden','Endkapital nach zwei Jahren',lambda a,b,c,d:a*(1+b/100)**2)],
'oberstufe': [
 ('Ableitung Parabel Stelle','Tangentensteigung quadratisch','Lokale Steigung einer Parabel',lambda a,b,c,d:2*a*d+b),
 ('Integral Gerade ab Null','Bestimmtes Integral linear','Fläche unter der Geraden ab Null',lambda a,b,c,d:a*d*d/2+b*d),
 ('Skalarprodukt zwei Vektoren','Inneres Produkt Vektoren','Skalarprodukt in der Ebene',lambda a,b,c,d:a*c+b*d),
 ('Wahrscheinlichkeit unabhängiger Schnitt','Zwei unabhängige Ereignisse gemeinsam Prozent','Beide Ereignisse in Prozent',lambda a,b,c,d:a*b/100)],
'mathematik': [
 ('Determinante Matrix zwei','Orientierter Flächenfaktor Matrix','Determinante einer zweireihigen Matrix',lambda a,b,c,d:a*d-b*c),
 ('Spur Matrix','Summe Diagonale Matrix','Wert der Spur',lambda a,b,c,d:a+d),
 ('Norm Quadrat Vektor','Quadratische euklidische Länge','Länge eines Vektors zum Quadrat',lambda a,b,c,d:a*a+b*b+c*c),
 ('Richtungsableitung Produkt','Differenzial Produktfunktion Richtung','Ableitung eines Produkts entlang einer Richtung',lambda a,b,c,d:b*c+a*d)],
'informatik': [
 ('Schleife dreifach verschachtelt','Iterationen drei Schleifen','Zahl der Durchläufe dreier Schleifen',lambda a,b,c,d:a*b*c),
 ('Dreiecksschleife Aufrufe','Iterationen eins bis n','Wie viele Aufrufe einer Dreiecksschleife',lambda a,b,c,d:a*(a+1)/2),
 ('Speicher Matrix Bytes','Bytes für Zeilen Spalten Element','Speicherbedarf einer Matrix in Bytes',lambda a,b,c,d:a*b*c),
 ('Index Zeilenordnung','Adresse Zeile Spaltenzahl Spalte','Linearer Index eines Feldelements',lambda a,b,c,d:a*b+c)],
'volkswirtschaft': [
 ('Gewinn Preis Menge Fixkosten','Überschuss Erlös variable Stückkosten Fixkosten','Gewinn eines Unternehmens nach Kosten',lambda a,b,c,d:(a-b)*c-d),
 ('Grenzkosten quadratisch','Zusatzkosten Ableitung Kostenfunktion','Grenzkosten am Produktionspunkt',lambda a,b,c,d:2*a*d+b),
 ('Umsatz lineare Nachfrage','Erlös Preis Absatzfunktion','Umsatz mit fallender Nachfrage',lambda a,b,c,d:d*(a-b*d)),
 ('Konsumentenrente Dreieck','Rente Nachfrage Höchstpreis Marktpreis Menge','Konsumentenrente am Markt',lambda a,b,c,d:.5*(a-b)*c)],
'physik': [
 ('Kinetische Energie Masse Tempo','Bewegungsenergie Geschwindigkeit Masse','Kinetische Energie eines Körpers',lambda a,b,c,d:.5*a*b*b),
 ('Impuls vor Stoß','Impuls Masse Geschwindigkeit','Linearer Impuls eines Körpers',lambda a,b,c,d:a*b),
 ('Potentielle Energie Höhe','Lageenergie Masse Schwerefeld Höhe','Energie im Schwerefeld',lambda a,b,c,d:a*b*c),
 ('Federenergie Auslenkung','Spannenergie Federkonstante Weg','Energie in einer Feder',lambda a,b,c,d:.5*a*b*b)]
}


def cases(topic, index, rng, count, test=False):
    a,b,c,d = rng.integers(1,11 if topic=='1-2' else 41,size=(4,count)).astype(float)
    if test:
        a+=10 if topic=='1-2' else 40
    if topic=='1-2' and index==1:
        a+=b
    if topic=='3-4' and index==3:
        a+=b*c
    if topic=='volkswirtschaft' and index==2:
        a+=b*d
    if topic=='volkswirtschaft' and index==3:
        a+=b
    y=TOPICS[topic][index][3](a,b,c,d)
    return np.column_stack((a,b,c,d)),y


def words(s):
    return set(re.findall('[a-zäöüß]+',s.casefold()))


class Arithmetic:
    """The teacher supplies workshop membership during practice only."""
    def __init__(self):
        self.models={}
        self.cues={}

    def route(self,phrase):
        tokens=words(phrase)
        score={k:max((len(tokens & words(p))/np.sqrt(len(words(p))) for p in v),default=0.)
               for k,v in self.cues.items()}
        best=max(score.values(),default=0.)
        wins=[k for k,v in score.items() if v==best and v>0]
        return wins[0] if len(wins)==1 else None

    def predict(self,key,x):
        if key is None or key not in self.models:
            return np.full(len(x),np.nan)
        return basis(x)@self.models[key].w

    def teach(self,key,cue,x,y):
        z=basis(x)
        if key not in self.models:
            self.models[key]=Function(z.shape[1])
            self.cues[key]=[]
        if cue not in self.cues[key]:
            self.cues[key].append(cue)
        self.models[key].learn(z,y)

    def practice(self,topic,visit,seed):
        rng=np.random.default_rng([seed,visit,9123,list(TOPICS).index(topic)])
        index=int(rng.integers(len(TOPICS[topic])))
        key=f'{topic}.{index}'
        cue=TOPICS[topic][index][rng.integers(2)]
        x,y=cases(topic,index,rng,64)
        pred=self.predict(self.route(cue),x)
        loss=1-float(np.isclose(pred,y,atol=1.e-5,rtol=1.e-6).mean())
        self.teach(key,cue,x,y)
        return loss

    def test(self,seed,topic):
        rows=[]
        for i,task in enumerate(TOPICS[topic]):
            rng=np.random.default_rng([seed,90200,list(TOPICS).index(topic),i])
            x,y=cases(topic,i,rng,256,True)
            keys=[f'{topic}.{i}',self.route(task[0]),self.route(task[2])]
            counts=[int(np.isclose(self.predict(k,x),y,atol=1.e-5,rtol=1.e-6).sum()) for k in keys]
            rows.append([*counts,int(keys[-1] is None)*len(y)])
        return np.sum(rows,axis=0).tolist()
