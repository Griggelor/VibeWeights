# PT11AN · Wie der Schüler seinen Unterricht verändert

23. Dezember 2026 · [Messplan](PT11AN_PLAN.md) · [Ergebnisse](PT11AN_RESULTS.md) · [Rohdaten](evidence/pt11/autonomy11an/)

## Was der Schüler entscheiden kann

In [PT11AM](SELF11AM.md) wurden die Folgen möglicher Handlungen auf Kopien gemessen. In diesem Versuch verändert eine Entscheidung den Zustand, von dem aus der Schüler weiterlernt. Seine Wahl hat drei Teile. Welches Fach braucht Übung? Soll er für vier bisher unbekannte Beobachtungen eine Antwort erfragen? Wie soll seine nächste Übung aussehen? Die [Lernschleife](../src/vibeweights/autonomy11an.py) erhält keine fertige Unterrichtsfolge, keine Liste der besten Handlungen und keinen Zugriff auf die Abschlussprüfung.

Jeder Schüler hat zunächst je 96 bestätigte Beispiele und absolviert je Fach 32 Aktualisierungen mit 24 Beispielen. Das neuronale Netz aus PT11AK verwendet 32 von 96 Gewichtszeilen pro Fach. Eine Zeile trägt 512 Eingangsgewichte, eine Verschiebung und elf Ausgangsgewichte. Ausgewertet werden sechs renormalisierte Klassen. Die Optimierermomente bleiben beim Umbau erhalten. Die drei Bereiche beginnen bei den Zeilen 0, 8, 24. Nach einem Drittel des Kurses beginnen sie bei 12, 32, 4 und nach zwei Dritteln bei 27, 5, 21. Der Entscheidungsteil sieht weder den Umbauzeitpunkt noch diese Belegung.

### Ein Durchgang

1. **Selbstbeobachtung.** Vor der Übung misst der Schüler den Verlust und die Unsicherheit in jedem Fach. Für jedes geordnete Fachpaar führt er eine Schätzung, wie sich der Verlust im zweiten Fach verändert, wenn er das erste übt. Die Prognose beginnt bei null. Sie bewegt sich um 22 % zur letzten gemessenen Veränderung, bei einer Abweichung von mehr als dem Doppelten des bisher geglätteten absoluten Fehlers um 65 %. Der Fehler wird mit 20 % aktualisiert. Der Wechsel der Lernrate ist eine Vorgabe. Die konkreten Schätzungen beruhen auf den eigenen Eingriffen.
2. **Auswahl.** Ein lineares Modell schätzt den Ertrag aus dem aktuellen Zustand, der Frageentscheidung und der Zusammensetzung einer Übung. Es verwendet den Fachverlust, dessen Abstand zum Mittel, die Unsicherheit, die verstrichene Zeit, den Umfang des bestätigten Bestands, die Frageoption samt Wechselwirkungen, mittlere und maximale absolute Nebenwirkung sowie die Beiträge der Übungsbausteine. Eine regulierte Ausgleichsrechnung aktualisiert sich nach jeder Handlung. Eine Prämie für unsichere Vorhersagen, etwas Zufall und ein kleiner Zuschlag für schwächere Fächer beeinflussen die Wahl. Das Modell lernt aus den eigenen tatsächlichen Ergebnissen. Es kennt die entgangenen Alternativen nicht.
3. **Fragen.** Der Schüler kann vier verschiedene, bisher unbeantwortete Beobachtungen im gewählten Fach kaufen. Er bevorzugt unsichere und in der vorhergesagten Verteilung unterschiedliche Fälle. Die Auswahl sieht die Eingaben, die Antworten liefert erst die Bestätigung. Sie bleiben im weiteren Verlauf verfügbar. Vier Antworten lassen vier statt acht Übungsschritte zu. Es gibt keine zweite Buchung eines bereits gekauften Belegs.
4. **Üben.** Der [vorher erlernte Erzeuger](../src/vibeweights/lesson11am.py) steuert mit 72 Parametern die Auswahl und Mischung gleich beschrifteter Beispiele. Eigene Varianten können Fehler, Unsicherheit, bisherige Nutzung im aktuellen Block und Klassenhäufigkeit anders gewichten. Sie dürfen Kombinationen von Bewegungen zum Partner, zum Klassenmittel, vom Klassenmittel weg oder zum Original vorschlagen. Diese Änderungen betreffen nur die Übungseingaben. Auch bei einer Extrapolation bleibt das Resultat ein hypothetischer Übungsfall. Es erhält keinen eigenen Fakteneintrag.
5. **Folgen.** Der Schüler übt je zweimal in beiden anderen Fächern. Die Rückmeldung ist der hyperbolische Tangens der mit 15 multiplizierten mittleren Verlustsenkung über alle drei Fächer seit Beginn des Durchgangs. Sie enthält auch die Wirkung der vier Folgeschritte. Es handelt sich um den Nutzen der gesamten Folge. Welcher einzelne Teilschritt die Veränderung ausgelöst hat, ist dadurch nicht bestimmt.

