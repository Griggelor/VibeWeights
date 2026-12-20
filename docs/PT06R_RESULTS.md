# PT06R · Einen anderen Partner wählen und später zurückwechseln

20. Dezember 2026 · [Vorabplan](PT06R_PLAN.md) · [Belastungsversuch](PT06R_FOLLOWUP.md) · [Forschungsdialog](PT06R_DIALOG.md) · [Roadmap](ACTIVE_ROADMAP.md)

**VibeWeights konnte die Zusammenarbeit nach zwei Rückmeldungen ändern und die anderen Themen behalten.** Das Ergebnis gilt für vier feste Satzmuster, vier bekannte Teilnehmer und eine Lehrperson, die richtige Antworten bestätigen kann. Zwei in sich stimmige falsche Rückmeldungen konnten das System auch in die falsche Richtung lenken.

## Ergebnis am neuen Kurs

[PT06N](PT06N_RESULTS.md) lernte zwei Belegungen von Grund auf. Hier blieben dieselben vier Profile, die Impulsbasis, die Sitzung und das SQLite-Journal erhalten. Zwei Leser beherrschen je zwei Formen. Zwei weitere Profile kennen Fakten. Beim ersten Wechsel meldet die bisherige Quelle für die Zeichenfragen einen plausiblen falschen Wert. Bei Spielzeug enthält sie sich. Farbe und Futter bleiben verlässlich. Beim zweiten Wechsel ist wieder der ursprüngliche Partner zuständig. Die Verteilung der Fakten über verschiedene Fälle stellt diesen Wechsel her. Kein Gewichtsstand wird heimlich ersetzt.

| Prüfung mit je 16 Fragen | Vorher | Nach dem Wechsel | Nach der Rückkehr |
|---|---:|---:|---:|
| Gelernte Einladung mit Korrektur | 16/16 | 16/16 | 16/16 |
| Jeweils vor der Korrektur eingefrorene Sitzung | – | 8/16 | 8/16 |
| Bisheriges Lernen an den beiden Fehlerfällen ohne Partnersuche | – | 8/16 | 8/16 |
| Gleichverteilung über alle drei möglichen Partner des Lesers | 16/48 | 16/48 | 16/48 |
| Direkter Zugriff auf die richtigen Fakten mit unterrichteter Grammatik | 16/16 | 16/16 | 16/16 |

[Unabhängig erstellter Kurs](evidence/pt06r/courses06r.json) und [vollständige Messung](evidence/pt06r/relearn_scores.json). Die Werte galten in beiden Durchläufen. Der zweite vertauscht die beiden Faktenprofile und verwendet Startwert 91 statt 0. Die 48 verschiedenen Prüfungsfragen wurden wiederverwendet. Jede der vier Fragenarten erreichte in jeder Phase 4/4. Die acht Fälle der beiden stabilen Themen blieben in jeder Phase richtig. Bei Entzug des eingeladenen Partners, der Einladung oder des Austauschs verschwand die Sachantwort in jedem der 288 einzelnen Eingriffe. Es gab keine falsche aktivierte Sachantwort in den korrigierten Abschlussprüfungen. Während des Umlernens waren die beiden Fehler je betroffenem Thema ausdrücklich Teil des Unterrichts.

Das getrennte [Versuchsskript](../scripts/trial_relearn06r.py) legt die Kontrollen als Kopien der noch unkorrigierten Sitzung an. Vor der Rückkehr beginnt auch die Kontrolle am Stand nach dem ersten Wechsel. Die folgenden Fragen erreichen die Testauswertung erst nach dem Unterricht. Im eingefrorenen Vergleich gab es vier falsche Antworten und vier Enthaltungen. Mit herkömmlichem Lernen ergaben sich acht Enthaltungen. Für die Gleichverteilung wird jeder mögliche Partner bei gleichem Einzelbudget tatsächlich eingesetzt. Der direkte Vergleich kennt alle richtigen Fakten ohne widersprechende Quellen. Er zeigt, wie einfach der Fall bei lokal verfügbarem Wissen ist.

### Warum das bisherige Verfahren hier ausfiel

Nach dem Ersttraining aktiviert sich nur der Leser. Seine Eigenaktivierung beträgt 0,385875 bei einer Schwelle von 0,35. Beide Mitglieder sind allein unzureichend. Liefert das Team eine falsche Antwort, hilft das Entfernen eines Mitglieds ebenfalls nicht. Die [bisherige Beitragsbewertung](../src/vibeweights/social_native_maturation.py) setzt in dieser Konstellation das Lernziel für die Eigenaktivierung auf null. Nach einem Schritt mit Lernrate 0,15 liegt der Leser bei 0,327994. In der zweiten Übung tritt niemand mehr an. Dem Leser fehlte die passende Quelle, seine Sprachfähigkeit war erhalten geblieben.

