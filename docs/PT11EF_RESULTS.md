# PT11EF · Zwei Bezeichnungen für eine Person

[Versuchsplan](PT11EF_PLAN.md) · [Gemessener Stand](https://github.com/Griggelor/VibeWeights/commit/f73232452356dd7cd03ba654e4e48a98b1d4e274) · [Prüflauf](https://github.com/Griggelor/VibeWeights/actions/runs/52143211096/job/161236748894) · [Messdaten](evidence/pt11/selection11eb/aliases.json)

**Keine Übernahme aus dem ersten Lauf.** Die R2-Eingangsvektoren lösten 457 von 552 erzwungenen Zweiervergleichen. Mit der vorab festgelegten Enthaltungsregel waren sie über alle Ablenkungen etwas günstiger als vollständige Enthaltung. Im Host lagen beide gleichauf. Der erste vollständige Block lieferte dort vier weitere Treffer, aber auch acht unbegründete Zuordnungen bei Kontrollwörtern. Beide Varianten verfehlten das vorab gesetzte Ziel eines Kostenvorteils in beiden Prüfungen.

## Was übertragen wurde

Die [Wortliste](../scripts/aliases11ef.py) enthält 24 englische Begriffspaare wie „doctor“ und „physician“ sowie zwölf Personenbezeichnungen ohne zugeordnetes Ziel. Der [Extraktor](../scripts/extract11ef.py) erhielt nur die 60 alphabetisch sortierten Wörter. Die Kompression kannte die beiden Wortlisten, aber keine Paarungen oder Handlungsrichtungen. Die künstlich perfekte Kontrolle verwendete dagegen die richtigen Paare. Sie bestätigte vor dem Spenderlauf, dass der vorhandene Rollenleser die zusätzliche Information verwerten kann.

Der [Arbeitsablauf](../.github/workflows/pt11ef-aliases.yml) lud fünf Dateien mit insgesamt 6.957.400.567 Byte aus [R2, Revision 5b39047](https://huggingface.co/parkingsoman/Qwen4-35B-A3B-5.9B-Reasoning-Core-MLX/tree/5b39047f897f55256877fd3b2c8127516fe4d198). Der native NumPy-Lauf las die W8-Einbettungen und die gemischten Ausgänge von Block 0 aus. Jeder Begriff folgte auf „The“. Nur die nachfolgenden Wortstücke gingen in den Mittelwert ein. 34 Wörter hatten ein Stück, 18 zwei und acht drei. Je Durchgang ergaben sich 60 Aufrufe, 154 Token einschließlich Artikel und 1.592.918.016 Multiplikationen mit Akkumulation allein in den ausgewählten MLP-Experten.

Für jede Auslesestelle zentrierte und normierte die [Auswertung](../scripts/associate11ef.py) die 60 Vektoren mit je 2.048 Komponenten. Sie rundete die Kosinuswerte auf 127stel. Jede Matrix enthält 36 × 24 vorzeichenbehaftete Einbytewerte und belegt mit Wortlisten und Kopfzeile 1.554 Byte. Eine Wahl verlangt mindestens 13 Punkte und sechs Punkte Vorsprung.

## Wortwahl über alle Ablenkungen

Jedes Ziel konkurrierte mit 23 Alternativen. Zu jedem der zwölf Kontrollwörter wurden alle 276 ungeordneten Paare geprüft. „Rang 1“ verlangt einen eindeutigen Sieg unter allen 24 Zielen. Die erzwungene Wahl zählt strikte Siege und Gleichstände getrennt. Die übrigen Spalten verwenden die Enthaltungsregel.

| Quelle | Rang 1 / 24 | Siege / 552 | Gleich | Richtig | Falsch | Offen | Unbegründet / 3.312 | Gewichtet |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| W8-Eingang | 11 | 457 | 9 | 202 | 21 | 329 | 156 | 538 |
| Block 0 | 7 | 409 | 7 | 232 | 37 | 283 | 366 | 712 |
| Zeichenfolgen aus zwei und drei Zeichen | 1 | 267 | 23 | 104 | 58 | 390 | 711 | 1.154 |
| Blockspalten um eins verschoben | 1 | 257 | 7 | 22 | 78 | 452 | 366 | 1.086 |
| Zufallsvektoren gleicher Breite | 0 | 197 | 61 | 0 | 0 | 552 | 0 | 552 |
| Vollständige Enthaltung | – | – | – | 0 | 0 | 552 | 0 | 552 |
| Künstlich perfekte Zuordnung | 24 | 552 | 0 | 552 | 0 | 0 | 0 | 0 |

**Kosten in beiden Tabellen.** Eine fehlende richtige Antwort kostet einen Punkt, eine falsche Wahl fünf einschließlich des fehlenden Treffers. Eine unbegründete Zuordnung kostet vier. Für gleiches Gewicht beider Gruppen multiplizieren wir den letzten Beitrag mit der Zahl positiver Fälle geteilt durch die Zahl der Kontrollfälle. Das ergibt bei der Wortwahl den Faktor 1/6 und bei den Meldungen den Faktor 2. Die Tabellen teilen den ganzzahligen Zähler `cost` der Messdatei durch 3.312 beziehungsweise 48. Vollständige Enthaltung kostet so 552 beziehungsweise 96 Punkte.

## Meldungen und Schlussprüfung im Host

Je Begriff gab es eine feste Ablenkung, zwei Kandidatenreihenfolgen und zwei Handlungsrichtungen. Die ersten vier Ergebnisspalten zählen Meldungen. Pro Verfahren prüfte der Host 144 Meldungen mit drei Namenspaaren und vier Regelfragen, zusammen 1.728 Anfragen. Die letzten beiden Spalten zeigen die ungewichteten Vorschläge und Kosten des Hosts.

| Verfahren | Richtig / 96 | Falsch | Offen | Unbegründet / 48 | Gewichtet | Host richtig / falsch / fehlend | Hostkosten |
|---|---:|---:|---:|---:|---:|---:|---:|
| EB2 ohne Zusatz | 24 | 24 | 48 | 24 | 360 | 96 / 192 / 288 | 1.056 |
| W8-Eingang | 32 | 8 | 56 | 0 | 96 | 128 / 32 / 256 | 384 |
| Block 0 | 36 | 4 | 56 | 8 | 140 | 144 / 48 / 240 | 432 |
| Zeichenfolgen | 16 | 12 | 68 | 20 | 288 | 64 / 128 / 320 | 832 |
| Verschoben | 4 | 16 | 76 | 4 | 188 | 16 / 80 / 368 | 688 |
| Zufall | 0 | 0 | 96 | 0 | 96 | 0 / 0 / 384 | 384 |
| Enthaltung, rechnerisch | 0 | 0 | 96 | 0 | 96 | 0 / 0 / 384 | 384 |
| Künstlich perfekt | 96 | 0 | 0 | 0 | 0 | 384 / 0 / 0 | 0 |

Der Zusatzpfad lieferte beim Eingang 40 und beim Block 48 Ereignisse. Eine falsche Person erzeugt beim Host sowohl einen falschen Vorschlag für ein anderes Paar als auch einen fehlenden Treffer beim richtigen Paar. Die feste Auswahl der Ablenkung ist entscheidend. Beim W8-Eingang blieben alle 48 Kontrollmeldungen offen, über sämtliche Wortkombinationen gab es dennoch 156 Fehlzuordnungen.

## Nachweis und Grenzen

Die zweite Extraktion bestätigte die temporären Tabellen bytegenau. Der Workflow entfernte den abgetrennten Spender vor der Auswertung und wiederholte die Auswertung in einem eigenen Prozess. Die SHA-256-Prüfsumme der wiederholten Messdatei lautet `77b1364d6311cb7ba695da87448b7cf7c64e1c435b8949d6b54583363dfda6ba`. Nur der Messbericht wurde als Artefakt hochgeladen. Spender und abgeleitete Gewichte wurden weder ins Repository übernommen noch für die aktive Population eingeschaltet. Der Lauf veröffentlichte keine Fakten.

Die [Korrektur nach der Messung](https://github.com/Griggelor/VibeWeights/commit/17f5c8e12c48344428d7a84e69bb72555c5a6956) erhält die Zuständigkeit des bisherigen Lesers für bekannte Verweise wie „former“ und „latter“. Außerdem weist sie boolesche, textuelle und komplexe Vektoren vor der Umwandlung zurück. Keine der sechs reservierten Markierungen kommt in den 60 Wörtern oder 144 Meldungen vor. Die verwendeten Matrizen sind reell und numerisch. Die Korrektur berührt daher keine dieser Eingaben. Die Zahlen beziehen sich auf den ursprünglichen Lauf.

Die Begriffe waren bei der Kompression sichtbar. Die vielen Varianten beruhen auf 24 Zuordnungen und zwölf Kontrollwörtern. Nur zwei Satzformen und je ein Verb pro Richtung wurden geprüft. Wortähnlichkeit allein belegt keine Personenidentität. Übertragung auf unbekannte Begriffe, Erhalt nach weiterem Unterricht und die Rechte für eine Weitergabe abgeleiteter Gewichte bleiben offen.

## PT11EF2 · Gegenseitige Wahl auf einem zweiten Wortschatz

[Vorab festgelegter Vergleich](PT11EF2_PLAN.md) · [Gemessener Stand](https://github.com/Griggelor/VibeWeights/commit/052baa370b8f31fde5fd01ec1526f0b1d35a3707) · [Prüflauf](https://github.com/Griggelor/VibeWeights/actions/runs/52143933141/job/161239058468) · [Messdaten](evidence/pt11/selection11eb/mutual.json)

**Die strengere Auswahl verfehlte das Hauptziel.** Auf der [zweiten Liste](../scripts/other11ef2.py) senkte sie die Kosten der W8-Eingänge bei den Meldungen von 76 auf 64. Über alle Ablenkungen stiegen die Kosten jedoch von 342⅓ auf 372. Von neun gespeicherten Verbindungen stimmten acht. Die falsche Verbindung blieb in der festen Stichprobe unentdeckt.

Die [neue Auswahl](../src/vibeweights/mutual11ef2.py) vergleicht jedes Hinweiswort mit allen 24 Zielen und jedes Ziel mit allen 36 Hinweiswörtern. Sie behält nur gegenseitige erste Plätze mit mindestens 13 Punkten und jeweils sechs Punkten Vorsprung. Bei der späteren Zweierwahl muss das gespeicherte Ziel zu den angebotenen Alternativen gehören. Die Schnittmenge behält nur übereinstimmende Verbindungen von Eingang und Block.

Entscheidend war die zweite Liste mit 60 anderen Wörtern, darunter mehr Familienbezeichnungen. Die Eingänge mussten in **beiden** Prüfungen günstiger sein als die dichten Eingänge, Enthaltung, Zufall, verschobene Spalten und Schreibweise. Für Block und Schnittmenge galt zusätzlich der Vergleich mit den ausgedünnten Eingängen ohne Zunahme falscher oder unbegründeter Aussagen. Alle drei Erfolgskriterien blieben unerfüllt.

### Dichte Matrizen vor der Auswahl

Die Kosten verwenden dieselbe Gewichtung wie in EF. Je Zeile stehen 552 positive Wortvergleiche und 3.312 Kontrollfälle den 96 positiven und 48 negativen Meldungen gegenüber. Die vier Zahlen je Prüfung bedeuten in dieser Reihenfolge richtig, falsch, offen und unbegründet. Für die erste Liste stimmten alle fünf Prüfsummen der neu erzeugten Matrizen mit EF überein.

| Liste | Quelle | Alle Wortvergleiche | Kosten | Feste Meldungen | Kosten |
|---|---|---:|---:|---:|---:|
| Erste, Entwicklung | W8-Eingang | 202 / 21 / 329 / 156 | 538 | 32 / 8 / 56 / 0 | 96 |
| Erste, Entwicklung | Block 0 | 232 / 37 / 283 / 366 | 712 | 36 / 4 / 56 / 8 | 140 |
| Zweite, Prüfung | W8-Eingang | 393 / 22 / 137 / 143 | 342⅓ | 68 / 12 / 16 / 0 | 76 |
| Zweite, Prüfung | Block 0 | 394 / 16 / 142 / 312 | 430 | 72 / 8 / 16 / 0 | 56 |

Die dichte Blockmatrix hatte auf der zweiten Liste die niedrigsten Kosten bei den festen Meldungen. Bei den Kontrollwörtern ergab sie dort keine unberechtigte Antwort, über alle Paarungen aber 312. Das erklärt, warum sich die Rangfolge gegenüber dem dichten Eingang im umfassenderen Vergleich umkehrt.

### Ausgedünnte Verbindungen nach Entfernen des Spenders

| Liste | Quelle | Stimmig / gespeichert | Alle Wortvergleiche | Kosten | Feste Meldungen | Kosten |
|---|---|---:|---:|---:|---:|---:|
| Erste | W8-Eingang | 6 / 6 | 138 / 0 / 414 / 0 | 414 | 24 / 0 / 72 / 0 | 72 |
| Erste | Block 0 | 5 / 5 | 115 / 0 / 437 / 0 | 437 | 20 / 0 / 76 / 0 | 76 |
| Erste | Schnittmenge | 4 / 4 | 92 / 0 / 460 / 0 | 460 | 16 / 0 / 80 / 0 | 80 |
| Erste | Schreibweise | 1 / 8 | 23 / 5 / 524 / 46 | 579⅔ | 4 / 0 / 92 / 0 | 92 |
| Erste | Verschoben | 0 / 5 | 0 / 5 / 547 / 0 | 572 | 0 / 0 / 96 / 0 | 96 |
| Zweite | W8-Eingang | 8 / 9 | 184 / 1 / 367 / 0 | 372 | 32 / 0 / 64 / 0 | 64 |
| Zweite | Block 0 | 7 / 8 | 161 / 1 / 390 / 0 | 395 | 28 / 0 / 68 / 0 | 68 |
| Zweite | Schnittmenge | 5 / 5 | 115 / 0 / 437 / 0 | 437 | 20 / 0 / 76 / 0 | 76 |
| Zweite | Schreibweise | 3 / 11 | 69 / 6 / 477 / 46 | 537⅔ | 12 / 0 / 84 / 0 | 84 |
| Zweite | Verschoben | 0 / 8 | 0 / 8 / 544 / 0 | 584 | 0 / 0 / 96 / 0 | 96 |
| Beide, je Liste | Zufall | 0 / 0 | 0 / 0 / 552 / 0 | 552 | 0 / 0 / 96 / 0 | 96 |

**Warum die Stichprobe zu günstig ausfällt.** Jede richtige Verbindung gewinnt gegen alle 23 Ablenkungen. Damit entsprechen 184 Treffer genau acht richtigen Verbindungen. Eine falsche Verbindung für einen positiven Begriff erzeugt nur dann einen Fehler, wenn gerade das falsch gespeicherte Ziel als Ablenkung angeboten wird. In den übrigen 22 Fällen bleibt die Wahl offen. Die Meldungen verwenden stets den siebten folgenden Begriff in alphabetischer Reihenfolge. Beide Satzrichtungen und beide Reihenfolgen prüfen daher dieselbe Ablenkung. Sowohl beim Eingang als auch beim Block entging der Stichprobe je ein Fehler. Die verschobene Kontrolle zeigt denselben Effekt mit acht Fehlern. Die Messdatei enthält keine Einzelzuordnung dieser Fehler.

Die Schnittmenge vermied auf beiden Listen die beobachteten Fehler. Auf der zweiten Liste deckte sie nur fünf von 24 Zielpaaren ab. Die niedrigere Fehlerzahl reichte bei 437 offenen Wortvergleichen für keinen Kostenvorteil. Auch die Unterschiede zwischen beiden Listen lassen sich wegen ihrer verschiedenen Zusammensetzung nicht allein der Methode zuschreiben.

### Isolierte Erweiterung und Rücknahme

Die [Auswertung](../scripts/confirm11ef2.py) zentrierte jede Liste getrennt. Für Liste zwei wurden 60 Aufrufe, 150 Token und 1.609.826.304 Multiplikationen mit Akkumulation in den gerouteten Experten erfasst. Nach Entfernen des Spenders und der dichten Matrizen lud sie je Verfahren zwei getrennte Einheiten aus Wortlisten und Indexpaaren. Beim W8-Eingang belegten diese 744 und 715 Byte. Überschneidungen der Vokabulare sind ausgeschlossen. Beide Alternativen müssen zur Einheit des Hinweisworts gehören.

Für alle sechs Verfahren stimmten die erfassten Ergebnisse der ersten Liste allein, nach Hinzufügen der zweiten und nach erneutem Laden nur der ersten Einheit überein. Das belegt die Rücknahme für getrennte Wortschätze. Gemeinsames Umlernen, Konflikte um dieselben Wörter und Erhalt nach weiterem Unterricht bleiben ungeprüft. Auch die zweite Liste war bei ihrer eigenen Kompression sichtbar. Kein Fakt wurde veröffentlicht. Der Neustart bestätigte `mutual.json` mit SHA-256 `d53257f3ccec3425ae0ebe9fc1d5b7b17b8ff30603e08e24b28722c24de667f9`.

## PT11EF3 · Welche acht Fragen lohnen sich?

[Vorab festgelegter Vergleich](PT11EF3_PLAN.md) · [Dritte Wortliste](../scripts/novel11ef3.py) · [Reihenfolge der Fragen](../src/vibeweights/inquiry11ef3.py) · [Labor](../scripts/teach11ef3.py) · [Messdaten](evidence/pt11/selection11eb/confirmed.json) · [Prüflauf](https://github.com/Griggelor/VibeWeights/actions/runs/52144610088/job/161241180774)

**Die Eingangsgewichte brachten vier bestätigte Verbindungen. Der Zusatz des ersten Blocks brachte eine fünfte.** Der Block allein brachte drei. Keine der drei lokalen Ja-Nein-Kontrollen fand unter ihren ersten acht Vorschlägen eine richtige Verbindung. Das vorab formulierte Hauptkriterium der Eingänge gegen diese Kontrollen und das Zusatzkriterium der Kombination sind in diesem Versuch erfüllt. Die Wortliste ist klein und eng vorstrukturiert. Für eine allgemeine Standardschicht und selbstständige Übernahme reicht dieser Befund nicht aus.

Die dritte Liste enthält 60 andere Wörter, davon 24 gesuchte Zuordnungen und zwölf Personenbegriffe ohne passende Zuordnung. Wieder sind nur die beiden alphabetischen Wortlisten, deren Trennung und die Annahme der Eindeutigkeit nötig, um acht Vorschläge zu bilden. Pro Verbindung zählt zuerst die Zahl der beidseitig eindeutigen Treffer nach EF2. Dahinter entscheiden die Abstände zu den stärksten Konkurrenten sowie die Ähnlichkeit. Beide Auslesestellen gemeinsam können so einen anderen Begriff an die Spitze bringen. Kein Wort wird zweimal erfragt. Die Wahl der Reihenfolge findet vor der ersten Antwort statt.

Der native erste Block durchlief 60 Aufrufe mit insgesamt 143 Token und 1.567.358.976 Multiplikationen mit Akkumulation in den gerouteten Experten. Die Wahl aus den Eingangsvektoren benötigt selbst keinen Block. Die gemeinsame Versuchsumgebung berechnete beide Varianten. Sie entfernte den Spender und beendete den Prozess mit den Vektoren und dichten Tabellen vor dem Unterricht. Im zweiten Prozess antwortete ein simulierter Lehrer anhand der vorgesehenen Paare nur mit Ja oder Nein. Ein Nein lieferte keinen Ersatz. Die verbleibende Einheit speichert die beiden Wortlisten und die bestätigten Indexpaare. Sie enthält kein Sprachmodell.

| Auswahl | Ja von 8 | Falsch / unbegründet ohne Prüfung¹ | Wortkosten vor → nach | Richtige Meldungen von 96 | Meldungskosten | Bytes des bestätigten Kopfs |
|---|---:|---:|---:|---:|---:|---:|
| W8-Eingang | 4 | 3 / 23 | 487⅓ → 460 | 16 | 80 | 678 |
| Block 0 | 3 | 3 / 46 | 525⅔ → 483 | 12 | 84 | 669 |
| Beide | 5 | 2 / 23 | 460⅓ → 437 | 20 | 76 | 685 |
| Zeichenfolgen | 0 | 4 / 92 | 629⅓ → 552 | 0 | 96 | 648 |
| Vertauschte Spalten | 0 | 6 / 46 | 606⅔ → 552 | 0 | 96 | 648 |
| Zufall | 0 | 6 / 46 | 606⅔ → 552 | 0 | 96 | 648 |

¹ Die beiden Zahlen zählen Fehlentscheidungen in 552 Wortvergleichen und 3.312 Negativfällen. Die acht Vorschläge können deutlich mehr als acht Entscheidungen beeinflussen. Bei perfekter Bestätigung blieb in allen Armen jede falsche Zuordnung aus. Der kombinierte Kopf löste 115 der 552 positiven Vergleiche und ließ 437 offen. Er erhielt fünf der 24 gesuchten Verbindungen. Die 685 Byte umfassen nur diese Zusatzeinheit. Der bestehende Rollenleser, Regeln und Unterricht kommen hinzu.

**Was der Block zusätzlich beitrug.** Gegenüber dem Eingang alleine kam die Verbindung für „bard“ und „poet“ hinzu. Die Auswertung zeigt das über die vier erfolgreichen Meldungen der Form 13 in der dritten Liste. Die anderen vier erfolgreichen Gruppen blieben erhalten. Ohne die jeweilige bestätigte Verbindung entfielen alle 23 dazugehörigen positiven Zweiervergleiche. Eine abgelehnte Frage zurückzuhalten änderte das Endergebnis nicht. Diese Messung prüft die Bedeutung einzelner Verbindungen auf den vorhandenen Wortpaaren. Sie misst keinen Transfer auf neue Bedeutungen.

**Stärkere Lehrperson.** Wenn die Lehrperson zu acht zufälligen Hinweiswörtern direkt den passenden Begriff oder die Auskunft „keiner“ liefert, sind unter den 36 Hinweisen im Mittel 5⅓ Treffer zu erwarten. Die Stichprobe mit 64 Startwerten ergab 5,5 und eine Spanne von zwei bis acht. Der kombinierte Ansatz übertraf diesen Mittelwert nicht. Freie Antworten geben pro Frage mehr Information. Wir haben keine zeitliche Ersparnis und keine bessere Gesamtwirtschaftlichkeit des Imports gemessen.

**Gegenprobe mit einer falschen Bestätigung.** Die erste abgelehnte Eingangsfrage wurde für die Diagnose nachträglich zugelassen. Das löste 23 unbegründete Zuordnungen aus. Die feste Satzstichprobe blieb identisch, einschließlich Prüfsumme über die Antworten. Die Rücknahme stellte die ursprünglichen Bytes und Ergebnisse wieder her. Dieser blinde Fleck führte unmittelbar zu EF4.

## PT11EF4 · Welche falschen Verbindungen entdeckt der Anwendungstest?

[Diagnoseprogramm](../scripts/coverage11ef4.py) · [Unabhängige Kontrolle](../tests/test_coverage11ef4.py) · [Messdaten](evidence/pt11/selection11eb/coverage.json) · [Prüflauf](https://github.com/Griggelor/VibeWeights/actions/runs/52145067164)

Die dritte Liste erlaubt 36 mal 24 mögliche einzelne Verbindungen. 24 passen zur vorgegebenen Lesart. Für die anderen 840 prüfen wir, ob sich eine falsche Zulassung im Host überhaupt bemerkbar machen kann. Jede Verbindung wird **einzeln künstlich aktiviert**. Es handelt sich um eine Prüfung des Tests selbst. Die Gewichte des Spenders werden dafür nicht erneut benötigt.

| Prüfmenge | Verschiedene Kandidatenpaare je Hinweis zusammengerechnet | Richtige Verbindungen sichtbar | Falsche Zuordnung sichtbar | Unbegründete Zuordnung sichtbar |
|---|---:|---:|---:|---:|
| Feste Auswahl aus EF3 | 36 | 24/24 | 24/552 | 24/288 |
| Erweiterte Auswahl | 696 | 24/24 | 552/552 | 288/288 |

Pro positivem Begriff muss jede der 23 Alternativen einmal neben dem richtigen Begriff stehen. Für einen Hinweis ohne gültige Zuordnung reichen zwölf disjunkte Paare, um alle 24 möglichen falschen Ziele einmal anzubieten. So entstehen 552 + 144 Paarungen. Die frühere Satzprobe konnte nur 48 von 840 möglichen Einzeldefekten sichtbar machen. 792 blieben strukturell unerreichbar. Die neue Auswahl erreicht alle 840.

Für jede erreichbare Verbindung wird je eine passende Paarung in zwei Richtungen durch den numerischen Host geprüft, einschließlich dreier Namenspaare und vier Regelabfragen. Unerreichbarkeit wird aus der Kandidatenmenge bestimmt und im Test gegen die tatsächliche Entscheidung des Einzelkopfs überprüft. Es wurden 1.728 beziehungsweise 20.736 Hostabfragen ausgeführt. Eine Rücknahme muss wieder zum bytegleichen leeren Kopf führen. Das Verfahren setzt das derzeitige eindeutige Bindungsverhalten voraus. Mehrere gleichzeitig fehlerhafte Zuordnungen, Konkurrenz zwischen überlappenden Wortschätzen, frei formulierte Sätze und mehrdeutige Personen sind damit nicht abgedeckt.
