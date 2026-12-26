# PT11BE1 und BG1 · Reflexion und übertragene Übungswahl

[Versuchsplan](LEARNING11BE_PLAN.md) · [Lernregel](../src/vibeweights/learning11be.py) · [Auswertung](../scripts/study11be.py)

**Keine Übernahme.** Nach 16 Beobachtungen schlägt der Traum die echte Wiederholung bei beiden Entfernungen nur in 4 von 24 Linien. Die gelernte Auswahl schlägt die einfache Fehlerwahl in 2 bzw. 6 Linien. Die Wirkungsrichtung der Reflexion hängt auch vom Maß ab.

## BE1

Je 24 frische Schüler für kleine und große Winkeländerungen. Je Schüler zwei Fächer, 128 Prüfpunkte, dieselben Punkte nach jedem der 16 Wachschritte. Auf einer privaten Kopie den logistischen Kopf mit den bisherigen Beobachtungen ein- bzw. viermal nachrechnen. Die Trefferzahlen beziehen sich auf wiederholte Prüfungen und sind keine unabhängigen Stichproben.

| Änderung | Treffer direkt / 1 / 4 | Brier direkt / 1 / 4 | Korrigiert / beschädigt nach 4 | Nur Sicherheit / unverändert |
|---|---|---|---|---|
| Klein | 91,09 / 90,47 / 89,29 % | 0,10637 / 0,10522 / 0,10320 | 171 / 1.055 | 46.390 / 1.536 |
| Groß | 55,82 / 57,34 / 59,99 % | 0,26486 / 0,25923 / 0,24993 | 3.546 / 1.496 | 42.574 / 1.536 |

Vier Schritte erhöhen die Trefferquote in 0 bzw. 22 Linien. Den Brier-Fehler senken sie in 21 bzw. 20 Linien. Die Gegenrichtung wie bei [AQ](PT11AQ_RESULTS.md) zeigt sich hier nur in der Trefferquote. Beim ersten Schritt bleibt das zweite Fach unberührt, daher 24 × 64 unveränderte Ausgaben.

Die Simulation fragt nach zwei anderen Winkeln (±0,23π) und wählt die größere Uneinigkeit zwischen reflektiertem Kopf und lokalem Nachbarschaftsschätzer. Auf dem Pfad der gelernten Strategie treffen die ausgewählten Traumvorhersagen des reflektierten Kopfes nachträglich zu 91,93 bzw. 67,19 % zu. Die Wahl der Frage beruht auf einer vorgegebenen Heuristik. Nur die 16 synthetischen Wachbeobachtungen werden als überprüfte Antworten gespeichert. Pro Schritt werden die beiden Partner sowie beide Fragen aus demselben Zustand berechnet. Die unabhängige Auflösung der Traumfragen erfolgt erst nach Kursende.

## BG1

32 Entwicklungslinien liefern dem linearen Schätzer den Brier-Gewinn jedes möglichen Zusatzupdates gegenüber der reinen Wachphase auf separaten Entwicklungsproben. Frische Schüler erhalten nur diese 15 Koeffizienten als Strategie. Sie beginnen mit einer vorgegebenen Vermutung, dass der aktuelle BB-Messwert die spätere Schwellenentscheidung vorhersagt. Alle Arme haben dasselbe Vorwissen, dieselben 16 Beobachtungen und dieselben gebündelten Rechenschritte. Ergebnisse auf drei zurückgehaltenen Fachpaaren, Brier-Fehler nach 0 / 1 / 4 / 16 Beobachtungen, kleiner ist besser.

