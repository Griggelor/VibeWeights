# PT11LL · Was aus den 19 frühen Reparaturen wird

[Plan](PT11LL_PLAN.md) · [Erster Lauf](https://github.com/Griggelor/VibeWeights/actions/runs/53040591138) · [Bytegleiche Wiederholung](https://github.com/Griggelor/VibeWeights/actions/runs/53040839595) · [Archiv](evidence/pt11/peer11kx/ll.json) · [Auswertung](evidence/pt11/peer11kx/transitions.py) · [Unabhängige Kontrolle](evidence/pt11/peer11kx/check_ll.py)

**Von 19 anfänglich reparierten Antworten bleibt bei voller Passung nach zehn eigenen Lektionen eine exklusiv richtig.** Auf 14 hat der lokale Kopf aufgeholt. In drei Fällen beantworten jetzt beide die Frage falsch. In einem Fall ist nur noch der lokale Kopf richtig. Es sind exakt dieselben 288 festen Fragen wie in [LJ](PT11LJ_RESULTS.md). Welche individuellen Eingaben zu einer Zelle gehören, wird nicht veröffentlicht.

## Beide Köpfe auf denselben Aufgaben

Jede Zeile enthält einen Ausgangszustand direkt nach einmaliger Übernahme. Die Spalten zeigen den gemeinsamen Endzustand. Die Aussage bezieht sich auf richtig oder falsch. Wenn beide falsch liegen, können sie unterschiedliche falsche Antworten geben.

| Anfang bei voller Passung | Beide falsch | Nur Übernahme richtig | Nur lokal richtig | Beide richtig | Summe |
|---|---:|---:|---:|---:|---:|
| Beide falsch | 99 | 2 | 1 | 43 | 145 |
| Nur Übernahme richtig | 3 | 1 | 1 | 14 | 19 |
| Nur lokal richtig | 3 | 0 | 2 | 3 | 8 |
| Beide richtig | 20 | 2 | 3 | 91 | 116 |
| Summe | 125 | 5 | 7 | 151 | 288 |

Von den fünf exklusiven Erfolgen am Schluss waren zwei anfangs beidseitige Fehler, zwei zuvor beidseitige Erfolge. In den letzten beiden Fällen verhindert der Beitrag einen Rückfall. Von den sieben exklusiven Schäden am Schluss bestehen zwei seit Beginn, fünf stammen aus anderen Ausgangslagen. Zwanzig ursprünglich beidseitig richtige Antworten sind in beiden Spuren falsch geworden. Die lokale Fortsetzung selbst verändert also bisherige Fähigkeiten. Eine neue Gewichtsquelle allein löst dieses Problem nicht. Die Tabelle vergleicht zwei Zeitpunkte. Sie beweist keine ununterbrochene Stabilität dazwischen.

Auch bei halb passenden Angeboten bleibt von 13 anfänglichen Reparaturen eine exklusiv, bei fremden von neun eine. Ob eine Übernahme den Lernprozess beschleunigt und ob sie dauerhaft eine neue Fähigkeit erschließt, sind getrennte Fragen.

## Belegte und neue Dimensionen

Von 2.048 Dimensionen belegen die Schulen nach den ersten 36 Beispielen 815, 826, 876, 836, 882 und 784. Die Trennung wird beim Start eingefroren. Erst den vollständigen Beitrag bilden und anschließend Teile davon auf null setzen. Die verbleibenden Werte werden unverändert in die Regression aufgenommen. Die abschließende Normalisierung des Kopfes bleibt in allen Verfahren identisch.

| Angebot und Zeitpunkt | Lokal | Ganzer Beitrag | Nur belegt | Nur unbelegt | Ganz minus belegt je Schule | Rest |
|---|---:|---:|---:|---:|---|---:|
| Ganz, laufend | 350 | 361 | 359 | 347 | 0, −1, +2, −1, +2, 0 | −2 |
| Ganz, Schluss | 158 | 156 | 157 | 157 | 0, 0, 0, −1, 0, 0 | −1 |
| Halb, laufend | 350 | 355 | 358 | 346 | −1, −2, −1, 0, +2, −1 | −5 |
| Halb, Schluss | 158 | 158 | 159 | 158 | 0, 0, 0, −1, 0, 0 | −1 |
| Fremd, laufend | 350 | 354 | 353 | 344 | 0, 0, −2, 0, +1, +2 | −2 |
| Fremd, Schluss | 158 | 156 | 156 | 158 | 0, 0, −1, 0, +1, 0 | −1 |

Der Anteil bisher unbelegter Dimensionen bringt bei voller Passung zwei laufende Treffer zusätzlich zu den belegten Dimensionen. Zwei Gruppen gewinnen und zwei verlieren. Die vorgegebene Hürde ist verfehlt. Die neue Information ist technisch nutzbar, wie die [künstliche Demo](PT11LI_RESULTS.md) zeigt. Die vorliegenden Sprachaufgaben belegen keinen stabilen Vorteil. Das ist kein Grund, bisher unbelegte Richtungen aus der Architektur zu entfernen.

## Kontrolle

18 isolierte Fortsetzungen mit vier Spuren an je elf Ständen. Die 792 Gewichte stimmen mit der unabhängigen Rechnung aus den Originalen überein. Alle 792 Kreuztabellen wurden neu rekonstruiert. Die 396 lokalen und vollständigen Referenzen stimmen zusätzlich mit LJ überein. Der Prüfer für die gespeicherten Tabellen kontrolliert Anfang, Ende, Summen, lokale Entwicklung und die Identität beider Referenzverfahren. Auch eine perfekte Übereinstimmung belegt keine Übertragbarkeit auf eine andere Sprache, einen anderen Merkmalsraum oder ein großes Modell.
