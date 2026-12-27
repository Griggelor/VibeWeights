# PT11EH bis EH3 · Wie unterscheidet der Leser zwei Bedeutungen?

[Plan EH und EH2](PT11EH_PLAN.md) · [Plan EH3](PT11EH3_PLAN.md) · [Nachbau](COURSE11EG.md) · [Messarchiv](evidence/pt11/transfer11eg/index.json)

## Ein Wort, zwei Geltungsbereiche

In der erfundenen Theatergruppe steht „bravery“ für die Leitung, im Fußballverein für die Assistenz. Bei derselben Meldung mit Nina als Leitung und Paul als Assistenz ändert sich mit der getrennten Szenenbeschreibung die ausgewählte Person. „Courage“ kann zugleich auf dieselbe Rolle zeigen. Die 16 Zuordnungen stammen aus ausdrücklich vorgegebenen Lektionen. Der [Kontextleser](../src/vibeweights/world11eh.py) zählt in 24 Lehrsätzen, welche verschiedenen Sätze ein Wort enthalten. Nur Wörter einer einzigen Welt mit mindestens zwei Belegen geben den Ausschlag. Bei mehr als einer gestützten Welt oder ohne Beleg enthält er sich. Das bleibt eine Wortstatistik ohne Satzverständnis. Ein Gegenwort mit nur einem Beleg kann bei dieser Schwelle übersehen werden.

Die getrennten Matrizen lassen sich über Quelle, Welt, Hinweis und steigende Revision ändern. Aktive widersprüchliche Aussagen sperren nur die betroffene Zeile, auch bei einer Mehrheit. Der Versuch erzeugte zwei solche Konflikte und zwei falsche Revisionen sowie eine weitere gewollte Änderung. Nach Speicherung, Neustart, Rücknahme und Berichtigung stimmten alle 16 Zeilen mit der sauberen Kontrollfassung überein. Das Protokoll behielt die tatsächliche Historie. Andere Bezeichnungen derselben Rolle blieben erhalten. Der externe Prüfwert schützt nur, solange der Aufrufer ihn unabhängig von der Datei kennt.

### EH · Kontrollierte Reserve

