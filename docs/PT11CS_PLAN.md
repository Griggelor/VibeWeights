# PT11CS · Vorab festgelegte Wortprobe für R2

Geprüft wird, ob ein eigener kleiner Klassifikationskopf aus geerbten
Wortvektoren die Richtung unbekannter Signalwörter eines **vorgegebenen**
Themas erkennt. Unbekannt bedeutet hier ausschließlich dem Kopf beim Fit
vorenthalten. Die Wörter können dem Spender aus seinem Vortraining bekannt
sein. Es gibt keine Satzlogik, Themenwahl, Tokenvorhersage oder vollständige
Qwen-Schicht. Die Probe ändert keine produktiven Köpfe.

## Fester Datenstand vor dem ersten Lauf

| Thema | Pol | Fit | Zurückgehalten |
| --- | --- | --- | --- |
| temperature | − | cold chilly freezing icy | frigid cool wintry |
| temperature | + | hot warm boiling scorching | torrid sweltering heated |
| speed | − | slow sluggish gradual leisurely | plodding unhurried crawling |
| speed | + | fast quick rapid swift | speedy brisk hasty |
| size | − | tiny small little miniature | minuscule petite compact |
| size | + | large big huge giant | massive immense enormous |
| volume | − | quiet soft silent faint | hushed muted subdued |
| volume | + | loud noisy booming deafening | blaring thunderous raucous |

Jedes der 56 verschiedenen Wörter wird genau einmal kleingeschrieben ohne
Leerzeichen in alphabetischer Reihenfolge eingebettet. Die Merkmalsrechnung
erhält weder Thema noch Pol noch Fit-Zugehörigkeit. Der Aufrufer mittelt die
Tokenvektoren. Der externe R2-MLP L00 einschließlich Router und gemeinsamem
Zweig erhält einmal alle 56 auf RMS 1 skalierten FP32-Zeilen. Nullvektoren
bleiben null. Keine schichtübergreifende Normalisierung und kein Training
des Spenders.

## Vergleich und Auswertung

Pro Thema wird aus je vier Fit-Wörtern pro Pol der Mittelwert ihrer
L2-normalisierten Merkmale gebildet. Die höhere Kosinusähnlichkeit zum
jeweiligen Schwerpunkt entscheidet. Die Kopfrechnung verwendet FP64.
Bei einem Abstand bis 1e-10 oder zwei gleichen Punktwerten enthält sich der Kopf.
Ein Nullschwerpunkt liefert Punktwert null.

* Wortidentität und Häufigkeiten von Zeichen-Bi- und Trigrammen mit
  Wortgrenzen dienen als einfache Vergleichsmerkmale.
* Geprüft werden die ursprüngliche Einbettung, MLP(x) und x + MLP(x) mit
  identischer Kopfregel. Zusätzlich bleibt der auf Einbettungen trainierte
  alte Kopf bei beiden Transformationen unverändert. Als Themenkontrolle
  wird der jeweils vorherige Kopf zyklisch auf das nächste Thema angewandt.
* Für jeden neuronalen Pfad werden 64 Kontrollläufe mit NumPy PCG64,
  Startwert 1103, ausgewertet. Innerhalb jedes Themas werden Zuordnungen
  zwischen Wörtern und Vektoren getrennt für Fit und Test permutiert.
  Die Reihenfolge der Permutationen ist für alle Pfade dieselbe.
* Bei vertauschter Polzuordnung im Fit muss jede Entscheidung ihr Vorzeichen
  wechseln und jede Enthaltung erhalten bleiben. Diese Kontrolle erhöht
  den Nenner nicht.

Gezählt werden Treffer und Enthaltungen unter **24 Testwörtern**, zusätzlich
Treffer je Thema in Tabellenreihenfolge. Für Vergleiche erhält eine Enthaltung
einen halben Punkt. Die Permutationskontrolle liefert Mittelwert und empirisches
95-Prozent-Quantil (höherer Beobachtungswert). Ein positives Signal erfordert
mehr Punkte als beide einfachen Baselines und das jeweilige Kontrollquantil.
Ein zusätzlicher MLP-Nutzen erfordert darüber hinaus mehr Punkte als die
ursprüngliche Einbettung. Beide MLP-Pfade werden getrennt berichtet.
Die kleinen handverlesenen Wortgruppen und mehrere Vergleiche lassen keine
allgemeine Signifikanz- oder Logikaussage zu. Einzelne mehrdeutige Wörter
werden nach Einsicht in die Messung nicht entfernt.
