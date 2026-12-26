# PT11CB · Fakten wechseln und neue Befehlsfolgen ausführen

**Der konstruierte Kontrollfall gelingt.** Das Netz mit übernommenen Objektgewichten und eine einfache Tabelle lösen in beiden Reihen sämtliche 168.960 Aufgaben pro Reihe. Die vollständige sequenzielle Weiterbildung macht 267 bzw. 532 Fehler. Die Tabelle benötigt nur 104 Byte Zustandsdaten. Der Versuch belegt keinen Vorteil des Netzes gegenüber einer Tabelle.

[Vorabplan ab 441cc577](PT11CB_PLAN.md) · [Messdaten einschließlich aller Linien](evidence/pt11/chain11cb/chain.json) · [Netz und Steuerung](../src/vibeweights/chain11cb.py) · [Versuch](../scripts/chain11cb.py) · [Tests](../tests/test_chain11cb.py)

## Was neu ist

Anders als im Vergleich [PT11BZ](PT11BZ_PLAN.md) kam keine der vollständigen Befehlsfolgen im Training vor. Das Netz lernte jeweils einen Schritt. In der Prüfung führt eine feste Schleife nach dem ersten Schritt die eigene gewählte Position als explizite Eingabe zurück. Es gibt keine Korrektur von außen. Die Objektkennung steht im ersten Aufruf auch bei einer Gegenangabe zur Verfügung. Danach entfällt sie. Die beiden Operationen drehen die Position um eins bzw. tauschen 0 und 1. Ihre Reihenfolge kann das Ergebnis ändern.

Pro Start wurden 88 Folgen geprüft. Bei Länge 2 und 3 sind das alle zwei bzw. sechs gemischten Folgen, bei Länge 5, 8, 13 und 21 je 20. Jede Folge wird auf 48 Objekte angewendet, jeweils einmal mit Abruf und dreimal mit abweichender Vorgabe. Die Prüfungen desselben Netzes teilen Zustände, Endergebnisse und Übergänge. Die 168.960 Fälle je Reihe entsprechen zehn unabhängigen Starts. Das sind keine 168.960 unabhängigen Beobachtungen.

## Richtige Endpositionen

Die Zahlenpaare geben die Reihen ab Seed 32800 und 82800 an. P bezeichnet geschützte Objekte, A revidierte und B später neu gelernte. Die ersten drei Spalten prüfen ohne explizite Position. Rechts sind die drei Gegenangaben pro Objekt über alle Gruppen zusammengefasst.

| Verfahren | P / 14.080 | A / 14.080 | B / 14.080 | Gegenangaben / 126.720 |
|---|---:|---:|---:|---:|
| Unveränderter Gründer | 14.080 / 14.080 | 0 / 0 | 3.154 / 3.609 | 126.720 / 126.720 |
| Übernahme | 14.080 / 14.080 | 14.080 / 14.080 | 14.080 / 14.080 | 126.720 / 126.720 |
| Sequenzielles Vollmodell | 13.948 / 13.732 | 13.945 / 13.896 | 14.080 / 14.080 | 126.720 / 126.720 |
| Tabelle | 14.080 / 14.080 | 14.080 / 14.080 | 14.080 / 14.080 | 126.720 / 126.720 |
| Innerhalb von A und B um eine Zeile vertauscht | 14.080 / 14.080 | 2.728 / 2.728 | 2.552 / 3.168 | 126.720 / 126.720 |

Die Übernahme erreicht in jeder Gruppe, Angabeart und Länge 100 %. Der erste Schritt und das Endergebnis stimmen in jedem Fall mit der Lösung überein. Das Vollmodell verliert Treffer beim ersten Abruf. In allen sechs Längengruppen sind die Summen seiner richtigen ersten und letzten Antworten gleich. Die Gegenangaben gelingen schon dem Gründer, auch für B. Ihre Verarbeitung ist daher kein neu erworbener Effekt der Übernahme.

