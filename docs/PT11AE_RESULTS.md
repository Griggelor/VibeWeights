# PT11AE · Wie der Schüler eine neue Lösung findet und wieder abruft

22. Dezember 2026 · [Versuchsplan](PT11AE_PLAN.md) · [Bestätigung](PT11AE_CONFIRM.md) · [Daten](evidence/pt11/block11ae/results.json) · [Journal](DEVELOPMENT_LOG.md) · [Roadmap](ACTIVE_ROADMAP.md)

**Mehr vorhandene Wege auf ihre Eignung zu prüfen hilft dem Schüler beim Lernen.** Auf 32 neuen Lernlinien erreicht er bei gleichem Unterricht 76,44 statt 74,05 Prozent. Nach 24 eingeschobenen Lektionen gelingt der selbständige Sprachabruf in 63,97 statt 61,18 Prozent der Fälle. Beide vorab festgelegten Vergleiche gelingen. Zwei der acht neuen Aufgaben verschlechtern sich unmittelbar.

**Der größere Engpass ist jetzt der Abruf.** Auf denselben 32.768 Fällen nach der Pause sind mit direktem Zugriff auf die gefundene Lösung 4.061 zusätzliche Treffer möglich. Alte Wege bleiben verfügbar. Was der Schüler bei einer sprachlichen Aufforderung selbst wählt, kann sich trotzdem verschlechtern. Die Änderung bleibt vorerst auf Versuchskopien beschränkt.

## 1 · Vom ersten Vorschlag zur Entscheidung

Für 32 bisherige Linien je acht getrennte Aufgaben mit denselben 128 verdeckten Anwendungen, also 32.768 je Zeile. Sämtliche 768 Nachläufe stimmen mit PT11AD bei 0, 12 und 156 Antworten überein. Die instrumentierte Kopie liefert auch dieselben bezahlten Eingaben, dieselbe Wahl und denselben Folgezustand wie der Originalcode.

| Verlauf | Ohne Hilfe | 12 | 28 | 124 aktiv | 124 Trainingssieger | 156 gewählt | Beste verfügbare Lösung |
|:--|--:|--:|--:|--:|--:|--:|--:|
| Ausgang | 16.480 | 17.534 | 17.534 | 17.534 | 26.126 | 27.268 | 27.555 |
| Wiederholung | 16.431 | 17.550 | 17.550 | 17.550 | 21.227 | 26.264 | 26.861 |
| Breit | 16.843 | 18.926 | 18.926 | 18.926 | 23.091 | 26.155 | 26.999 |

Die zwölf Antworten bestimmen die vorläufige Lösung. Die nächsten 16 verändern die Absicht, eine Kombination zu speichern. Das geschieht im breiten Verlauf siebenmal. Auch beim Training an 96 Beispielen bleibt der bisherige Vorschlag im Einsatz. Der Trainingssieger ist ein zusätzlicher Messpunkt. Er hat unter den neu trainierten Kandidaten den kleinsten mittleren quadratischen Fehler auf den Lernbeispielen. Erst 32 Kontrollfälle können die Wahl verändern. Der beste neue Kandidat muss die vorläufige Lösung dort um mehr als 0,005 im mittleren quadratischen Fehler schlagen. Die letzte Spalte verwendet im Rückblick die meisten Treffer eines einzigen verfügbaren Vorschlags je Aufgabe einschließlich der vorläufigen Lösung. Sie dient ausschließlich der Diagnose.

**Zwei verschiedene Lücken.** Gegenüber dem Ausgang fehlen dem breiten Verlauf bei der besten verfügbaren Lösung 556 Treffer. Dazu kommen 557 mehr ungenutzte Treffer bei der Wahl (844 gegenüber 287). Das ergibt die beobachteten 1.113. Gegenüber Wiederholung liegt die Obergrenze des breiten Verlaufs bereits 138 höher. Seine Wahl lässt aber 247 Treffer mehr ungenutzt. So entsteht der Rückstand von 109. Die Obergrenze hängt auch von der Anzahl der Vorschläge ab. Sie zeigt weder eine erreichbare Wahlregel noch eine eindeutige Ursache.