### Was die Korrektur ändert

Der [neue Beobachter](../src/vibeweights/relearn06r.py) ist ein eigener experimenteller Einstieg. Er verlangt ein echtes, natürlich zustande gekommenes Zweierteam mit einem selbst aktiven Leser und genau einer Einladung. Die ursprüngliche Episode und alle Vergleiche laufen ohne automatische Gewichtsänderungen. Ein Prüfer bewertet abgeschlossene Textvorschläge. Dem Leser werden weder die richtige Antwort noch die Zuständigkeit als Lernsignal vorgegeben.

1. Bei einem Fehlschlag bleibt der aktive Leser. Die übrigen möglichen Partner treten einzeln über die vorhandene Erkundung an. Die protokollierte Besetzung und die vollständige Abdeckung werden geprüft.
2. Genau ein Ersatzteam muss erfolgreich sein. Beide Einzelbeiträge müssen unzureichend sein und beide Mitglieder einen positiven messbaren Beitrag leisten. Die erste solche Beobachtung bleibt im Journal vorgemerkt.
3. Ein zweiter, anders besetzter Satz desselben Musters muss mit demselben Leser, erfolglosen Partner und Ersatz dasselbe Ergebnis liefern. Welt und Schlüssel müssen neu sein. Ein erfolgreicher Unterrichtsfall desselben Musters unterbricht die Serie. Andere Themen dürfen dazwischen liegen.
4. Die [vorhandene lineare Lernregel](../src/vibeweights/social_learning.py) ändert pro Beleg nur die beiden gerichteten Einladungsköpfe vom Leser zu den beiden Quellen. Ziele −1 und +1, Lernrate 0,2. Der erste Wechsel senkt den bisherigen Wert von 0,36 auf −0,1296 und erhöht den neuen von 0 auf 0,36. Bei der Rückkehr steigt der ursprüngliche wieder auf 0,277056. Einladungen brauchen mehr als 0,2 und einen empfangsbereiten Partner.
5. Die Gewichtsrevisionen und ihr eigener Vergleichsbeleg in `social_contrasts06r_v1` werden gemeinsam geschrieben. Veränderte Belege, zwischenzeitlich geänderte Köpfe oder uneindeutige Einladungen brechen den Schreibvorgang ab. Bereits protokollierte Einzelversuche bleiben erhalten. Nach Abbruch ist für einen neuen Versuch eine neue Episodenkennung erforderlich.

Die Studie vergleicht Eigenaktivierung und Empfang über ihre vollständige gespeicherte Historie. Alle Gewichte der anderen Themen und alle Gegenrichtungen blieben erhalten. Ein Neustart liegt zwischen den beiden Unterrichtsfällen und vor der Prüfung. Die [Tests](../tests/test_relearn06r.py) decken auch Gleichstand, fehlenden oder widersprüchlichen Ersatz, doppelte Eingaben, Genesung, beschädigte Belege und einen Abbruch nach dem ersten Gewichtsschritt ab. Die ursprünglichen Profile, die Sitzung und die Populationsrevision bleiben dieselben.

**Kosten je betroffenem Thema und Wechsel.** Zwei natürliche Versuche und vier alternative Paarungen mit jeweils sechs Textaufrufen ergeben 36 Aufrufe. Die Bewertungsfunktion läuft dabei 48-mal auf verschiedenen Textkombinationen. Zwei bestätigte Werte genügen für diese automatischen Vergleiche. Eine normale spätere Antwort benötigt sechs Textaufrufe. Die Ersterkundung kostete je nach Startwert 192 oder 240, das anfängliche Lernen 72 und die eingefrorene Trainingskontrolle weitere 72 Aufrufe. Die Kontroll- und Testmessungen kommen hinzu. In diesem Versuch ist die Korrektur günstiger als eine komplette Neueinrichtung. Die Zahlen sind keine Messung von Tokenkosten oder Laufzeit eines großen Sprachmodells.

## Derselbe Wortlaut und häufige Wechsel

„Welche Angabe zu Paket Enno in Esther ist das Zeichen, wenn die Farbe feststeht?“ Die feststehenden Quellen enthalten **Krone** und **Sanduhr**. Nach Unterricht an anderen Fällen folgt die wortgleiche Anfrage erst der ersten, dann der zweiten und schließlich wieder der ersten Quelle. Die externe Bewertung wechselt für diese Gegenprobe die gültige Referenz.

