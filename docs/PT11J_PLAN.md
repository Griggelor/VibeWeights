# PT11J · Wann lohnt sich ein weiterer Lernweg?

21. Dezember 2026 · [Ausgang PT11I](PT11I_RESULTS.md) · [Leitlinie](LEARNING_CAPACITY.md)

## J1 bis J5 und Kostenvergleich

In PT11I kostete die große Auswahl auf der nichtlinearen Aufgabe 951 gemeinsame Treffer gegenüber drei einfachen Wegen. Wir trennen jetzt die verfügbaren privaten Modelle von der Entscheidung, welche davon wie gründlich geprüft werden. Der Host finanziert dieselbe Modellbank und dieselben Eingaben für alle Strategien. Die Auswahl beeinflusst hier den aktiven Ausgang und die späteren Prüfentscheidungen. Die darunterliegenden Lernverläufe bleiben für den Vergleich identisch.

16 neue Starts 1301 bis 1316 aus PT11A spaced96, Kennung pt11j-v1. 32 Runden je Kopf A und B. Die normierten Tankstände aus PT11G bleiben zulässig. Stable verwendet 5x−7y+3z > 0 und x+y−z > 0. Return kehrt die Regel von A während Runde 17 bis 24 um. Xor verwendet xy > 0 und yz > 0. Turn wechselt ab Runde 17 von den linearen Regeln zu Xor. Noise verfälscht von Runde 13 bis 22 jeweils eine zufällige Übungsantwort pro Kopf. Es gibt keine Lagekennung für die Auswahl.

### Lernwege und Kosten

Vier bestätigte Übungen pro Kopf und Runde, zwölf reservierte Wahlfragen, zwei unmittelbare und zwei spätere Kontrollen. Alle Fälle werden unabhängig gezogen, ohne Wiederverwendung zwischen den Bereichen. Alle sechs Wege beginnen beim jeweiligen privaten Ausgangspaar.

- Once übt einmal und Twice zweimal.
- Narrow und Wide fügen je Runde ein privates radiales Neuron der Breite 0,35 bzw. 0,8 an und trainieren die radialen Gewichte einmal wie PT11H6.
- Fresh beginnt in jeder Runde beim Ausgangspaar und übt zweimal auf bis zu vier neuesten Blöcken.
- Chain führt in der ersten Runde L und danach eine selbst gebildete Folge aus PT11I7 auf seinem eigenen Stand aus. Für L, G und W dienen die unmittelbaren Brier-Vorteile von Twice, Narrow und Wide gegenüber Once als Schätzung. Auch der Vorteil der bisherigen Mehrschrittfolge gegenüber Once zählt. Damit wird ein Vergleich zwischen vollständigen Lernverläufen als Hinweis für die nächste Kombination verwendet. Die Schätzung isoliert keinen Einzelschritt. Höchstens vier Schritte je Vorschlag in dieser Reihe.

Die Bank trainiert alle sechs Wege und berechnet einmal dieselben Prognosen für das ganze Wahlfeld. Die Auswahl erhält nur die beauftragten Vergleiche. Pro Runde und Kopf kosten zwei Wege mit je zwölf Fällen, drei mit je acht und sechs mit je vier genau 24 quadrierte Fehler. Jeweils dieselben ersten Fälle für alle beauftragten Wege. Die Anzahl lesbarer Labels unterscheidet sich. Der Host reserviert stets die vollen zwölf. Full erhält als zusätzliche Kontrolle alle sechs Wege mit zwölf Fällen, also 72 Fehler. Gleich sind Training, vorberechnete Prognosen und bei den Hauptvergleichen die Zahl der Fehlerterme. Steuerungsaufwand und Laufzeit dürfen abweichen. Wir zählen Trainingsbeispiele einschließlich Wiederholungen, radiale Basisfunktionen im Training, neue Neuronen und gespeicherte private Parameter. Eine weitere Reihe soll die Zuteilung echter Zusatzarbeit vor dem Training prüfen.

### J1 und J2 · Breite oder mehr Belege

