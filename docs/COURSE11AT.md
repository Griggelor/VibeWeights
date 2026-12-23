# PT11AT · Durchführung und Wiederaufnahme

23. Dezember 2026 · [Ergebnisse](PT11AT_RESULTS.md) · [Plan vor der Auswertung](PT11AT_PLAN.md) · [Zusatzkontrollen](PT11AT_FOLLOWUP.md) · [Bestätigungsversuch](PT11AT_CONFIRM.md) · [Daten](evidence/pt11/trust11at/)

## Was aus PT11AS weiterlebt

[16521](evidence/pt11/trust11at/line16521.json), [16522](evidence/pt11/trust11at/line16522.json), [17521](evidence/pt11/trust11at/line17521.json) und [17522](evidence/pt11/trust11at/line17522.json) beziehen sich über den Fingerabdruck `parent` auf die [vorherigen Linien](evidence/pt11/experience11as/). Die alten Fachköpfe bilden ein Archiv, aus dem die ersten vier aktiven Köpfe kopiert werden. Die Schrittauswahl liest die wahrscheinlichsten Rollen aus den vier erlernten Gewichtsfolgen. Die frühere Aktionsbewertung liefert einen eigenen Vergleich für Kontrollen bekannter Übergänge. Die neue Fehlerschätzung beginnt ohne frühere Fehlerbeispiele. Gast und Lehrprotokolle stehen ihr bei der Anwendung nicht zur Verfügung.

## Was sieht der Schüler?

[Strom](../scripts/stream11at.py) · [Gedächtnis und Fehlerschätzung](../src/vibeweights/trust11at.py)

Vier gleichzeitig sichtbare Kanäle behalten ihre Adressen. Welche Umgebung dort gilt, erfährt der Schüler nicht. Pro Kanal und Zeitpunkt wird mit Wahrscheinlichkeit 0,13 einer von vier Modi gleichverteilt neu gezogen. Der stabile Modus behält die aktuelle Tabelle. Bei langsamer Änderung tauschen mit Wahrscheinlichkeit 0,25 zwei Zeilen desselben Operators ihre Ziele. Ein Sprung zieht einmalig eine neue Tabelle. Rückkehr setzt die Tabelle auf die Ausgangslage des Kanals. Die Gruppen in den Messdaten bezeichnen Abschnitte, nicht einzelne Wechsel. Eine erneute Ziehung kann denselben Modus oder dieselben Werte ergeben.

In jedem Takt kommt je Kanal eine zufällige direkte Beobachtung. Die Antwort gilt für die aktuelle Zeile. Nach einem Widerspruch darf ein Fachkopf aus dem Archiv übernehmen, wenn genau einer zu mindestens drei verschiedenen beobachteten Zeilen der letzten vier Takte passt. Die übrigen Zeilen sind dann Hypothesen. Alter und Fehlergeschichte gehören zum Kanal und bleiben beim Wechsel bestehen. Wenn die letzten acht Beobachtungen eines Kanals alle Zeilen innerhalb der letzten acht Takte abdecken, darf eine neue, bislang fehlende Tabelle ins private Archiv. Die Beobachtungen können einen Wechsel überspannen. Ein solcher Eintrag kann falsch sein. Die Vergleichsvariante ohne Umschalten führt ihr Archiv für die Schätzung der Unsicherheit weiter. Die informierte Kontrolle erhält pro Kanal einen Schlüssel für die wahre Tabelle und darf damit bekannte Köpfe wiederverwenden. Bei einem neuen Schlüssel sieht sie keine neuen Zielwerte. Sie beginnt mit einer Kopie des bisherigen Kopfes.

Anschließend steht genau eine Rückfrage für eine der 28 übrigen Zeilen zur Verfügung. 512 Takte je Linie dienen der Kalibrierung mit zufälligen Rückfragen. Aus der Abweichung **vor** der Rückmeldung wird eine regularisierte lineare Schätzung aufgebaut. Zwölf Werte erfassen Alter, Mehrfachbelegung, Uneinigkeit mit möglichen Archivmitgliedern, jüngste Fehler und Kombinationen davon. Die Altersfunktion lautet a/(a+4). Bei der Archivabstimmung erhält ein Modell pro abweichendem Hinweis den Faktor exp(−2). Für die Brier-Messung begrenzen wir die Vorhersage auf das Intervall von null bis eins. Für die Rangfolge gilt der ursprüngliche Schätzwert.