Im [Zusatzversuch](../scripts/trial_endurance06r.py) bleiben sogar die beiden Unterrichtsfragen gleich. Nur ihre bestätigten Antworten wechseln. [Messprotokoll](evidence/pt06r/endurance_scores.json) mit 24/24 erfolgreichen Wechseln zu je 36 Aufrufen und 72/72 richtigen Kontrollen an drei anderen Fragen. Das sind Wiederholungen an bekannten Beispielen. Die neue Einladung liegt nach 24 Wechseln bei 0,219515. Der Abstand zur Schwelle beträgt nur noch rund 0,0195. Andere Lernraten, stark verfestigte Einladungen und sich überschneidende Impulse sind offen.

**Fehlversuch mit absichtlich falschem Unterricht.** Eine einzelne irreführende Rückmeldung mit anschließend richtiger Bestätigung änderte keine Köpfe. Nach zwei zusammenpassenden falschen Angaben im 25. Zyklus erschien fälschlich Sanduhr statt Krone. Die Berichtigung mit zwei richtigen Belegen im 26. Zyklus stellte Krone wieder her. Eine veränderte Zuständigkeit und systematisch falsche Lehre sind allein aus dieser Rückmeldung nicht unterscheidbar. Falsche Vorschläge bleiben im Versuch. Es erfolgt keine automatische Antwortfreigabe.

## Wann Mutationen überhaupt infrage kommen

Die vier Teilnehmer der ersten Messung lösten die Aufgabe durch geänderte Zusammenarbeit. Sie blieben unverändert. Der [separate Wachstumstest](../src/vibeweights/gap06r.py) verwendet bekannte PT06N-Beispiele in einer Dreierpopulation mit freiem Platz und einem bisher ungenutzten Kanal. Zunächst werden alle drei Paare mit zwei Fällen gemessen. Keine automatische Populationserweiterung.

| Vorhandene Fähigkeit | Beobachtung | Folge |
|---|---|---|
| Drittes Mitglied kann die neue Form übersetzen | Nur gemeinsam mit dem Faktenpartner 2/2 richtig | Suche unterbleibt |
| Kein Mitglied kennt die Form | Alle sechs Paarversuche enthalten sich vollständig | Ein geprüfter Kandidat aus der begrenzten PT06N-Suche |

Beide Kontrollen benötigten je 36 Textaufrufe vor der Entscheidung. Die Mutation erfordert zusätzlich die 204 Aufrufe für die 17 Vertreter und zwölf zur Bestätigung. Nach der Prüfung war die frühere Fähigkeit in beiden Sitzungen weiterhin abrufbar. Der separate Prüfweg erhält Eltern- und Partnerkennung vom Versuchsaufbau. Er ist kein selbstständiger Wachstumstrieb im normalen Dialog. Die [Tests](../tests/test_gap06r.py) kontrollieren zudem die Populationsgrenze und das Verbot einer Mutation trotz vorhandener Antwort.

## Nachvollziehen und Grenzen

Im vollständigen Checkout mit den CPU-Abhängigkeiten des [Workflows](../.github/workflows/pt06r.yml) ausführen.

```sh
python -m pytest -q tests/test_relearn06r.py tests/test_gap06r.py tests/test_dialog06r.py
python scripts/trial_relearn06r.py
python scripts/trial_endurance06r.py
python scripts/lesson06r.py
```

Der [festgeschriebene Code](https://github.com/Griggelor/VibeWeights/commit/ad6d9e744715a764d2e0ebcb397c9c255ee4126e) stand vor Öffnen der Daten. Der [erste Lauf](https://github.com/Griggelor/VibeWeights/actions/runs/50660240017) bestand 23 Tests und stoppte noch vor der Auswertung. Im [ursprünglichen Material](https://github.com/Griggelor/VibeWeights/blob/294a6cf552c3854551f2b9fa3b72a9239e6467f7/docs/evidence/pt06r/courses06r.json) erschien Laterne als falsche Alternative für Zeichen und als richtige Spielzeugantwort in einer anderen Partition. Ausschließlich die Alternative wurde in Sanduhr geändert. Fragen, richtige Antworten, Software und Schwellen blieben erhalten. [Erste vollständige Messung](https://github.com/Griggelor/VibeWeights/actions/runs/50660345087). [Belastungsprüfung und bytegleiche Wiederholung](https://github.com/Griggelor/VibeWeights/actions/runs/50660666404). Die abschließenden Plattformbefunde stehen im GitHub-Entwurf.

Der Forschungsdialog verwendet ein temporäres Journal mit unverschlüsselten Testtexten. Alle Versuche setzen eine vertrauenswürdige lokale Umgebung mit einem schreibenden Prozess voraus. Für freie Syntax, mehrere gleichzeitig selbstaktive Leser, wechselnde Profilidentitäten und dauerhaften Betrieb mit echten Benutzerdaten fehlt die Abnahme. Für den nächsten Schritt sind die Reichweite einer Korrektur, unabhängige Bestätigung bei Widersprüchen und gezielter Widerruf wichtiger als weitere Mutationen.