[Messdaten](evidence/pt11/transfer11eg/worlds.json) · [Lauf](https://github.com/Griggelor/VibeWeights/actions/runs/52154953714/job/161274373050) · [Versuch](../scripts/contexts11eh.py)

| Auswahl | Richtig von 20 | Falsche Welt | Offen gelassen von 20 | Zugesagt bei 10 Kontrollen | Kosten |
|---|---:|---:|---:|---:|---:|
| Mindestens zwei Belege | 14 | 0 | 6 | 0 | 6 |
| Ein Beleg | 16 | 0 | 4 | 0 | 4 |
| Immer Theater | 10 | 10 | 0 | 10 | 90 |
| Vertauschte Welten | 0 | 14 | 6 | 0 | 76 |
| Immer enthalten | 0 | 0 | 20 | 0 | 20 |

Die Hauptregel bestand die vorab gesetzten Kriterien. Pro Arm folgten 23.040 numerische Abfragen für die acht Hinweise, konkurrierende Rollen und beide Richtungen. Der Hauptarm lieferte 2.688 richtige Einzelantworten, 1.152 fehlten, keine falschen. Eine einzelne Kontextentscheidung löst viele abhängige Fragen aus. Der Integrator kannte den ersten Satzbestand.

### EH2 · Wo mehr Unterricht schadet

[Messdaten](evidence/pt11/transfer11eg/more.json) · [Lauf](https://github.com/Griggelor/VibeWeights/actions/runs/52154998908/job/161274517599) · [Auswahl](../scripts/choose11eh2.py) · [Vergleich](../scripts/more11eh2.py)

Acht von 16 zusätzlichen Szenen auswählen, bevor ihre Welt bekannt ist. Die Regel bevorzugt unbekannte Wörter, die weitere Angebote teilen. Der erste Lauf brach vor der Auswertung ab. Eine angebotene Lektion enthielt „failed“, das die bestehende Operatorsperre zurückweist. Die gemeinsame Datendatei wurde bei der Fehlersuche vor dem ersten vollständigen Ergebnis eingesehen. Die Auswahl und Schwellen blieben unverändert. Eine gesperrte Lektion zählt für jede Strategie als verbrauchte Frage ohne Ersatz. Sie betraf auch die aktive Auswahl. Die Vorhersagen sind daher keine vollständig verblindete Bestätigung.

| Zwei Belege, neue Gruppe | Richtig von 20 | Unbelegte Zusagen von 10 | Kosten |
|---|---:|---:|---:|
| Ohne Zusatz | 3 | 2 | 25 |
| Aktive Auswahl | 4 | 2 | 24 |
| Erste acht | 4 | 2 | 24 |
| Alle 16 Angebote | 4 | 2 | 24 |
| Zufällige acht, Mittel über 32 Starts | – | – | 24,4375 |

Die aktive Auswahl verfehlte den geforderten Vorsprung. Die erste Reserve stieg von 14 auf 15. In der neuen Gruppe führte die schwächere Schwelle von nur einem Beleg bei aktiver Auswahl zu elf richtigen, sechs falsch eingeordneten und neun irrtümlich zugelassenen offenen Szenen. Zwei alte Treffer innerhalb dieser Gruppe gingen verloren. Kosten 69 statt 23 vor Zusatzunterricht. Allgemeine Wörter in neu gelernten Sätzen erhielten zu leicht das Gewicht einer Fachzuordnung. Im Hauptarm erzeugten die zwei offenen Fehlentscheidungen 384 unbelegte Einzelantworten.

### EH3 · Eine direkt aus Cale gewonnene Achse

[Messdaten](evidence/pt11/transfer11eg/axis.json) · [Lauf](https://github.com/Griggelor/VibeWeights/actions/runs/52155297289/job/161275463853) · [Auslese und Prüfung](../scripts/axis11eh3.py) · [Projektion](../src/vibeweights/axis11eh3.py)

Ein weiterer Autor stellte 24 neue eindeutige und 16 offene Szenen zusammen. Die sortierte unbeschriftete Liste stand vorab zur Verfügung. Beim Ableiten der Gewichte war die Datei mit den Zuordnungen ausgelagert. Nur die Lehrtexte aus EH bestimmen Zentrierung und Richtung. Die Eingangsvektoren der 351 Wörter benötigten 412 verschiedene R2-Zeilen. Die lokale Ergänzung enthält 302 Projektionen für Wörter außerhalb des Lehrwortschatzes. Ihre 4.556 Byte schließen das Wörterverzeichnis ein. Nach Entfernen des Spenders erfolgte die Prüfung mit dem eigenen Empfänger. Ein Wort außerhalb des vorab zusammengestellten Verzeichnisses hat keinen Projektionswert.

| Neue unabhängige Gruppe | Richtig von 24 | Falsche Welt | Zusagen bei 16 offenen Fällen | Kosten |
|---|---:|---:|---:|---:|
| EH unverändert | 0 | 0 | 4 | 40 |
| R2, Hauptregel 120/60 | 1 | 0 | 3 | 35 |
| Nur Gegenevidenz 60 | 0 | 0 | 3 | 36 |
| Vertauschte Vektoren | 0 | 0 | 6 | 48 |
| Zufallsvektoren | 0 | 0 | 4 | 40 |
| Schreibweise | 6 | 7 | 9 | 82 |
| Immer enthalten | 0 | 0 | 0 | 24 |
| Nebentest 80/40 | 2 | 0 | 1 | 26 |
| Nebentest 160/80 | 1 | 0 | 4 | 39 |

Kosten je Szene sind fünf für die falsche Welt, eins für die fehlende Antwort auf eine eindeutige Szene und vier für die Antwort auf eine offene Szene. Die Hauptregel verlor auf EH und EH2 jeweils zwei zuvor gelöste Fälle, trotz je eines neuen Treffers. Auf der neuen Gruppe ergaben die 32.256 nachgeordneten Abfragen 192 richtige und 576 unbelegte Antworten. Selbst die kostengünstigste Nebeneinstellung verfehlte die vollständige Enthaltung. Keine Wahl einer neuen Schwelle nach Sichtung der Ergebnisse.

**Entscheidung.** Der eigene Leser kann überlappende Zuordnungen erhalten und gezielt ändern. Die bisherige Kontextwahl trägt diese Funktion nur in einem begrenzten Rahmen. Wortähnlichkeit aus dem Spender ist kein hinreichender Grund für den automatischen Wechsel des Experten. Unbekannte oder gemischte Szenen sollen künftig eine gezielte Klärung auslösen. Indirekte Verneinungen wie „unrelated to“ werden vom Wortzähler nicht zuverlässig erkannt. Die Versuche schreiben keine Fakten und verändern keine aktive Population.