Getrennte Prüffolgen von je 256 Takten beginnen beim selben früheren Archiv. Die Risikogewichte bleiben unverändert, Beobachtungen und private Archive entwickeln sich weiter. Im zweiten Prüfsatz können Sprünge auch mehrere Eingänge auf denselben Ausgang abbilden. Die übrigen Modi bleiben erhalten. Bei jeder Frage stehen alle Verfahren vor derselben äußeren Folge. Bewertungen der langfristigen Folgen stammen aus eigenen Verläufen. Für den unmittelbaren Vergleich erhalten die Alternativen nur eine Kopie des aktuellen Zustands der gelernten Strategie. Nach dieser einen Frage verwerfen wir die Kopien. Die einfache Widerspruchsregel priorisiert Doppelbelegungen und dann Alter. Die frühere Wahlbewertung verwendet den Altersanteil ihrer Prüfung bekannter Zeilen. Die neue Regel kombiniert alle Merkmale. Ein zufälliger Wert je Zeile löst Gleichstände einheitlich.

Jeweils vier Methoden laufen ab vier Startwerten auf jedem der vier Kanäle. Die dritte Rolle ist der erste Operator des nächsten Kanals. Die 64 Anwendungen eines Takts nutzen dieselben wenigen Zeilen. Weder ihre Zahl noch die vier Ableitungen aus derselben Familie erlauben Rückschlüsse auf ebenso viele unabhängige Versuche. `stream.<Teilung>.log` enthält je Takt gewählte Zeile samt Kanal, vorhergesagtes Risiko, Vorhersage, Antwort, vier Pflichtzeilen, vier Auswertungsmodi und vier Trefferzahlen. Nur der Prüfteil sieht die Modi.

## Eigene Prüfwege

Der [Generator](../src/vibeweights/trust11at.py) nimmt Präfixe der vier erlernten Wege und verknüpft zwei Präfixe, wenn die letzte und erste Rolle übereinstimmen. Diese Operation ist vorgegeben. Zwei gleich wahrscheinliche vollständige Tabellen unterscheiden sich in einer Zeile. Ein Prüfweg darf nur vom angebotenen Startwert aus laufen. Der Schüler erhält höchstens den Endwert. Er wählt den ersten Weg, der die Hypothesen unterscheidet, sofern eine gefragte Antwort davon abhängt. Bei ausbleibender Trennung gibt er nur Antworten aus, auf die sich beide Tabellen einigen. Er kann die zweite Tabelle wählen und auf eine überflüssige Frage verzichten. Das Verfahren setzt voraus, dass eine der beiden Tabellen stimmt.

Die erste Serie bewertet auch Antworten für den Startwert des Experiments. Deshalb zählen in der [zweiten Serie](../scripts/confirm11at.py) ausschließlich die anderen drei Startwerte. Die gleich lange Liste der Kontrolle enthält zunächst kürzere Wege und bei gleicher Länge die lexikographisch früheren. Das Budget begrenzt Antworten. Tatsächliche Schritte und die Anzahl ausgeführter Versuche unterscheiden sich. Die Bestätigungsdaten enthalten je Verfahren Treffer, Enthaltungen, Fehler, Rückmeldungen, ausgeführte Schritte und Wechsel zur zweiten Hypothese.

## Der Filter aus dem Paper