| Verlauf | Vorläufige Lösung behalten | Mehr Treffer | Gleich viele | Weniger | Früher richtig, jetzt falsch | Neu richtig |
|:--|--:|--:|--:|--:|--:|--:|
| Ausgang | 0 | 255 | 0 | 1 | 2.721 | 12.455 |
| Wiederholung | 0 | 253 | 0 | 3 | 3.267 | 11.981 |
| Breit | 6 | 244 | 8 | 4 | 3.092 | 10.321 |

„Behalten“ zählt unveränderte Entscheidungen und ist in „gleich viele“ enthalten. Die letzten Spalten vergleichen einzelne Fälle nach zwölf und nach 156 Antworten. Das breite Vorwissen hebt den Einstieg an. Der Schüler verbessert sich in 244 von 256 Versuchen trotzdem weiter. Die Wiederholungsgruppe holt beim Lernen mehr auf.

## 2 · Identische Beispiele und größere Auswahl

Je Verlauf und Variante 39.936 Antworten auf 256 getrennten Kopien. Pro Kopie sind alle 156 Eingaben verschieden. Die 16 Bestätigungen und 32 Kontrollfälle bleiben gleich. Für die festen Fragen dienen die ersten zwölf von 64, für die festen Lernfälle die ersten 96 von 160. Die aktive Wahl mischt 48 zufällige mit 48 umstrittenen Lernfällen. Alle Zeitangaben sind summierte Sekunden der instrumentierten Lernroutine auf parallel arbeitenden Prozessen.

| Verlauf | Selbst gewählt | Nur 96 fest | Auch zwölf fest | 16 Quellen | Sekunden in dieser Reihenfolge |
|:--|--:|--:|--:|--:|:--|
| Ausgang | 27.268 | 26.828 | 26.828 | 27.242 | 11,34 / 11,56 / 11,12 / 14,03 |
| Wiederholung | 26.264 | 26.468 | 26.468 | 27.075 | 25,51 / 24,96 / 24,45 / 27,45 |
| Breit | 26.155 | 25.956 | 25.990 | 27.016 | 25,52 / 25,96 / 24,97 / 27,03 |

Beim selbst gewählten Unterricht teilen der breite Verlauf und die Wiederholung 1.663 von 3.072 Fragen sowie 20.555 von 24.576 Lernfällen. Gegenüber dem Ausgang sind es 1.488 bzw. 20.453. Hinzu kommen jeweils 12.288 identische Bestätigungs- und Kontrollfälle. Gezählt wird ausschließlich innerhalb derselben Linie, Aufgabe und Eingabeposition. Jeder Vergleich verwendet neu gestartete Kopien. Die Überlappung spart in der Messung keine Antworten.

Bei vollständig gleichen Fällen bleiben 838 Treffer Abstand zum Ausgang. Aktive Lernfälle helfen dem breiten Verlauf um 199 Treffer gegenüber festen 96, dem Ausgang um 440 und kosten die Wiederholung 204. Die beispielabhängige Auswahl erklärt einen Teil des Unterschieds. Eine allgemeine Umstellung auf feste Fälle wäre schlecht begründet.

### Was im Netz tatsächlich konkurriert

Vor der ersten Frage stehen am Ausgang 22–29 vorhandene Ausgänge, nach Wiederholung 117–166 und nach breitem Unterricht 152–205 zur Verfügung. Hinzu kommen 84–162, 468–906 bzw. 652–1.170 temporäre Kombinationen. Alle vorhandenen Ausgänge gehen in die Suche nach lokalen Bereichen und in die Rangfolge für Fehlerkorrekturen ein. Nur die ersten vier erhalten regulär eine trainierte Korrektur.