Jeder Kopf entscheidet vor der Einsicht in heutige Wahlantworten selbst, wie viele Möglichkeiten er prüft. Für jede Breite schätzt er den bisherigen Fehler ihres Siegers. Die Kandidatenrangfolge beruht auf den bisherigen Fehlern der jeweils zwei Besten. Alle anderen Prüfwerte bleiben außerhalb dieser beiden Lernentscheidungen. Pro Schlüssel gilt (0,5 + Summe gewichteter Fehler) geteilt durch (2 + Summe Gewichte). Das Alter der jüngsten abgeschlossenen Runde ist null. Jede frühere Runde erhält den Faktor 0,9 hoch Alter. Fehlende Werte liefern keinen Beitrag. Kleinster Rang nach zwölf Nachkommastellen, bei Gleichstand mittlere Breite zuerst, dann Eingabereihenfolge. Der endgültige Sieger hat den kleinsten aktuellen Brier-Fehler, bei Gleichstand nach zwölf Stellen zählt die angebotene Reihenfolge.

### J3 · Unmittelbarer Erfolg und vier Runden später

Nach der Wahl werden die beiden unmittelbaren Antworten sichtbar. Zusätzlich prüfen wir den unveränderten Stand von vor vier Runden auf einem neuen Paar nach der jetzt gültigen Regel. Die Rangfolge verwendet je damaliger Runde das Mittel der verfügbaren unmittelbaren und späteren Fehler. Ein späteres Urteil aus Runde n kann erstmals die Wahl in n+1 beeinflussen. Die letzten vier Wahlen erhalten kein vorgetäuschtes späteres Urteil. In den ersten vier Runden sind die späteren Fragen reserviert und bleiben ungenutzt.

### J4 und J5 · Wiederentdecken, erkunden, nutzen

Erkundung senkt den geschätzten Fehler um 0,06 geteilt durch die Quadratwurzel aus eins plus Gewichtssumme. Der letzte Prüfplatz geht an den am längsten nicht mehr unter den zwei Besten geprüften Weg außerhalb der vorderen Plätze, falls er nie geprüft wurde oder mindestens so viele Runden verstrichen sind, wie es derzeit Wege gibt. Diese Regel garantiert eine Gelegenheit zur erneuten Prüfung, keinen Sieg. Weder der allgemeine Bewerter noch das Archiv begrenzen die Anzahl der Namen oder die Länge der Historie auf die Größe dieses Versuchs.

Adaptive verwendet beide Zeiten und Erkundung. Short lässt spätere Urteile bei der Rangfolge aus. Greedy verzichtet auf Bonus und Wiederkehrplatz. Narrow, Middle und Broad als Auswahlstrategien prüfen immer zwei, drei bzw. sechs Wege. Random zieht die Breite gleichverteilt. Alle behalten die normale Kandidatenrangfolge, außer Greedy. Full dient als teurer Zusatzvergleich. Wiederentdeckung zählen wir, wenn ein unterlegener Weg nach mindestens einer Abwesenheit auf der Liste erneut angeboten wird. Getrennt zählen, wie oft er gewinnt und auf unabhängigen Fällen besser ist als der Zweite.

### Vorabentscheidung

Prüfung erst nach dem Einfrieren auf denselben 512 getrennten Eingängen je Start nach Runde 16, 24 und 32. Hauptmaß sind gemeinsame Treffer nach 32 Runden. Vorteil je Vergleich und Lage nur bei positivem Saldo und mindestens neun von 16 Startsiegen. Allgemeiner Vorteil der Breitenwahl nur gegen alle drei festen Breiten und Random in jeder Lage. Den Nutzen verzögerter Rückmeldung gegen Short und den Nutzen der Erkundung gegen Greedy je Lage und über alle Lagen gesondert beurteilen. Full, Kosten, Einzelwege, direkte und spätere Fehler sowie gewonnene und verlorene Entscheidungen ergänzend ausweisen. Keine Signifikanzbehauptung.

In Runde 18 bei A getrennt die erste Übungsantwort, das unmittelbare oder das spätere Prüfpaar zurückziehen. Ab Stand 16 neu berechnen und den gesamten Verlauf von Adaptive mit frischem Unterricht vergleichen. B und die Vergangenheit müssen unverändert bleiben. Keines der beiden nachgelagerten Urteile darf die laufende Wahl ändern. Vollständigen gemeinsamen Kern und je 256 alte Entscheidungen in vier Fächern vor und nach jedem Start vergleichen. Keine produktive Freigabe und keine Versetzung.
