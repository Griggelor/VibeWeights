# PT12N6–N10 · Was kann dieser Wirt diesem Schüler noch beibringen?

2. Januar 2027 · [Ausgangspunkt N5](https://github.com/Griggelor/VibeWeights/commit/90ea51b197bc8eb53d9d3cfc1a1a8efd8e5a44cf) · [Plan](PT12N6_PLAN.md) · [Methoden](evidence/pt12/forage/METHOD.md) · [Lerncode](../src/vibeweights/forage12.py) · [Nachweise](evidence/pt12/forage/)

**Das richtige Vergleichspaar ist der Schüler vor und nach einer Lektion.** Gemma gab alle 24 Plurale im Unterricht richtig an. Auf 24 neuen Wörtern stieg ein leerer Schüler dadurch von 0 auf 21. Mit acht eigenen Vorbeispielen verschlechterte dieselbe Lektion den Schüler von 22 auf 21. Beim Lernen der Vergangenheit stieg der ebenso geschulte Schüler mit Gemma von 20 auf 23. Ein einziger Wert für Gemma würde alle drei Fälle verwechseln. Die Ursache des Schadens kann im Lernverfahren des Empfängers liegen, selbst wenn der Wirt korrekt antwortet.

## Ziel und Architekturentscheidung

Der Projektinitiator will den Symbionten nacheinander an möglichst viele öffentlich zugängliche Modelle anschließen. Er soll selbstständig Unterricht suchen, Nischenkenntnisse mitnehmen und einen allgemein starken, für ihn aber unergiebigen Wirt verlassen können. Der Schüler braucht dafür auch die Möglichkeit, auf einen Wirtskontakt ganz zu verzichten. Der jetzige Versuch öffnet die Auswahl für beliebige Quellenkennungen und testet vier konkrete Modelle. Ein automatisches öffentliches Modellverzeichnis und Modellimporte in großem Umfang gibt es damit noch nicht.

- [PT11X](PT11X_RESULTS.md) zeigte übersehene Lücken und Fehlalarme. [PT11FK](PT11FK_RESULTS.md) und [PT11FR](PT11FR_RESULTS.md) trennten verzögerte Folgen und Bedarfswechsel in Simulationen. N6 verwendet dieselbe Trennung von Entscheidung und späterer Rückmeldung. Die damaligen Nachfragemodelle laufen hier nicht mit.
- [PT11LM](PT11LM_RESULTS.md) liefert in N7 den tatsächlich ausgeführten, unveränderten [Schutzalgorithmus](../src/vibeweights/retention11lm.py). [LT](PT11LT_RESULTS.md) und [LV–LX](PT11LV_RESULTS.md) warnten bereits vor entgangenen Gewinnen durch zu strenge Prüfung und unzuverlässiger Übertragung auf fremde Quellen.
- [PT12C/D](PT12_RESULTS.md) bewertete Angebote aus drei festen Wissensgebieten. [N1–N5](PT12N_RESULTS.md) zeigte deutliche Kosten der Reihenfolge. Hier zählt, wie die eigenen Gewichte nach der Lektion an neuen Eingaben antworten. Die Reihenfolge der verfügbaren Wirte wird extern vorgegeben. Gegenwärtig kann der Schüler einen verfügbaren Wirt befragen oder auslassen. Freie Suche in einem Modellkatalog bleibt offen.

## N6 · Erst die Lücke, dann das Angebot

[Aufzeichnung auf GitHub](https://github.com/Griggelor/VibeWeights/actions/runs/53225103429) · [Fragen](evidence/pt12/forage/lessons.py) · [Aufnahme](evidence/pt12/forage/record.py) · [GGUF](evidence/pt12/forage/free_gguf.py) · [Prüfsummen](evidence/pt12/forage/captures.json) · [Auswertung](evidence/pt12/forage/results.json)

Vier echte eingefrorene Modellstände aus N5. Je ein englisches Beispiel im Prompt, freie Fortsetzung bis sechs Tokens, erstes lesbares Wort in Kleinschreibung. Kein A/B-Menü. Keine Gewichtskopie. Die drei Transformers-Läufe haben zusammen 4.893 Eingabetokens, Gemma 1.779 mit anderer Tokenisierung. Kein Geschwindigkeitsvergleich. Alle 384 Antworten ergaben lesbare Wörter. Das Labor prüft Revision und Gewichtsdigest sowie die Aufnahmeprüfsumme. Die Zahlen beziehen sich auf die verlangte Wortform. Ein Synonym kann sprachlich sinnvoll sein und die Aufgabe dennoch verfehlen.

| Direkte Treffer im Unterricht | Plural | Vergangenheit | -ing | Steigerung | Gesamt |
| --- | ---: | ---: | ---: | ---: | ---: |
| Qwen3 0.6B | 24 | 23 | 22 | 22 | 91/96 |
| Phi 1.5 | 24 | 24 | 19 | 22 | 89/96 |
| Granite 4.0 350M | 24 | 23 | 23 | 24 | 94/96 |
| Gemma 4 E2B Q4 | 24 | 24 | 24 | 24 | 96/96 |

Das sind die Lehrerwerte auf **anderen Wörtern** als die folgenden Schülerwerte. Zwei getrennte Agenten erstellten den ersten und zweiten Prüfungssatz ohne Kenntnis der jeweiligen Ergebnisse. Ein weiterer prüfte die ältere Auswahl und entwickelte Tests. Die Hauptentwicklung verantwortete Aufbau, Auswertung und Integration. Aufgabe, Demonstration, erlaubte Fragen, Merkmale und Prüfmaßstab sind vorgegeben. Die Schüler lernen eine dünn besetzte Gewichtsmatrix für Endungsänderungen aus Buchstaben und Vokal-/Konsonantenmustern. Daraus erzeugen sie eine Wortform auch für ungesehene Eingaben. Das Verfahren ist auf diese Wortbildung zugeschnitten. Der abgekoppelte Prozess bekommt Gewichte und Eingabewörter, keine Wirte, Lösungen, Beispielsammlung oder NumPy.

**Ablauf.** Je Fach 0, 4, 8 oder 12 eigene Vorbeispiele. Vier erste Kontrollfälle je Fach. Der Schüler priorisiert die zwei Fächer mit den meisten sichtbaren Fehlern und wählt je bis zu acht Wörter nach Fehlerähnlichkeit und Abwechslung. Eine getrennte Gewichtskopie darf auf den bisherigen Kontrollen mindestens einen Fehler beheben und keinen neuen erzeugen. Danach öffnen sich zwei weitere Urteile pro Fach. Bei einem neuen Schaden wird der Vorschlag verworfen. Ein Prüfnachweis bindet Angebot, Wirtsrevision, bisherige Gewichte, Kontrollen und Stufe. Die Prüfung kontrolliert die Zuordnung innerhalb des Versuchs. Sie beweist nicht, dass die externe Antwort wahr ist. Leere oder nicht darstellbare Antworten zählen zum Budget und werden getrennt vermerkt.

Hauptfolge Qwen, Phi, Granite, Gemma mit 0/4/8/12 eigenen Paaren in Tabellenreihenfolge. Anfangs 60 von 96, nach Qwen 89. 16 Fragen an Qwen. Phi und Granite erhalten keine Aufträge, weil noch keine weitere Lücke sichtbar ist. Nach späterem Feedback acht Fragen an Gemma, keine Übernahme. 24 von 64 möglichen Anfragen bei 48 eigenen Kontrollwörtern. Die Wirte wurden tatsächlich vollständig aufgezeichnet. Alle unten angegebenen Einsparungen sind Wiedergabe mit gezählten Zugriffen, keine ersparten Hardwareläufe.

| Vorunterricht | Start | Paarweise Prüfung | Blind ergänzen | Lokale Lehre aus Kontrollen | Nach Prüfung plus lokale Lehre | Anfragen mit Prüfung |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 0/4/8/12 | 60 | 89 | 89 | 89 | 89 | 24 |
| 4/8/12/0 | 63 | 81 | 85 | 89 | 91 | 48 |
| 8/12/0/4 | 61 | 85 | 87 | 87 | 89 | 56 |
| 12/0/4/8 | 64 | 85 | 85 | 90 | 90 | 16 |
| Alle leer | 0 | 83 | 83 | 90 | 90 | 64 |
| Alle zwölf | 89 | 89 | 89 | 89 | 89 | 8 |

Im Hauptfall ebenfalls 89 bei jedem einzelnen Wirt, bei einfacher Kontrollquote und bei jeder Reihenfolge. Themenrotation braucht dafür 64 Fragen, verschobene Antworten erreichen 60. Die sechs Rückfälle bei 4/8/12/0 entstanden im Plural. Die Kontrollen hatten zuvor eine Reparatur und keinen Schaden gezeigt. Die lokale Neulehre erhält die vollständigen korrekten Wörter. Ihr hoher Nutzen begrenzt die Aussagekraft eines Versuchs mit reichhaltiger externer Hilfe.

## N7 und N8 · Die alte Schutzregel und die eigene Übung

[Verfahren](evidence/pt12/forage/TRANSFER.md) · [Messwerte](evidence/pt12/forage/transfer.json) · [Gestufte Anfragen](evidence/pt12/forage/pilot.json)

Explorativ nach N6. Für jede Kombination aus vier Fächern, vier Vorwissensständen und vier Wirten eine eigene Lektion. Insgesamt 64 Lernlagen, mit 24 Schlusswörtern je Lage. Das sind 1.536 Bewertungen von 96 unterschiedlichen Prüfaufgaben. Alle Prüfungen nach Abkopplung. Der PT11LM-Adapter kodiert zwei mögliche Antworten und eine dritte Klasse für beiderseitigen Fehler. Er lernt aus zwölf eigenen Kontrollfällen je Fach, ob bei unterschiedlichem Gewichtsabstand ein Wechsel nützt. Das Ergebnis sind fünf Auswahlbits zwischen zwei privaten Köpfen. Der Modellname ist kein Eingabemerkmal.

| Bei 24 Wirtsbeispielen je Lage | Richtig | Gewonnen | Verloren |
| --- | ---: | ---: | ---: |
| Behalten | 992 | 0 | 0 |
| Vollständige Übernahme der Lektion | 1.393 | 414 | 13 |
| Übernahme nur bei Reparatur ohne Schaden auf Kontrollen | 1.386 | 394 | 0 |
| PT11LM nach Gewichtsabstand ohne Kontrollen | 1.345 | 353 | 0 |
| PT11LM gelernte Auswahl | 1.397 | 405 | 0 |
| PT11LM mit vierfachem Schadensgewicht | 1.393 | 401 | 0 |
| Nur lokale Lehre mit den zwölf richtigen Kontrollen | 1.420 | 428 | 0 |

Die strenge Kontrolle lehnte alle zwölf netto schädlichen Lektionen ab und übersah zwölf der 40 netto nützlichen. Selbst ein nachträglich bekannter höherer Lehrerwert auf denselben Unterrichtswörtern hätte fünf schädliche Lektionen zugelassen. Bei Phi verbesserte sich ein bereits gut vorunterrichteter Kopf von loudder auf louder. Dasselbe geschah nach Üben mit den eigenen Vorhersagen. Das Beispiel belegt keinen besonderen Wissensgewinn durch Phi.

N8 startet nur bei einer beobachteten Lücke, prüft acht Beispiele gegen den Elternstand und gegen dieselben Wörter mit eigenen Antworten und erweitert nur bei einem Vorteil. Bei 864 von 1.536 möglichen Zugriffen 1.363 Treffer und kein Verlust. Der Schüler verzichtet zwölfmal, stoppt 24-mal nach acht und erweitert 28-mal. Die vollständige Lektion wird 18-mal übernommen, zehnmal bleibt die kleinere bestehen. 339 der 371 neuen Treffer entstehen bei leeren Köpfen. Der große Anfangsgewinn ist kein Beleg für dauerhaftes Wachstum.

## N9 · Prognose für unbekannte Fächer und Wirte

[Versuch](evidence/pt12/forage/HISTORY.md) · [Daten](evidence/pt12/forage/history.json). Die Regression erhält je Prognose 36 ältere Lagen anderer Wirte **und** anderer Fächer. Eingaben sind Eigenschaften des eigenen Kopfes, Unterschiede und Wirkung von acht Pilotantworten. Keine neue Musterlösung im Zielgebiet. Der Nutzen der vollständigen Lektion wird aus früheren Korrekturen und Verlusten geschätzt. Die künstlich zusammengestellte Historie ist keine fortlaufende Biografie eines Modells.

Auf den 48 bereits vorunterrichteten Lagen verbessert sich der Ausgangsstand von 992 auf 1.047 bei 1.072 Anfragen. Ohne Vorauswahl 1.051 bei 1.152 Anfragen. Beide verlieren 13 alte Treffer. Vierfacher Schaden als Lernziel ergibt 1.026 mit ebenfalls 13 Verlusten. Der Ansatz erkennt die relevanten Risiken unzureichend. N7 und N9 unterscheiden sich im Zugang zu externen Urteilen.

## N10 · Gibt es einen Unterschied zur Eigenübung?

[Hypothese und Kriterien vor der zweiten Auswertung](https://github.com/Griggelor/VibeWeights/commit/bfcc1df7967a24f31ae84f4350047ce917e6526e) · [Entwicklung](evidence/pt12/forage/novelty.json) · [Neue Wörter](evidence/pt12/forage/fresh.py) · [Bestätigung](evidence/pt12/forage/confirmed.json)

Zwei Kopien lernen dieselben Ausgangswörter, eine mit den Antworten des Wirts, eine mit den Antworten des Schülers. Geben die Kopien später dieselbe Form aus, bleibt die ursprüngliche Antwort. Andernfalls gilt der Wirtsweg. Alle drei Varianten sind eigene Gewichte. Auch die gemeinsame Entscheidung wurde im isolierten Prozess nachgerechnet. Kein Zugriff auf neue Kontrolllösungen. Dieser Weg kostet zusätzliche Köpfe. Die Schwelle für acht Pilotwörter ist hier wie in N9 aus Unsicherheit bestimmt, bei N7 aus bekannten Fehlern.

| Vorunterrichtete Schüler, 24 Wirtswörter | Entwicklung richtig | Alte Treffer verloren | Neue Liste richtig | Gewonnen | Verloren |
| --- | ---: | ---: | ---: | ---: | ---: |
| Bisheriger Kopf | 992 | 0 | 964 | 0 | 0 |
| Immer ergänzen | 1.051 | 13 | 1.036 | 92 | 20 |
| Nur nach Gewichtsabstand | 1.003 | 0 | 990 | 26 | 0 |
| Nur abweichende Beispiele einlernen | 1.047 | 54 | 989 | 120 | 95 |
| Gegen Eigenübung prüfen | 1.055 | 1 | 1.024 | 68 | 8 |

Je Spalte 1.152 Entscheidungen über 96 Wörter. Im zweiten Satz 24 netto hilfreiche, 16 ausgeglichene und acht netto schädliche vollständige Lektionen. Der Zusatzschutz senkt Verluste um zwölf, lässt aber 24 Gewinne aus. Damit verfehlt er das Hauptziel, die Abstandsregel wird in der Trefferzahl übertroffen. Bei nur acht Wirtswörtern verbleiben 43 statt 75 Rückfälle und 1.001 statt 1.009 Treffer. Das Verhältnis wechselt auch zwischen Fächern. Bei den neuen -ing-Formen entgehen alle 16 möglichen Verbesserungen. Keine dieser Regeln wird zum allgemeinen Standard.

## Stand und nächste Entscheidung

Ein Wirt kann korrekte Antworten liefern und beim Empfänger trotzdem Schäden auslösen. Eine lokale Verbesserung kann ebenso gut aus Wiederholung entstehen. Widerspruch rechtfertigt eine Untersuchung, keine automatische Übernahme. Die Experimente verwenden sichtbare Ausgaben und unveränderte Modelle. Sie belegen weder direkte Gewichtsassimilation noch die automatische Entdeckung unbekannter Themen oder die Entwicklung eines allgemeinen Sprachmodells. Weltbildkern, aktive Population und Cale bleiben unverändert.

**N11.** Eine fortlaufende Lernhistorie pro Schüler, Fähigkeit, Wirtsrevision und Darstellung anlegen. Neue Themen sollen auch aus fremden Angeboten auftauchen können, wenn der Schüler selbst keine Lücke kennt. Ein kleiner Teil der Fragen prüft solche unbekannten Gebiete. Vor dem teuren Unterricht Eigenantwort einfrieren, nachher Übungsweg, Wirtsweg und Elternkopf auf getrennten Fällen vergleichen. Wo kein verlässliches Urteil vorliegt, die Entscheidung als ungeklärt führen. Prüffähige Aufgaben mit unabhängig ausführbaren Ergebnissen und seltenem echten Feedback priorisieren. Die Entscheidung nach weiteren eigenen Lektionen erneut prüfen. Eine hohe Modellqualität ist keine dauerhafte Freigabe.

Für den Ausbau auf viele öffentliche Quellen getrennte Adapter für Textausgaben, optionale Aktivierungen und kompatible Gewichtsteile verwenden. Im jetzigen Kern akzeptiert der Aufruf eine beliebige Revisionskennung und einen Lieferanten für Wortantworten. Die Aufzeichnung kennt nur die vier getesteten Modelle. Neue Quellen einzeln mit Herkunft, Nutzungserlaubnis, Formatanforderung und Aufwand binden. Keine automatische Ausführung fremden Modellcodes. Kein pauschales Herunterladen aller Modelle. Der nächste Nachweis muss verschiedene Wissensgebiete, ungleiche Kosten und einen anfangs starken Schüler umfassen.

## Nachbau und Qualitätssicherung

Python 3.12 und NumPy 2.3.5. Im Projektstamm für POSIX nach Installation von NumPy ausführen.

```sh
export PYTHONPATH=src:tests OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B -W error -m unittest test_forage12
for step in study transfer pilot history novelty confirm test_split
do
    python -B -W error "docs/evidence/pt12/forage/$step.py" || exit 1
done
```

Der [Offline-Workflow](../.github/workflows/pt12-growth.yml) liest die archivierten Antworten. Neue Modellkontakte sind nur im separaten [Aufnahmeworkflow](../.github/workflows/pt12-words.yml) vorgesehen. Keine Änderung des älteren PT12N-ZIP. Die neue Forschung liegt im Zweig. Lokal 80 PT12-Tests einschließlich 13 neuer Prüfungen bestanden, 13 zusätzlich optimiert wiederholt. Fünf weitere Kontrollen für Prüfworttrennung, ausgeschlossene Historien, Unabhängigkeit von Modellnamen und Reihenfolge. Alle sechs Berichte auch mit verändertem Hash-Seed reproduziert. Ein Agentenhinweis auf still verworfene Antworten führte zu getrennten Zählern für leere und ungeeignete Formen.

[PT11 und Studio](https://github.com/Griggelor/VibeWeights/actions/runs/53225893800) · [Bisherige PT12-Regression](https://github.com/Griggelor/VibeWeights/actions/runs/53225893754) · [N6–N8](https://github.com/Griggelor/VibeWeights/actions/runs/53225893752) · [Vollständiger Neuaufbau und N6–N10](https://github.com/Griggelor/VibeWeights/actions/runs/53226257583)

Auf [Kernstand 6b55652](https://github.com/Griggelor/VibeWeights/commit/6b55652f23c479f6434b3361b54ee21a850d5702) bestanden 3.375 PT11-Tests in 338,469 Sekunden, außerdem Studio und die bisherige PT12-Prüfung. Auf [Stand 401e86e](https://github.com/Griggelor/VibeWeights/commit/401e86e564b3cf59a772a670553b7c4107b53094) waren beide Jobs der erweiterten Offline-Prüfung nach zusammen 75 Sekunden Wandzeit erfolgreich. Die Folgeänderungen seit dem Kernstand betreffen Versuchsskripte, Daten, Workflow und Dokumentation. Lokale PT12-Tests in 3,266 Sekunden. Für den neuen Versuchsaufbau gab es keine abgebrochene Aufnahme und keine übersprungene Wirtsfamilie. Die erste Wortaufnahme liefert nur das erste ausgewertete Wort pro Antwort. Eine spätere Analyse ganzer Texte oder innerer Repräsentationen würde neue Messungen erfordern.