Auf den 96 Lernfällen vergleicht der Schüler die Fehler jedes Ausgangs mit konstanten, linearen und quadratischen Merkmalen dreier Messgrößen. Für die bestplatzierten Quellen lernt er jeweils eine logistische Wahrscheinlichkeit, die vorhandene Antwort umzudrehen. Ein weiterer Suchweg lernt eine lokale Ausnahme und ein logistisches Merkmal dazu. Zwei neuronale Varianten nutzen Rohdaten und sämtliche Ausgänge mit zwölf verborgenen Einheiten und 32 bzw. 128 Schritten. Ein unabhängiges Netz erhält nur Rohdaten. Damit entstehen neun trainierte Alternativen. Die breitere Vorauswahl ergänzt zwölf Korrekturen am Ende der Liste. Alle bisherigen Angebote und ihre Reihenfolge bleiben erhalten. Die Ranggrenze ist ein Versuchsbudget, keine Grenze für das Wachstum des Netzes.

| Verlauf | Gewählte Korrekturen | Lokale Ausnahme | Merkmal | Kurzes / langes Netz | Eigenes Netz | Vorhandener Weg |
|:--|--:|--:|--:|--:|--:|--:|
| Ausgang | 226 | 28 | 1 | 0 / 1 | 0 | 0 |
| Wiederholung | 207 | 20 | 14 | 5 / 10 | 0 | 0 |
| Breit | 157 | 47 | 15 | 13 / 17 | 1 | 6 |
| Breit, 16 Quellen | 204 | 35 | 4 | 1 / 8 | 0 | 4 |

Beim breiten Verlauf steigt die rückblickende Obergrenze von 26.999 auf 27.873, die echte Wahl von 26.155 auf 27.016. 116-mal gewinnt ein zusätzlicher Kandidat. 84 Versuche verbessern sich, 25 verschlechtern sich und 147 bleiben in der Trefferzahl gleich. In Gruppe A gewinnen 16 von 16 Linien, in B zwölf. Wiederholung gewinnt ebenfalls 811 Treffer. Selbst mit 16 Quellen bleibt der breite Verlauf 59 Treffer hinter der ebenso erweiterten Wiederholung. Eine allgemeine Überlegenheit des breiten Lehrplans folgt daraus nicht.

### Warum Kreis und Produkt unterschiedliche Hinweise liefern

| Beziehung im breiten Verlauf | Nach 12 | Vier Quellen | 16 Quellen | Obergrenze vier / 16 |
|:--|--:|--:|--:|--:|
| Kreisbedingung (56) | 2.318 | 3.198 | 3.587 | 3.311 / 3.645 |
| Dreierprodukt (57) | 2.767 | 3.238 | 3.202 | 3.320 / 3.333 |

Beim Kreis werden mit vier Quellen 14 Korrekturen, 15 neuronale Kombinationen und drei Merkmale gewählt. Mit 16 Quellen gewinnen 29 Korrekturen. Die zusätzliche Auswahl bringt 389 Treffer. Beim Produkt stammen 26 der 32 vorläufigen Lösungen direkt aus dem Bestand. Die Wiederholung liefert nach zwölf Antworten nur 1.982 Treffer. Später gewinnen in beiden Breiten je 18 lokale Ausnahmen. Trotz leicht höherer Obergrenze gehen 36 Treffer verloren. Das sind explorative Fälle. Der Schüler bekommt weder Beziehungen noch Lösungswege als Aufgabenbezeichnung.

## 3 · Hält der Effekt bei neuen Schülern und Aufgaben?

**Ja, nach beiden vorab festgelegten Vergleichen.** Auf 32 neuen Linien mit je 1.536 breiten Lektionen war die einzige Änderung, zwölf weitere Quellen für Korrekturen zuzulassen. Es gab pro Aufgabe dieselben 156 Lehrerantworten. 256 Paare auf acht neuen Beziehungen. Alle Prüfungen verwenden 128 Fälle je Aufgabe.

