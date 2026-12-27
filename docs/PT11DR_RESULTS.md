# PT11DR · Wer ist an der Handlung beteiligt?

[Versuchsplan](PT11DR_PLAN.md) · [Code](https://github.com/Griggelor/VibeWeights/commit/740f00113763f68845408f4df227e0cb97f27091) · [GitHub-Lauf](https://github.com/Griggelor/VibeWeights/actions/runs/52125378215/job/161179599586) · [Messprotokoll](evidence/pt11/recipient11dm/contrast.json)

**Der gewählte Unterricht verfehlt das Ziel.** Mit acht selbst gewählten Antworten löst der Empfänger 72 von 192 vollständigen Satzpaaren, genauso viele wie der lokale Leser. Er verhindert 24 Fehlmeldungen, verliert aber 48 bisherige Treffer und gewinnt 24 andere. Seine Fehlerkosten sinken von 264 auf 192. Das entspricht vollständiger Enthaltung und liegt über dem Zufallsmittel von 178,125. Kein Austausch des Lesers und keine Veröffentlichung von Fakten.

## Was wurde geprüft?

In der [getrennt erstellten Reserve](../scripts/contrast11dr.py) stehen beide Namen, Verb und Pluralnomen in jedem Satz genau einmal. Eine kleine Änderung kann den Adressaten wechseln, die Handlung verneinen oder die Zuordnung unsicher machen. Beispielsweise handelt im ersten Satz eine Person an der zweiten statt am Begleiter. Im zweiten handelt sie am Begleiter statt an der zweiten Person. Hier bleibt sogar die Wortmenge gleich. Ein Paar zählt nur, wenn der Leser im ersten Satz Akteur, Verb und Adressat richtig erkennt und sich beim zweiten enthält.

Acht Vorlagen, zwölf Wortpaare und zwei Namensrichtungen ergeben 384 verschiedene Sätze. Die 192 Paare sind voneinander abhängig. Pro Vorlage gibt es 24 Wiederholungen. Die beiden Namen sind vorgegeben.

Der [Lerner](../src/vibeweights/contrast11dr.py) erhält 24 [Unterrichtspaare](../scripts/contrasts11dr.py) mit neutralisierter Reihenfolge. Er bevorzugt Fälle, in denen er auf beiden Seiten dieselbe Handlung erkennt. Bei gleichem Entscheidungsverhalten bevorzugt er neue Unterschiede in maskierten Wortfolgen. Der Lehrer nennt die bestätigte Hälfte und das Verb. Das gibt mehr Information als ein einzelnes Ja oder Nein in DO. Der [festgelegte Unterricht](../scripts/pairs11dr.py) wählte die Indizes 8, 1, 4, 5, 13, 22, 16 und 23. Die Wahl der Fragen und die Antworten stammen aus unterschiedlichen Schritten. Der Lehrer stellt die Kontraste bereit.

## Hauptprüfung und getrennte Eingriffe

Die [Auswertung](../scripts/compare11dr.py) zählt Fehlaussagen auf negativen Sätzen unter „Unbelegt“ und falsche Lesarten auf positiven unter „Verwechselt“. „Fehlt“ zählt ausgelassene positive Ereignisse. Eine unbelegte Aussage kostet vier Punkte, ein ausgelassenes Ereignis einen und eine Verwechslung fünf, weil zugleich das richtige Ereignis fehlt. Niedrigere Kosten sind besser. „Verloren“ zählt konkrete Treffer des lokalen Lesers, unabhängig von anderswo gewonnenen Treffern.

| Variante | Ganze Paare | Richtig | Fehlt | Unbelegt | Verwechselt | Verloren | Kosten | Schlusskosten |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Lokal | 72 | 120 | 72 | 48 | 0 | 0 | 264 | 1.056 |
| Bisheriger DO-Stand | 72 | 120 | 72 | 48 | 0 | 0 | 264 | 1.056 |
| Vollständige Enthaltung | 0 | 0 | 192 | 0 | 0 | 120 | 192 | 768 |
| DO und Sperre für Einzelkandidaten | 72 | 120 | 72 | 48 | 0 | 0 | 264 | 1.056 |
| Dazu neue Beteiligungssperre | 48 | 72 | 120 | 24 | 0 | 48 | 216 | 864 |
| DO und Einzelkandidatensperre mit lokaler Zusatzlektion | 96 | 144 | 48 | 48 | 0 | 0 | 240 | 960 |
| **Alle drei Eingriffe, acht Antworten** | **72** | **96** | **96** | **24** | **0** | **48** | **192** | **768** |
| Alle drei Eingriffe, 24 Antworten | 96 | 120 | 72 | 24 | 0 | 24 | 168 | 672 |
| Beide Sperren und DJ-Rohvergleich | 68 | 92 | 96 | 24 | 4 | 48 | 212 | 816 |
| Beide Sperren und DL2-Vergleich | 56 | 80 | 112 | 24 | 0 | 48 | 208 | 832 |

**Woher kommen Gewinn und Verlust?** Die Einzelkandidatensperre mit dem Muster `the *` hat auf DR keine Wirkung. Die lokale Zusatzlektion löst alle 24 bisher offenen positiven Sätze der Vorlage 7 mit „really“. Ohne die neue Beteiligungssperre verbessert sie den Schlussvergleich und bewahrt alle lokalen Treffer, lässt aber 48 Fehlmeldungen stehen. Mit beiden Sperren fällt die Zahl der Fehlmeldungen auf 24. Dafür gehen alle positiven Treffer der Vorlagen 3 und 6 verloren. Bei Vorlage 6 verschwinden beide Seiten aus der Ausgabe. Die falsche Zuschreibung an die bloß anwesende Person entfällt, die richtige Handlung ebenfalls. Bei Vorlage 0 bleibt der Wechsel des Adressaten in allen 24 Fällen unerkannt. Die gewählte Kombination löst nur die Vorlagen 2, 4 und 7 vollständig. Die Nummerierung beginnt bei null.

**Schlussfolgerungen.** Der Host prüft pro Satz beide Richtungen mit je zwei Polaritäten. Für die gewählte Variante ergeben sich aus 1.536 Anfragen 384 richtige, 384 fehlende und 96 unbelegte Antworten. Davon sind 48 unbelegte Ja- oder Nein-Antworten. Die restlichen 672 Anfragen bleiben zu Recht offen. Der lokale Leser hatte 480 richtige und 192 unbelegte Antworten. Die niedrigeren Schlusskosten erfüllen den geforderten Erhalt aller Treffer nicht. Der Lauf umfasst auf DR 27.648 Hostanfragen für zehn Hauptvarianten und acht Einzelentzüge. Die Zufallsauswahlen wurden nur auf Ereignissen geprüft.

## Unterricht, Zufall und Widerruf

64 Zufallsauswahlen mit je acht Antworten lösen im Mittel 97,125 Paare bei Kosten von 178,125. Bei 44 Auswahlen liegen die Kosten unter 192, bei zehn gleichauf und bei zehn darüber. 49 Auswahlen lösen mehr Paare als der gewählte Unterricht, 15 gleich viele. Der Vergleich gilt für diesen Unterrichtspool. Alle 24 Antworten kosten dreimal so viele Auskünfte und dienen als Kontrolle.

Beim Einzelentzug der zuerst gewählten Antwort steigen die vollständigen Paare von 72 auf 96 und die Kosten sinken auf 168. Ohne die siebte Antwort steigen die Kosten auf 264 bei weiterhin 72 Paaren. Die übrigen sechs Entzüge ändern diese beiden Summen nicht. Die erneute Aufnahme jeder Antwort stellt die drei gespeicherten Komponenten bytegleich wieder her. Eine nachträgliche Auswahl anhand dieser Reserve wäre kein unabhängiger Erfolg.

## Tatsächliche Zugriffe auf die abgelösten Wortköpfe

Die [beiden aus Cale-R2 abgeleiteten Wortköpfe](PT11DJ_RESULTS.md) wurden als eigene Vergleichswege ausgeführt. Ein [separater Zähler](../scripts/gaps11dm.py) erfasst jeden Funktionsaufruf einschließlich Enthaltung. Die Auswertung prüft den Zähler gegen die protokollierte Pfadwahl und beim Host gegen die vierfache Anzahl. Die ursprünglichen Dateien `relations.safetensors` und `sparse.vw` dürfen dabei im Versuchsverzeichnis nicht vorhanden sein. Ein vollständiger Cale-Modelllauf findet hier nicht statt.

| Gruppe | Direkte Aufrufe je Kopf | Zusätzliche Hostaufrufe je Kopf |
|---|---:|---:|
| DR | 24 | 96 |
| DM und DQ | 0 | 0 |
| Gezielte Erschwerung | 160 | 640 |
| Gesamt | 184 | 736 |

Jeder Kopf wurde 920-mal aufgerufen. Auf DR lieferte DJ in 24 Versuchen 20 richtige und vier falsche Lesarten. DL2 lieferte acht richtige und 16 Enthaltungen. Die lokale Zusatzlektion traf alle 24. Beide Wortköpfe verbessern sich gegenüber den Sperren allein, bleiben aber hinter dem lokalen Zusatzunterricht zurück. Der gewählte lokale Weg selbst benötigte keinen der beiden Wortköpfe.

## Erhalt und Grenzen

Alle **23.088 früheren Aufgaben** wurden mit den acht gewählten Antworten weiterhin richtig über den lokalen Pfad gelesen. Diese Kontrolle betrifft eine eigene Liste. Die 48 verlorenen Treffer auf DR liegen außerhalb dieser Liste. Die folgenden Entwicklungskontrollen waren vor der Hauptprüfung bekannt.

| Gruppe | Richtige Ereignisse | Fehlende Ereignisse | Unbelegte Aussagen | Befund |
|---|---:|---:|---:|---|
| DM | 352 | 32 | 0 | Ergebnis wie beim bisherigen DO-Stand |
| DQ | 192 | 0 | 0 | Die Einzelkandidatensperre allein entfernt alle 48 Fehlmeldungen |
| Gezielte Erschwerung | 128 | 0 | 32 | Alle 32 Fehlmeldungen sind neu gegenüber dem lokalen Leser |

Mit allen 24 Antworten entfallen die 32 Fehlmeldungen der erschwerten Gruppe. Gleichzeitig gehen auf DQ 24 Treffer verloren. Auch mehr Unterricht gewährleistet somit keinen Erhalt. Die erste Entwicklungsfassung hatte laut Plan 2.312 alte Treffer blockiert. Der endgültige Versuch schützt zusätzlich die fünf positiven Bestätigungen aus DO und übernimmt dessen bisherigen Stand.

**Reichweite des Nachweises.** Die getrennten Eingriffe zeigen, welche Komponente bei festem Material die Ausgabe verändert. Die Paare prüfen, ob der Leser auf einen Wechsel im Satzkontext angemessen reagiert. Auch eine auswendig gelernte Wortfolge kann das bei einzelnen Vorlagen leisten. Für frei formulierte Berichte, eigenständige Ermittlung der Beteiligten oder eine zuverlässige Quellenprüfung fehlt der Nachweis. Die nächste Prüfung sollte besonders unterscheiden, ob ein Name einen Beteiligten oder eine anwesende dritte Person bezeichnet.
