# PT11DT · Kann eine Korrektur einen gemeinsamen Lesefehler beheben?

[Vorab festgelegt](PT11DT_PLAN.md) · [Lernschritt](../src/vibeweights/rivals11dt.py) · [Auswertung](../scripts/remedy11dt.py) · [Messbericht](evidence/pt11/recipient11dm/remedy.json) · [Getesteter Stand](https://github.com/Griggelor/VibeWeights/commit/5fabb3755685d7df20686e4d4de91fd4b607f46b) · [Lauf mit Neustart](https://github.com/Griggelor/VibeWeights/actions/runs/52126324846/job/161182622998)

**Eine bestätigte Wortumstellung beseitigt alle 20 gezielt provozierten Irrtümer aus [DS](PT11DS_RESULTS.md).** Auf der [getrennten Liste](../scripts/rivals11dt.py) löst das Modell danach 32 von 128 Paaren vollständig, vorher 16. Der Gewinn betrifft eine einzige weitere Satzform. 32 falsche Zuschreibungen bleiben. Die Kosten der überarbeiteten Fassung liegen mit 192 weiterhin über den 128 Punkten einer vollständigen Enthaltung. Der lokale Fortschritt ist zu klein für einen allgemeinen Einsatz.

## Wie die Korrektur entsteht

Das Ausgangsmodell ist die gewählte Kombination aus [DR](PT11DR_RESULTS.md). Zwei ältere Sätze aus der ersten DR-Vorlage dienen nun als ein bestätigter Unterrichtskontrast. Der Lehrer bezeichnet die zutreffende Seite.

> By the chairs Amy helps Ben rather than the guide

> By the chairs Amy helps the guide rather than Ben

Die beiden Sätze enthalten dieselben Wörter gleich oft. Der Vergleich nach Wortmenge liefert keine Information über die richtige Seite. Der neue Lernschritt prüft, welche feste Zweierfolge in beiden Texten vorkommt und nur in der abgelehnten Anordnung unmittelbar neben einem Namen steht. Die Namen werden zu `#`, mögliche Verben und Pluralnomen zu `*`. Die Sperre lautet hier `rather than #`. Sie steht in einem eigenen, mit SHA-256 geprüften Paket von 49 Byte. Die Größenangabe umfasst weder den Elternleser noch die ausgeführte Software.

Der Host übergibt den korrigierten Kopf ausdrücklich. Der bestehende Leser bleibt separat verfügbar. Ein Widerruf übernimmt wieder die gespeicherten Komponenten des Elternstands. Es gibt keine Änderung der Population oder des persönlichen Weltbildkerns. Die Regel zur Musterbildung ist programmiert, der konkrete Inhalt stammt aus der gezeigten Reihenfolge. Die blinde Erkennung eines schlechten Lehrers war kein Teil dieses Versuchs.

## Acht neue Formen und acht neue Wortpaare

Zwei Namensrichtungen ergeben 128 Paare aus 256 Sätzen. Für ein vollständiges Paar braucht der Empfänger das richtige gerichtete Ereignis der ersten Aussage und Enthaltung bei der zweiten. Die Vierfachprüfung im Host folgt [DO](PT11DM_RESULTS.md). Kosten sind vier Punkte für einen falschen Vorschlag zuzüglich eines Punkts für jede fehlende richtige Antwort.

| Variante | Ganze Paare | Richtige Ereignisse | Ausgelassen | Falsch zugeschrieben | Kosten | Richtige Schlüsse | Unbelegte Schlüsse | Schlusskosten |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Unverändert | 16 | 64 | 64 | 48 | 256 | 256 | 192 | 1.024 |
| Nur Wortmenge | 16 | 64 | 64 | 48 | 256 | 256 | 192 | 1.024 |
| **Mit Korrektur** | **32** | **64** | **64** | **32** | **192** | **256** | **128** | **768** |
| Falsche Auskunft | 16 | 48 | 80 | 48 | 272 | 192 | 192 | 1.088 |
| Widerruf | 16 | 64 | 64 | 48 | 256 | 256 | 192 | 1.024 |

**Was sich übertragen hat.** Bei der Korrektur ging es um den Adressaten. Die neue Form 0 stellt den Akteur vor oder hinter dieselbe Wendung. Die Sperre überträgt sich damit auf die jeweils andere Rolle. Alle 16 Wiederholungen dieser Form profitieren. Form 4 gelingt bereits dem Elternstand. Die restlichen sechs Vorlagen werden weiterhin nicht vollständig gelöst. In Form 2 und 5 verwechselt der Leser eine abwesende Person mit einem Beteiligten. Bei Form 1, 3, 6 und 7 scheitert mindestens die positive Seite an der Eingangsprüfung. Es gibt keinen Beleg dafür, dass der Leser die Bedeutung austauschbarer Ausdrücke allgemein erlernt hat.

## Erhalt, Rücknahme und Reichweite

- Die 23.088 alten positiven Lesarten und die richtigen Entscheidungen auf DM, DQ, DR sowie der gezielten Erschwerung bleiben erhalten. Die 32 unbelegten Vorschläge der Erschwerung bleiben ebenfalls bestehen.
- Auf DR steigt die Zahl vollständiger Paare von 72 auf 96. Dieser Wert enthält den Unterrichtskontrast und gilt als Entwicklungskontrolle.
- Alle 960 Entscheidungen der regulären DS-Prüfung mit Einigung haben dieselbe Prüfsumme wie vor dem Eingriff. Es bleiben 400 richtige Schlussvorschläge, 80 fehlende und keine unbelegten. Die 20 gezielt erzeugten Fehler entfallen nur mit richtiger Korrektur. Nach Rücknahme kehren alle 20 zurück.
- Die vertauschte Auskunft erzeugt `# rather than`. Sie kostet auf DT 16 richtige Ereignisse. Eine kleine Datei kann eine ganze Gruppe von Entscheidungen ändern.
- Der lokale CPU-Lauf und der [GitHub-Lauf](https://github.com/Griggelor/VibeWeights/actions/runs/52126324846) lieferten jeweils nach Neustart denselben Bericht mit SHA-256 `802a2569fef385c3eef74966b63010b10ef0677e4be778d05f1c5a054fb37469`. Der [Nachbau](COURSE11DM.md) braucht für DT keine R2-Gewichte.

Das begrenzte Vorabkriterium für eine übertragbare Einzelkorrektur ist erfüllt. Die Aufgabe bleibt offen. Als Nächstes sollen unabhängige Gegenproben mit positiven und negativen Fällen die gesamte Bindung der Rollen prüfen, bevor ein weiterer Kopf ausgewählt wird.