| Messung | Vier Quellen | 16 Quellen | Unterschied A / B | Gewonnene Linien A / B |
|:--|--:|--:|--:|--:|
| Unmittelbare Wahl | 24.264 | 25.048 | +386 / +398 | 12 / 12 |
| Beste verfügbare Lösung, rückblickend | 25.524 | 26.336 | +377 / +435 | 16 / 16 |
| Direkter Aufruf nach Pause | 24.186 | 25.024 | +464 / +374 | 14 / 12 |
| Sprachabruf vor Pause | 20.309 | 21.033 | +280 / +444 | 8 / 11 |
| Sprachabruf nach Pause | 20.046 | 20.963 | +399 / +518 | 10 / 11 |

Je Gruppe 16 Linien. Verlangt waren positive Summe und mindestens neun Siege je Gruppe bei der unmittelbaren Wahl und getrennt beim Sprachabruf nach der Pause. Gleichstände zählen nicht als Siege. Der Sprachabruf vor der Pause würde diese Linie in A verfehlen. Die Schwelle von 103 richtigen Anwendungen je Aufgabe erreichen unmittelbar 95 statt 67 von 256 Versuchen. Das ist eine einzelne Messung mit festem Budget. Die Zeit bis zum ersten Erfolg über drei Lernblöcke aus PT11AD wurde hier nicht erneut geprüft.

| Prüfaufgabe | Vier Quellen | 16 Quellen | Differenz | Sprachabruf nach Pause, vier / 16 |
|:--|--:|--:|--:|--:|
| 60 · Kreis in anderer Ebene | 3.166 | 3.525 | +359 | 2.625 / 3.108 |
| 61 · Produkt mit gedrehten Achsen | 2.705 | 2.772 | +67 | 2.289 / 2.301 |
| 62 · Kleinerer Kreis | 3.288 | 3.465 | +177 | 2.756 / 2.870 |
| 63 · Verschobenes Produkt | 2.745 | 2.688 | −57 | 2.177 / 2.157 |
| **Verwandt** | **11.904** | **12.450** | **+546** | **9.847 / 10.436** |
| 64 · Alternative Bedingungen | 3.123 | 3.210 | +87 | 2.516 / 2.598 |
| 65 · Produkt mit Zusatzbedingung | 2.968 | 2.943 | −25 | 2.284 / 2.281 |
| 66 · Summe oder Vergleich | 3.414 | 3.430 | +16 | 3.121 / 3.121 |
| 67 · Zwei Vorzeichen und Ausnahme | 2.855 | 3.015 | +160 | 2.278 / 2.527 |
| **Andersartig** | **12.360** | **12.598** | **+238** | **10.199 / 10.527** |

Die [Lehrerseite](../scripts/challenges11ae.py) kombiniert jede Gruppe einmal mit jeder der vier Grundaufgaben. Neue, je Linie zugeordnete Ortswörter und bekannte Verben bilden Hinweise. Der Schüler sieht keine Aufgabennummern oder Formeln. Die beiden Kreise tragen 536 der 784 zusätzlichen unmittelbaren Treffer. Beide Aufgabengruppen gewinnen insgesamt. Zwei Einzelaufgaben verlieren. Der Effekt ist damit stark von der Beziehung abhängig. Auch 32 unabhängige Lernlinien ersetzen keine große Vielfalt an Aufgaben.

### Was nach dem Unterricht erreichbar bleibt

Die Pause umfasst 24 Lektionen über die ersten zwölf vertrauten Aufgaben, vier Lernblöcke und 1.184 Antworten ohne weitere Antwort zur Zielaufgabe. Das zweite verdeckte Panel bleibt vor und nach dieser Pause identisch. Beim direkten Aufruf legt der Prüfstand fest, welcher Weg verwendet wird. Beim Sprachabruf muss der Leser auf denselben Eingaben ohne Hilfe einen Weg wählen. Die unmittelbare Wahl aus der ersten Tabellenzeile nutzt ein anderes Panel.