| Zusatzsignal | Kleine Drehung | Große Drehung |
|---|---|---|
| Keines | 0,12380 / 0,12148 / 0,11451 / 0,09536 | 0,34730 / 0,33034 / 0,30220 / 0,22164 |
| Letzte Beobachtung | 0,12380 / 0,12113 / 0,11132 / 0,08771 | 0,34730 / 0,32335 / 0,28757 / 0,20279 |
| Fachwechsel | 0,12380 / 0,12113 / 0,11112 / 0,08650 | 0,34730 / 0,32335 / 0,28784 / 0,20220 |
| Größter Fehler | 0,12380 / 0,12113 / 0,11276 / **0,08614** | 0,34730 / 0,32335 / 0,28224 / **0,18297** |
| Reflexion auf bekannter Eingabe | 0,12380 / 0,12118 / 0,11328 / 0,09328 | 0,34730 / 0,32424 / 0,29179 / 0,21380 |
| Traum | 0,12380 / 0,12027 / 0,11237 / 0,09295 | 0,34730 / 0,33001 / 0,30077 / 0,21772 |
| Traum vertauscht | 0,12380 / 0,12339 / 0,12714 / 0,14090 | 0,34730 / 0,32731 / 0,29149 / 0,21438 |
| Nachbarschaftspartner | 0,12380 / 0,12406 / 0,12379 / 0,11471 | 0,34730 / 0,32763 / 0,29139 / 0,20721 |
| Zufall | 0,12380 / 0,12158 / 0,11504 / 0,09900 | 0,34730 / 0,32551 / 0,29188 / 0,20369 |
| Gelernte Auswahl | 0,12380 / 0,12123 / 0,11616 / 0,10233 | 0,34730 / 0,32319 / 0,28222 / 0,18734 |

Vor der Übernahme des Zusatzupdates erwartet der Schüler bei kleinen Drehungen im Mittel +0,00185 Gewinn und erreicht −0,00078. Der mittlere quadratische Prognosefehler ist mit 0,0000490 schlechter als die Nullprognose mit 0,0000352. Bei großen Drehungen erwartet er +0,00357 und erreicht +0,00380. Hier schlägt die Prognose mit 0,0000596 die Null mit 0,0000878. Das ist unmittelbarer Nutzen nach einem Update. Die Kurven messen den späteren Verlauf der gesamten Strategie.

**Nachträgliche Gegenprobe.** Zufall und gelernte Auswahl durften auch die künstlich vertauschte Zuordnung wählen. Der Schüler tat dies in 59 bzw. 3 von 384 Entscheidungen. Schließt man nur diese Wahl aus, erreicht die unverändert übertragene Strategie 0,08828 bzw. 0,18792 und bleibt hinter der Fehlerwahl. Die ursprünglichen Ergebnisse blieben in der erweiterten Rechnung gleich.

**Grenzen und nächster Test.** Der Projektinitiator gab Ziele und Kontrollen vor. ChatGPT implementierte Aufgaben, Eingaben, Lernregel, Heuristiken und Messung. Gelernt wurden Auslesegewichte und die Bewertung der vorgegebenen Signale. Kein Nachweis an Medien, freier Sprache oder einem eigenständig entwickelten Lernverfahren. Die physikalischen Messwege sind bereits vorhanden. Für einen Folgeversuch die Verlässlichkeit der Partner vorab schätzen, eine Ablehnung aller Zusatzupdates erlauben und an weiteren Aufgabentypen einschließlich der Entwicklungskosten gegen einfache Fehlerwahl antreten lassen.

## Nachbau

Im Repository mit Python 3.12.16 und NumPy 2.3.5 ausgeführt.

```bash
export OPENBLAS_NUM_THREADS=1 PYTHONPATH=src:scripts
python -B scripts/study11be.py
python -B -m unittest discover -s tests -p test_learning11be.py -v
```

Entwicklung einschließlich BB-Laden 1,006 s CPU, Bestätigung 1,261 s CPU. Gemeinsame Batchausführung, keine isolierten Laufzeitvorteile ableitbar. 8/8 Tests in 2,749 s ohne Auslassungen einschließlich Dichtematrix-Gegenrechnung, beschädigter Elternstände, kausaler Reihenfolge und Gesamtversuch. Ein erster Bilanztest übersah vollständig unveränderte Ausgaben. Die separate Zählung schließt die Lücke. Die fachlichen Zahlen wurden im frischen Prozess reproduziert.