**Gegenproben.** Bei 76.560 bzw. 77.184 Aufgaben verändert eine Umkehrung der Folge die richtige Endposition. Die richtige Reihenfolge löst alle, die umgekehrte gegen das ursprüngliche Soll null. Die Teilmenge überschneidet sich mit der Tabelle oben. Kein einziger erster oder letzter Antwortwert auf P ändert sich durch Übernahme. Nach selektiver Rückkehr von A zum Gründer sind alle Gewichte bytegleich mit dem unabhängig entstandenen B-Zweig. Erste und letzte Antworten stimmen ebenfalls überein. Es wurde kein externes Journal und kein Prozessneustart geprüft.

## Aufwand und Aussagegrenzen

Der Gründer nutzt 352 Einzelbeispiele und 880 Adam-Schritte. Die Aktualisierungen für A und B umfassen jeweils 160 Beispiele und 400 Schritte. Das gilt auch für das sequenzielle Vollmodell. Die beiden getrennten Zweige beginnen beim Gründer, das sequenzielle Modell lernt B nach A. Beide nutzen je Gruppe denselben Zufallsstart für die Reihenfolge. Die Zweige berechnen volle Gradienten und setzen eingefrorene Parameter nach jedem Schritt zurück. Beim Empfänger genügen Kopien ohne neue Gradienten. Die Tabelle übernimmt beobachtete erste Antworten pro Objekt und Operation sowie acht explizite Übergänge. Bei Vorgabe nutzt sie die expliziten Übergänge. Die Vorrangregel ist dort vorgegeben.

| Messgröße je Start | Wert |
|---|---:|
| Netzparameter, 3.780 Werte in FP64 | 30.240 Byte |
| Zwei Pakete aus je 16 Zeilen und 16 Indizes | 16.416 Byte |
| Tabelle, INT8 | 104 Byte |
| CPU für Gründer, beide Zweige, Prüfung und Kopie der Zeilen | 166,75 / 160,07 / 0,34 ms |
| CPU für beide sequenziellen Aktualisierungen | 153,47 ms |
| CPU für Tabellenaufbau | 0,68 ms |
| CPU für 16.896 Folgen mit 184.704 Schritten, Übernahme / Vollmodell / Tabelle | 227,84 / 230,13 / 4,21 ms |

Zeiten sind Mediane der jeweiligen Prozess-CPU-Messung über 20 Starts auf der lokalen CPU, ohne Hardwarevergleich. Die Paketgröße ist eine **Untergrenze**. Das Tupel aus Indizes und Werten bindet weder Herkunft noch Revision. Die gemeinsame Basis ist nur durch den Versuchsaufbau gewährleistet. Fremde Pakete dürfen so nicht importiert werden. Kosten für sichere Verpackung, Transport, Energie und Spitzenspeicher sind offen. Die Rücknahme greift hier auf die behaltenen Gründerzeilen zurück.

Die Objektzeilen, ihre Gruppierung und der Steuerablauf sind absichtlich vorgegeben. Die 64 inneren Einheiten werden gemeinsam genutzt. Dass P geschützt bleibt, folgt bereits daraus, dass die geänderten Zeilen für seine Eingaben inaktiv sind. Alle acht möglichen expliziten Einzelschritte kommen im Training vor. Gezeigt ist eine zuverlässige Wiederverwendung dieser endlichen Übergänge auf bisher ungesehenen Folgen. Weder Entdeckung der Schleife noch automatische Trennung frei verteilter Fähigkeiten oder allgemeines Rechnen sind nachgewiesen.

## Nachbau

Aus der Projektwurzel ohne Mediendateien. Das Ziel muss neu sein.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH=src:scripts
unset OPENBLAS_CORETYPE NPY_DISABLE_CPU_FEATURES
python -B scripts/chain11cb.py --out tmp/cb/chain.json
python -B -m unittest discover -s tests -p test_chain11cb.py -v
```

Hauptlauf mit Python 3.12.16, NumPy 2.3.5 und Ausgabe nach `docs/evidence/pt11/chain11cb/chain.json` in 43,07 s. Sechs Tests in 0,462 s bestanden, ohne Fehler, Auslassungen oder Warnungen. Für 32804 und 82804 ergab die gesonderte Wiederholung identische Modellprüfsummen und sämtliche identischen Ergebnisfelder nach Ausschluss der Laufzeiten. Die Messdaten enthalten je Start und Länge unter `scores` zuerst die Zahl der richtigen ersten Antworten, dann die der richtigen Endantworten, bei Umkehrung jeweils gegen das ursprüngliche Soll.