- Bei 16 Quellen erreicht die erzwungene Lösung nach der Pause 25.024, der eigenständige Abruf 20.963. Von den 4.061 Treffern Abstand entfallen 4.003 auf Versuche, in denen tatsächlich ein Weg hinzugefügt wurde. Siebenmal fehlt eine neue Aufnahme. Eine vorläufige Kombination wurde dabei nur extern rekonstruiert und ist keine gespeicherte Fähigkeit.
- Von 249 neuen Aufnahmen wählt der Leser nach der Pause 61 direkt wieder. Bei vier Quellen sind es 41 von 241. Ein anderer Weg kann ebenfalls richtig sein. In 18 von 256 Vergleichen ist die Sprachwahl bei 16 Quellen sogar besser als die erzwungene Lösung, in 176 schlechter. Das spricht gegen eine feste Bindung jedes Ausdrucks an den zuletzt aufgenommenen Weg.
- Mit 16 Quellen sinkt der Sprachabruf während der Pause um 70 Treffer, bei vier um 263. Der große Abstand zwischen erzwungener und selbständiger Anwendung ist daher kein Maß für Vergessen während der Pause. Bereits vor der Pause liegt der eigenständige Abruf deutlich niedriger.

## 4 · Unsicherheit, ältere Fähigkeiten und Schutz

Bei den neuen Aufgaben sind die ersten zwölf Antworten für beide Varianten gleich. 181 der 256 vorläufigen Lösungen machen mindestens fünf Fehler auf den folgenden 16 Bestätigungen. Diese Warnung ist eine externe Diagnose. Nach dem vollständigen Block erreichen mit breiterer Auswahl 58 der 181 markierten Versuche und 37 von 75 unmarkierten die Schwelle von 103. Eine pauschale Enthaltung würde auch spätere Erfolge verwerfen. Gegenüber der vorläufigen Lösung gehen bei der breiteren Wahl 3.795 zuvor richtige Anwendungen verloren und 8.562 gelingen neu. Vier Quellen verlieren 3.989 und gewinnen 7.972.

Direkte und sprachliche Prüfungen unmittelbar vor und nach dem Zielblock. Die Ergebnisse der beiden Varianten auf den alten Kontrollgruppen sind hier identisch. Pro Linie werden dieselben Anker auf acht getrennten Kopien geprüft. Diese Mehrfachprüfungen sind abhängig.

| Alte Prüfung | Fälle | Zuvor richtig | Verloren | Gewonnen |
|:--|--:|--:|--:|--:|
| Selten direkt gewählte Wege | 24.576 | 21.280 | 0 | 0 |
| Abhängige Wege | 652.032 | 542.896 | 0 | 0 |
| Vertraute Sprache 0–11 | 98.304 | 92.664 | 11 | 8 |
| Weitere Bedeutungen 12–35 | 196.608 | 157.144 | 163 | 128 |
| Revidierte Begriffe 36–39 | 32.768 | 30.696 | 1 | 0 |
| Spätere Begriffe 40–42 | 24.576 | 20.048 | 2 | 9 |
| Zufallsantworten 43 | 8.192 | 4.144 | 104 | 98 |

Als selten gelten hier bis zu drei private Wege mit höchstens einer Wahl über 43 frühere Texte, geordnet nach Nutzung und dann früher Position. Für die abhängigen Wege werden Verweise rekursiv verfolgt. Kurze und lange neuronale Verknüpfungen zählen vorsorglich als abhängig von allen älteren Ausgängen. Je 32 Fälle der ursprünglichen Aufgabe. Die rohen Vorhersagen der geprüften Wege bleiben exakt gleich. In der Sprachwahl gehen über die vier inhaltlichen Gruppen 177 Einzelerfolge verloren, 145 gelingen neu. Alte und revidierte Auslegung desselben Hinweises sind getrennte Prüfungen. Die Zufallskontrolle endet bei 4.138 von 8.192, nahe der Hälfte.

Alle 64 Linien bestehen die Prüfung von je 1.024 Kernfällen und 256 privaten Fällen sowie die Prüfung der übergeordneten Zustände. Die Kopien verändern weder die Ausgangsspeicher noch die bestehenden Gewichte. Alle verschiedenen Endzustände für die Pause werden serialisiert und neu geladen. Bei identischer Wahl und identischem Zustand wird die identische Fortsetzung einmal berechnet. Für Aufgabe 60 jeder neuen Linie zusätzlich mit ununterbrochener Fortsetzung vergleichen und den Zielblock durch Wiederherstellung des vorherigen Zustands plus erneuten Unterricht entfernen. Die bereinigten 24 Lektionen stimmen mit dem Kontrolllauf ohne Zielblock überein. Die Rücknahmeprüfung bezieht sich auf diese Stichprobe. Keine automatische Zusammenführung, keine Änderung des regulären Lernverfahrens.