### Was selbst entstehen kann

Jeder dritte Durchgang ist für einen Änderungsvorschlag reserviert. Aus früheren Erträgen und Zufall entsteht die Elternwahl. Ein Baustein oder seine Stärke kann ergänzt, verändert oder entfernt werden. Die Folge hat keine architektonisch vorgegebene Länge. Der Schüler erprobt den Vorschlag und kann ihn später erneut wählen. Auch alte Varianten bleiben erreichbar. Die acht verfügbaren Bausteine und die Regeln für Änderungen sind vorgegeben. Gegenwärtig kann der Schüler eigenständig Kombinationen erzeugen, aber keinen neuen elementaren Operator programmieren. Das lineare Modell sieht zusammengefasste Beiträge der Operatoren und kann deren Reihenfolge nur indirekt über die beobachteten Folgen berücksichtigen.

Die Quellinstanz absolviert 144 Durchgänge mit je zwölf Einheiten. Zwei weitere Schüler pro Quelle absolvieren jeweils 96. Nur eine JSON-Datei mit den erzeugten Übungsfolgen, Häufigkeiten, Ertragssummen und zwei Regressionsstatistiken wechselt den Prozess. Der neue Schüler beginnt mit neuen neuronalen Gewichten und einem leeren Protokoll der Nebenwirkungen. Alle Vergleichsverfahren mit dem bisherigen Erzeuger lesen unabhängig dieselben PT11AM-Parameter. Der Neustart ohne PT11AN verwendet denselben Lernalgorithmus. Er beginnt ohne die neu erworbene Methode.

## Vergleiche

| Kürzel in der Evidenz | Unterschied |
| --- | --- |
| live | Eigene Wahl und später Ertrag |
| cycle | Fester Fachwechsel, jede zweite Runde vier zufällige Antworten, einfache Wiederholung |
| weak | Schwächstes Fach, jede zweite Runde vier gezielte Antworten, fester PT11AM-Erzeuger |
| matched | Gleiche Fächer, Belege und Preise wie live, fester PT11AM-Erzeuger |
| immediate | Eigene Wahl, Bewertung vor dem anschließenden Unterricht |
| blind | Eigene Wahl, zwei Eingaben für die erwartete Nebenwirkung auf null gesetzt |
| cold | Empfänger mit dem PT11AM-Erzeuger und ohne übertragene PT11AN-Erfahrung |
| cyclic_am | Zusatzkontrolle mit genau der Folge und den zufälligen Antworten von cycle, fester PT11AM-Erzeuger |

Die [Zusatzkontrolle](../scripts/control11an.py) wurde vor der Sichtung der Leistungsergebnisse ergänzt. Sie trennt die Übungsgestaltung vom festen Zeitplan. Bei den aktiven Verfahren variieren die Zahl der Antworten und die Zahl der Übungsschritte. Ihr Gesamtpreis ist identisch. Die Preise sind keine Laufzeitmessungen. Regressionsrechnung, Auswahlaufwand, Prüfungen, Wiederholungen und die vorgelagerte Ausbildung sind damit nicht abgegolten.

**Benennung und Behalten.** Der [Versuchsleiter](../scripts/autonomy11an.py) bewertet gespeicherte Zustände vom Beginn und von sechs weiteren Zeitpunkten. Nach dem Kurs wird je Fach eine getrennte Kopie 24 Schritte ausschließlich in den beiden anderen Fächern weiterunterrichtet. Das unangetastete Fach wird anschließend geprüft. Für jeden Schüler zählt der Mittelwert seiner drei Verluste. Größere Genauigkeit und geringere Kreuzentropie können auseinanderfallen.

**Anwendung.** Eine getrennte lineare Auswertung der letzten verborgenen Repräsentationen erhält drei Beispiele je Klasse für eine neue binäre Gruppierung pro Fach. Die Beispiele stammen aus dem bekannten Rückmeldebestand. Nur die Gruppierungsaufgabe und die endgültigen Prüffälle sind neu. Das ist eine begrenzte Prüfung der Wiederverwendung des Gelernten.