[Massoudi, Corecco, Duthé und Fuge, arXiv 2612.31817v2](https://arxiv.org/abs/2612.31817v2), Gleichung 2, Algorithmus 1 und Abschnitt 7 · [Implementierung](../src/vibeweights/repair11at.py) · [Vergleiche](../scripts/repair11at.py)

Im Paper wird die Eingangsseite eines trainierten LoRA-Adapters verändert. Die Autoren vergleichen zweierlei Aktivierungen. Auf Beispielen der neuen Domäne soll die Wirkung erhalten bleiben. Auf allgemeinen Beispielen soll das Modell wieder näher am Ausgangsverhalten liegen. Die Position der Beispiele im Eingangsraum zählt. Vertauschte Gruppen können die Wirkung zerstören. Weder ein neuer Lehrinhalt noch die sachliche Gültigkeit einer Beobachtung folgt aus dem Filter.

Bei VibeWeights ist der gemeinsame Decoder eine Matrix mit 12 Eingängen und 32 Ausgängen. Wir behandeln die gesamte Differenz D zwischen altem und neu trainiertem Decoder als lineare Änderung. Die 12-dimensionalen Zeilenvektoren der neuen und alten Welten bilden je eine Matrix X. Für jede Gruppe berechnen wir S = XᵀX / Spur(XᵀX). Mit C = S_neu + (0,1 / 12) I lösen wir

    (C + μ S_alt) D_gefiltert = C D

in doppelter Genauigkeit durch Cholesky-Zerlegung. Die gegenüber dem Paper vertauschte Seite folgt aus der Zeilenkonvention. Es werden nur die Änderungen des Decoders gefiltert. Die neuen privaten Weltvektoren bleiben wie trainiert. Das Verfahren braucht alte Eingangsvektoren und den früheren Decoder. Es verwendet keine Prüfantworten. Es handelt sich um eine Übertragung auf einen kleinen linearen Teil des Netzes. Ein echter LoRA-Adapter, große Sprachmodelle und die Messwerte des Papers wurden hier nicht reproduziert.

Jede Linie rekonstruiert den versiegelten PT11AS-Zustand nach 45 Lernschritten für die ersten 24 Welten und wiederholt die bestätigten Übergänge 55 Schritte. Zwei Abschnitte mit je zwölf weiteren Welten und 45 Schritten folgen. In jedem Schritt werden zwölf Weltvektoren und je acht Ziele verarbeitet. Die alten Vektoren bleiben fest. Der Decoder und die neuen Vektoren erhalten Adam-Schritte mit Lernrate 0,035. Die langsame Variante reduziert nur die Decoder-Lernrate auf ein Zehntel. Die getrennte Variante hält für jeden der drei Abschnitte seine eigene Decoderversion vor. Eine Kennung bestimmt, welche zur Anwendung kommt.

Beim zyklischen Wiederholen stammen acht Welten aus dem neuen und vier aus dem bisherigen Abschnittsbestand. Beim verankerten Traum tragen zwei der vier alten Welten direkte Ziele bei. Zwei weitere liefern die acht Zweischrittprognosen mit der größten Abweichung von der aktuellen Kopie. Die Lehrer sind die getrennten Köpfe. Die beiden Rollen wechseln beim nächsten Durchgang durch das Archiv. Die Nachprüfung tauscht die beiden Traumlehrer oder setzt ihre Gradienten auf null. Letzteres senkt die Zahl wirksamer Ziele. Das Rechenbudget ist über Schritte und Zielplätze angeglichen. Die Ableitung durch zwei Übergänge kostet zusätzliche Operationen. Die [Zeiten](evidence/pt11/trust11at/times.json) enthalten je Arm beide Abschnitte, Zustandswechsel und Bewertung. Die gesonderte Messung wiederholt den Filter 500-mal auf Matrizen derselben Größe.

Die skalare Variante setzt die Norm der Änderung auf die Frobeniusnorm des lokalen CCF-Ergebnisses bei μ = 1. Der vertauschte Vergleich mischt alte und neue Vektoren bei gleich großen Gruppen wie zuvor. Der erste Rohstand ist bei allen nachträglichen Filtern identisch. Beim zweiten Abschnitt hat jeder Arm seinen eigenen früheren Stand. Als selten gelten pro Linie die sechs ersten Welten der nach aufsteigender Zahl bestätigter Zusatzbeobachtungen sortierten alten Hälfte. Die acht im Simulator ursprünglich geänderten Welten sind eine separate, teilweise überlappende Teilmenge. Gezählt wird die wahrscheinlichste Fortsetzung auf allen 224 Ketten je Welt. Sichere Fehler und Enthaltungen bei Schwelle 0,9 sind gesonderte Angaben.

Die [32 Zusatzfolgen](evidence/pt11/trust11at/confirm.json) verwenden die Welten 96 bis 1.631 in getrennten Gruppen zu 48. Sie beginnen mit vollständig beobachteten Tabellen. Die Prüfungen dienen der Replikation des Decodereffekts bei korrekten Eingaben. Sie prüfen keine selbstständige Wissensgewinnung.

## Zeitliche Prognose

[Ausführung](../scripts/movie11at.py) · [Zusätzliche Videos](../scripts/clips11at.py) · [Auftrag](../.github/workflows/pt11at-movie.yml) · [Messdaten](evidence/pt11/trust11at/checks.json)

Die [KTH-Prüfsummen](evidence/pt11/video11ah/kth.json) schließen die unabhängigen Zeitmarken ein. Wiederherstellung wie [PT11AS](COURSE11AS.md) mit denselben getrennten Personen. Der Trainingsbestand liefert die Regressionen für den Nutzen von Glättung und Vertiefung. Die Prognosen auf Testpersonen sind außerhalb des Trainings. Diese Personen kamen bereits in früheren Projektberichten vor. Die Vergleichsaufnahmen stammen aus [OpenCV](https://github.com/opencv/opencv/blob/49486f61fb25722cbcf586b7f4320921d46fb38e/samples/data/vtest.avi) und [OpenCV Extra](https://github.com/opencv/opencv_extra/tree/ebb4b9942af3e7ba064cc0b357e40baf9cc9ec37/testdata/cv/tracking). Der Lauf erfasste David, Dudek und Faceocc2. Bei einer Wiederholung die drei Dateihashes kontrollieren. Für die zusätzlichen Filme gibt es hier keine unabhängigen Aktionsmarken.

Pro Aufnahme 64 Bilder Vorgeschichte, anschließend alle fünf Bilder eine Vorhersage für die nächsten fünf Bilder. Ziel ist das mittlere Bewegungsraster wie zuvor. Der günstige Weg schreibt die letzten fünf oder 16 Bilder fort. Die gelernte Auswahl kombiniert das aktuelle Raster mit Merkmalen aus beiden Hälften der Vorgeschichte. Die gemeinsame Wahl prüft, ob der geschätzte Nutzen des tiefen Netzes den des besseren günstigen Wegs übersteigt und die im Training bestimmte Schwelle erreicht. Jede vierte Gelegenheit bringt ein Guthaben für einen Aufruf mit vier rekurrenten Schritten. Bis zu vier Guthaben dürfen innerhalb einer Aufnahme ungenutzt bleiben. Danach verfällt weiterer Zuwachs. Es besteht kein Zwang zur Nutzung. Erst nach der Wahl wird das Eingangsnetz für die ausgewählten Fenster berechnet.

Für die Vorlaufmessung zählt der Abstand zwischen dem letzten sichtbaren Bild und dem ersten markierten Beginn im nächsten Fünferfenster. Wir erfassen, wann zusätzliche Rechnung angefordert wurde. Ein solcher Aufruf ist keine ausdrückliche Vorhersage eines Handlungsbeginns. Die erfassten Zeiten umfassen gemeinsame Merkmale aus dekodierten Bildern, Auswahl, zusätzliche Merkmale, Eingangsnetz und Vertiefung. Ausgenommen sind Laden, Dekodieren, Stapelaufbau der Rohfenster, Lehreraufbau, Training und nachträgliche Auswertung. Die gemeinsamen Merkmale werden für alle Vergleiche bereitgestellt. Reine Fortschreibung allein ließe sich günstiger umsetzen.

## Schutz, Widerruf und Neustart

[Geschützte Rekonstruktion](../scripts/protect11at.py) · [Ereignis entziehen](../scripts/withdraw11at.py) · [Abgleich](../tests/audit11at.py)

Der Schutzlauf im vollständigen GitHub-Projekt rekonstruiert die früheren Textleser. Er ruft jeden neuen privaten Kopf neben dem bisherigen auf, entfernt ihn und prüft die alten Antworten, seltenen und abhängigen Fälle sowie die Kernzustände. Beim Widerruf wird die letzte fehlerkorrigierende Rückmeldung der zweiten Folge je Linie entfernt. Die vier Verläufe werden mit den verbliebenen tatsächlichen Beobachtungen einschließlich der gespeicherten Folgefragen neu aufgebaut. Der Entzug simuliert keine alternativen Folgeentscheidungen. Drei Endtabellen ändern sich. In der vierten Linie bleibt die Endtabelle gleich. Nach Wiedereinfügen stimmen alle vier vollständigen Gedächtnisse einschließlich der Archivzugänge. Der zusammengeführte Decoder ist eine wegwerfbare Kopie. Ein selektiver Widerruf aus einem dauerhaft integrierten Decoder bleibt offen.

Python 3.12 und NumPy 2.3.5. Im vollständigen Projekt gelten die [Testabhängigkeiten](../.github/workflows/pt11at-check.yml). Für die eigentliche Videorechnung werden zusätzlich die Originaldaten und PyAV benötigt. Aus dem Projektverzeichnis ausführen.

```bash
export PYTHONPATH=src:scripts OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export OPENBLAS_CORETYPE=Haswell NPY_DISABLE_CPU_FEATURES=AVX512F
python -m unittest discover -s tests -p 'test_*11*.py'
python scripts/study11at.py
python scripts/confirm11at.py
python scripts/withdraw11at.py
python tests/audit11at.py
```

Der [Hauptlauf](../scripts/study11at.py) vergleicht die vollständigen kanonischen JSON-Daten. Mit einem neuen Verzeichnis als Argument schreibt er stattdessen vier Linien und neue Zeitmessungen. Die Prüfung der protokollierten Läufe akzeptiert optional die fünf entpackten GitHub-Auftragsprotokolle der Videoauswertung und der vier Schutzläufe. Sie ersetzt die teuren Rekonstruktionen nicht.

Für eine Fortsetzung auf einem separaten Zweig die bisherigen Köpfe und die privaten Erweiterungen zusammen laden. Das Beispiel arbeitet ohne Simulator.

```python
import json
import numpy as np
from study11at import DATA, DEST
from vibeweights.trust11at import Memory, Risk

d = json.loads((DATA/'line16521.json').read_text())['stream']
base = json.loads((DEST/'line16521.json').read_text())['state']
current = d['duplicates']['state']
heads = [Memory.load(m) for m in current['memory']]
archive = np.array(base['heads'] + current['extra'])
risk = Risk.load(d['risk'])
print(heads[0].features(archive) @ risk.weights())
```