## 5 · Aufwand, Reproduktion und Entscheidung

Auf den neuen Linien benötigen die Lernroutinen summiert 17,78 bzw. 19,84 Sekunden für je 256 Blöcke. Der Faktor 1,116 liegt unter dem Ziel von 1,5. Die zusätzlichen zwölf logistischen Modelle brauchen je acht Optimierungsschritte. Die Laufzeit umfasst Lernroutine und Instrumentierung ohne Unterrichtsvorbereitung, externe Prüfungen und Pause. Lokale Läufe mit je sieben Prozessen, teils parallel zu anderen Versuchen. Größter gemeldeter Prozesswert bei der Diagnose 98.380 KiB, bei der Bestätigung 108.968 KiB. Keine Messung am physischen Strix-Halo-Gerät.

- [Plan](PT11AE_PLAN.md) · [Diagnosecode und eingefrorene Aufgaben](https://github.com/Griggelor/VibeWeights/commit/b5ffb24505cc1d5eda6e8d6f17518449d6a9075a) · [Festlegung nach der Diagnose](https://github.com/Griggelor/VibeWeights/commit/59fe32450a416c1e1a2f0996beeb5741ac8fa962) · [Vergleich und Kostenrahmen](PT11AE_CONFIRM.md).
- [Rohdaten und Auswertung](evidence/pt11/block11ae/) · [Summen](evidence/pt11/block11ae/results.json) · [Laufzeiten](evidence/pt11/block11ae/timing.json). Je acht Dateien für Diagnose und Bestätigung in aufsteigender Linienfolge, je vier Linien pro Datei. In den fünf Trefferfeldern steht an vierter Stelle der Trainingssieger. Die aktive Wahl bei 124 ist identisch mit Feld drei. Index −1 bedeutet, dass die vorläufige Lösung bestehen bleibt. Quellen und Kandidaten entsprechen der Reihenfolge in den Feldern `sources`, `kinds` und `pool`.
- [GitHub Actions](https://github.com/Griggelor/VibeWeights/actions/runs/51130975769) bestand alle 664 Tests und 16 parallelen Neuaufbauten. Alle 64 unabhängig berechneten Prüfsummen stimmen mit den lokalen Ergebnissen überein. Die Folgekommits ergänzen Daten und Dokumentation. Lokale Teilkopie mit 22 verfügbaren Tests, davon neun neue. Die vollständige Testsammlung lief auf GitHub.

Im vollständigen Checkout unter Python 3.12 mit NumPy 2.3.5 die Summen prüfen oder alle Linien neu aufbauen. Der Neuaufbau benötigt keine lokalen Zwischenstände.

```bash
export PYTHONPATH=src PYTHONUTF8=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export OPENBLAS_CORETYPE=Haswell NPY_DISABLE_CPU_FEATURES=AVX512F
python -m unittest discover -s tests -p 'test_*11*.py'
python docs/evidence/pt11/block11ae/report.py | diff - docs/evidence/pt11/block11ae/results.json
for shard in {0..15}
do
  python tests/audit11ae.py "$shard" || exit 1
done
```

**Empfehlung für [PT11AF](ACTIVE_ROADMAP.md).** Die breitere Vorauswahl als geprüfte Vergleichsvariante behalten. Als Nächstes untersuchen, woran der Schüler selbst erkennt, wann ein vorhandener oder neuer Weg passt. Die Lücke beim Sprachabruf ist größer als der Gewinn durch zusätzliche Vorschläge. Der kontrollierte Versuch mit zwei Inhaltswörtern und binären Antworten belegt noch keine freie Sprachkompetenz und keine allgemeine höhere Schulstufe.