**Prognosen.** Das vor dem Eingriff abgegebene Urteil über die beiden anderen Fächer wird primär gegen die tatsächlich eingetretene unmittelbare Verluständerung auf dem Rückmeldebestand geprüft. Der Messplan legt den Bestand nicht ausdrücklich fest. Zusätzlich werden der für die Schätzung verwendete Fortschrittsbestand und eine unabhängige Wiedergabe mit den Prüfbeispielen ausgewiesen. Diese Wiedergabe friert Fragen und Varianten vorab ein und muss den kompletten neuronalen Endzustand einschließlich Optimierer reproduzieren. Die Prognose erhält während des Lernens keine Prüfungsergebnisse.

## Daten und Schutz

Die [Aufbereitung](../scripts/material11an.py) verwendet dieselben geprüften Archive und Merkmalsverfahren wie [PT11AM](COURSE11AM.md). Bildquelle ist [Fashion-MNIST](https://github.com/zalandoresearch/fashion-mnist) von Xiao, Rasul und Vollgraf. Bewegungssignale stammen aus [Daily and Sports Activities](https://doi.org/10.24432/C5C59F) von Barshan und Altun, UCI, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Die [Prüfung der Eingaben](../scripts/sources11an.py) vergleicht Bildinhalte per SHA-256. Rohdaten verbleiben außerhalb des Repositories.

| Bestand | Erwerb | Weitergabe |
| --- | --- | --- |
| Bildklassen | 0, 1, 2, 3, 4, 5 | 1, 5, 6, 7, 8, 9 |
| Tätigkeiten | 1, 3, 5, 9, 12, 19 | 7, 8, 11, 13, 14, 16 |
| Bewegungskanäle | Linker Arm und linkes Bein | Rumpf und rechtes Bein |

Je Fach 384 mögliche Lernbelege, 48 Beispiele für die Fortschrittsbeobachtung, 96 für die Rückmeldung und 192 für die Prüfung. Personen 1–4 liefern Lernbelege, 5 und 6 liefern zwei getrennte Entwicklungsbestände, 7 und 8 ausschließlich Prüfungen. Es sind dieselben acht Personen über beide Kurse hinweg. In der ersten Stufe fallen die Abschnitte 21–24 des linken Beins für Lern- und Prüfpersonen zeitlich mit früheren PT11AM-Aufnahmen am rechten Arm zusammen. Die zweiten Tätigkeiten fehlen in beiden PT11AM-Gruppen. Die Bilder sind inhaltsverschieden zu PT11AL, PT11AM und der jeweils anderen Stufe.

**Wiederaufnahme und Widerruf.** Drei Neustarts je aktiver Ausgangslinie müssen alle folgenden Entscheidungen, Zustände und Messungen exakt reproduzieren. Dann wird die erste zugekaufte Antwort ab Beginn mit ihrer Beobachtung gesperrt. Der gesamte Verlauf wird aus dem Ausgangszustand erneut gelernt. Nach Änderung von Eingabe und Antwort des gesperrten Falls muss der neue Verlauf identisch bleiben. Das prüft einen konkreten Widerruf durch Neulernen. Es ist keine punktuelle Löschung aus bereits trainierten Gewichten.

**Spezialisten und Träumen.** [Private Residuen](../src/vibeweights/specialist11an.py) mit zusammen 9.234 Parametern erhalten je 32 Schritte auf bestätigten Belegen, wobei Fehlentscheidungen vierfach zählen. Nur wenn kein Fach am Fortschrittsbestand Treffer verliert und die Summe steigt, wird die gemeinsame Bank auf einer Kopie für je 24 Schritte an die spezialisierten Ausgaben angenähert. Der gleiche Vorentscheid gilt für die Kopie. Die strengere Abschlussprüfung zählt jeden verlorenen alten Treffer und jeden nicht übernommenen neuen Treffer. Auch eine im Vorentscheid erfolgreiche Kopie wird verworfen. Das Original bleibt bitgenau erhalten. Die Spezialisten sind eine nachgeschaltete Diagnose und bestimmen den Unterricht noch nicht selbst.

Der geschützte Textbestand wird unabhängig rekonstruiert. Nur der private Namensraum der Schule erhält den neuen Schüler. Vorher und nachher werden die Textantworten, seltenen und abhängigen Wege, die geschützten Gewichte und die Herkunft gegen den älteren Bestand geprüft. Der Empfängerprozess erhält keinen Zugang zum Textkern.

## Wiederholung und Einordnung

Die vier Workflows [Quellen](../.github/workflows/pt11an-sources.yml), [Hauptlauf](../.github/workflows/pt11an-course.yml), [Kontrollen](../.github/workflows/pt11an-control.yml) und [stabile Wege](../.github/workflows/pt11an-stable.yml) enthalten die Datenadressen, Versionen und Umgebungsvariablen für Python 3.12. Nur die Ausführungen mit Originaldaten erfordern Netzwerkzugriff. Das Repository enthält die Verfahren und anonymisierte Messprotokolle, keine Rohmedien. Die vier Teilaufträge verwenden die Nummern 0 bis 3. Der letzte Workflow setzt die gespeicherten Methoden und Entscheidungen des Hauptlaufs voraus.

Die Zusatzfrage zu stabilen Wegen entstand nach Sichtung der Hauptergebnisse. In der ersten Variante erhält eine parallele Bank dieselben Aktualisierungseingaben einschließlich der selbst erzeugten Vektoren. Die beiden Lernenden erhalten identische Grundgewichte. Nur die aktive Bank ändert ihre Wege. In der zweiten Variante trifft der Schüler bei stabilen Wegen alle Entscheidungen neu. Die Empfänger starten weiterhin mit der ursprünglich gelernten PT11AN-Methode. Keine Änderung der vorab festgelegten Auswertung.

Für die reine Nachrechnung genügen die archivierten Daten und die Python-Standardbibliothek. Die Tests der Netzfunktionen benötigen zusätzlich NumPy.

```bash
export PYTHONPATH=src:scripts OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export OPENBLAS_CORETYPE=Haswell NPY_DISABLE_CPU_FEATURES=AVX512F
python tests/audit11an.py
python -m unittest discover -s tests -p 'test_*11an.py'
```

Der [Gesamttest](../.github/workflows/pt11an-check.yml) führt zusätzlich alle früheren PT11-Tests aus. Der [Sammler](../scripts/collect11an.py) liest die Ausgaben eines vollständigen Laufs als Textdateien mit Endung `.txt` und schreibt sie ausschließlich in einen neuen Ordner. Pro Workflow und Teilauftrag genau ein erfolgreiches Protokoll verwenden. Die vom Hauptlauf erzeugten Methoden werden als JSON-Objekte rekonstruiert. Die gespeicherten Prüfsummen verwenden die kanonische JSON-Darstellung, unabhängig vom Einzug.

```bash
python scripts/collect11an.py logs replay
```

Die [Nachrechnung](../tests/audit11an.py) gleicht unter anderem jeden Vorhersagezeitpunkt mit den davor vorliegenden Messungen ab. Sie prüft die tatsächlichen Fragen und die Budgetrechnung, die Weitergabe, die Gleichheit der Ausgangszustände, die Entwicklung der Ertragssummen, den Vergleich zu den geschützten Vorgängern und die Wiederholbarkeit. Mit `--write` wird die Zusammenfassung im Evidenzordner neu geschrieben. Die Abschlusswerte der Vergleichsverfahren sind Messungen aus den Läufen. Das erneute Anpassen der neuronalen Gewichte erfordert die Originaldaten.

**Nachträgliche Diagnose der Fachwahl.** Der [fünfte Workflow](../.github/workflows/pt11an-age.yml) untersucht die Zeit seit der letzten eigenen Wahl. Er verwendet vier ursprüngliche und vier zusätzliche Startwerte. Die Normalfassung verarbeitet die Zahl der Schritte seit der letzten Wahl geteilt durch zwölf. Die Variante wendet darauf zusätzlich den Tangens hyperbolicus an. Die Verfahrenswahl bleibt frei. Die Skala dieses einen Merkmals erreicht dabei höchstens eins. Der Versuch wurde nach Beobachtung einer stark einseitigen Wahl geplant. Er ist in der vollständigen Protokollsammlung enthalten und zählt nicht zu den Hauptkriterien.

**Korrektur der Pausenprüfung.** Die ursprüngliche Auswertung benutzte für die zweite und dritte Pause jeweils den zuletzt angehängten Zustand. Dadurch erhielten die drei Kopien unterschiedliche Vorgeschichten. Der Hauptlauf und die zyklische Zusatzkontrolle wurden mit drei unabhängigen Kopien desselben Endzustands wiederholt. Ein Regressionstest vergleicht jeden dieser Zustände mit einer eigenständig aufgebauten Kopie. Nur die korrigierten Werte gehören in die Auswertung.
