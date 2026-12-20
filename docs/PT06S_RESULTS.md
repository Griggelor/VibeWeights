# PT06S · Eine Tatsache berichtigen oder die Zusammenarbeit ändern?

20. Dezember 2026 · [Vorabplan](PT06S_PLAN.md) · [Zusatzversuch](PT06S_PANEL.md) · [Dialog zum Nachvollziehen](PT06S_DIALOG.md) · [Roadmap](ACTIVE_ROADMAP.md)

**Bei denselben drei Hinweisen pro Frageform und insgesamt gleich vielen Textaufrufen stieg die Trefferzahl von 8/16 auf 16/16.** Die bisherige Regel lenkte nach zwei übereinstimmenden Hinweisen das ganze Thema um. Ein nachträglicher Gegenbeleg reichte dann nicht mehr zur Reparatur. PT06S bewertet den Gegenbeleg vor der Änderung. Für einen Einzelfall fragt der Dialog ausdrücklich nach der Reichweite. Ob eine allgemeine Änderung gewollt ist, bestimmt die Lehrperson.

## Was tatsächlich lernt

Der [Dialog](../src/vibeweights/dialog06s.py) bietet „Nur dieser Fall“ und „Ganze Frageform“ an. Der [Lernmechanismus](../src/vibeweights/scope06s.py) trennt die Folgen.

| Auswahl | Dauerhaft wirksame Änderung |
|---|---|
| Nur dieser Fall | Der aktive Leser bestimmt Welt, Beziehung und Schlüssel. Die bestätigte Ausnahme wird protokolliert. Der bestehende [Faktenspeicher](../src/vibeweights/link_weights.py) rekonstruiert aus den gültigen Einträgen die Zuordnungen in den lokalen Gewichten. Für die Adresse gilt der jüngste gültige Eintrag. |
| Ganze Frageform | Der Mechanismus vergleicht den bisherigen Partner und die beiden Alternativen mit demselben Leser. Nur ein eindeutig hilfreicher Ersatz, den alle Fälle gemeinsam bestätigen, ändert die zwei gerichteten Einladungen über die [bisherige Lernregel](../src/vibeweights/relearn06r.py). Nur die beiden Lehrbeispiele erzeugen Gewichtsschritte. |
| Prüfung | Der Unterrichtsdialog prüft die lokale Ausnahme zuerst. Sonst antwortet die natürliche Gruppe. Die Rückmeldung dient nur zur Auswertung. Der Dialog nennt das Prüfergebnis. |
| Widerruf | Ein bestätigter Gegeneintrag nimmt die bezeichnete Korrektur aus der Auswertung. Lokale Gewichte werden aus den übrigen Einträgen berechnet. Bei Einladungen wird nur die betroffene Koordinate auf ihren Ursprung zurückgeführt. Die verbleibenden gültigen Wechsel werden dort in Reihenfolge erneut angewendet. |

Beispiel aus dem [Prozesstest](../tests/test_lesson06s.py). Für Elina in Edgar wird das Zeichen Quarz bestätigt. Ein späterer Wechsel für die Zeichenfrage führt bei Kira in Konrad von Blitz zu Flügel. Elina bleibt bei Quarz. Der Widerruf des Wechsels stellt Blitz wieder her. Erst der Widerruf der Ausnahme stellt auch für Elina den ursprünglichen Wert Sonne wieder her. Quarz kam für Elina in keiner der beiden Quellen vor.

Die lokalen Ausnahmen gehören zum Einstieg PT06S. Eine direkte Abfrage der zugrunde liegenden sozialen Laufzeit allein sieht nur deren Material. Das ist bei den Partnervergleichen beabsichtigt. Ein bereits lokal überschriebener Fall darf für seine Frageform weder als Lehrbeispiel für einen Partnerwechsel noch als unabhängige Kontrolle dienen. Die Wortfolge erkennt der vorhandene [Sensor](../src/vibeweights/perception06n.py). Eine einmal gelernte Frageform bleibt in dieser Übung fest.

## Neuer Hauptversuch

[56 synthetische Fragen](evidence/pt06s/courses06s.json) in vier Familien. Je zwei Vorführungen, Übungen, Einzelfälle, Hinweise auf eine Änderung und Kontrollfragen sowie vier Prüfungsfragen mit neuen Namen. Innerhalb eines Bereichs enthalten die zwei Fragenarten jeweils dieselben Wörter in anderer Reihenfolge. Die erste Kontrollfrage je Familie ist im Hauptvergleich vorab festgelegt. Die zweite dient zusätzlichen Gegenproben. Außerhalb der ersten Übungen liefern die beiden Quellen widersprüchliche Fakten.

Im ersten Durchlauf gelten Wechsel bei Zeichen und Spielzeug, im zweiten bei Farbe und Futter. Gleichzeitig tauschen die Faktenpartner ihre Belegung, der Startwert wechselt von 0 auf 91. Beide Durchläufe verwenden dieselben 16 Prüfungsfragen. Die ältere Regel erhält in eigenen Kopien derselben Ausgangssitzung zuerst zwei und im zweiten Vergleich drei Hinweise. Die Zielfragen und die Verteilung der verlässlichen Quellen sind für den jeweiligen Vergleich gleich. Die [Software und Wertung](https://github.com/Griggelor/VibeWeights/commit/5021e0a2c2b8b8d8a3de85229cae1cc74c637c9f) standen vor Einsicht in den separat erstellten Kurs fest.

| Messung je Belegung | Richtige Antworten | Textaufrufe für alle vier Wechselanträge |
|---|---:|---:|
| PT06R mit zwei Lehrhinweisen | 8/16 | 144 |
| PT06R mit zusätzlichem Kontrollwert als dritte Lektion | 8/16 | 192 |
| PT06S mit denselben drei Werten und Prüfung vor Änderung | 16/16 | 192 |

[Auswertung mit Einzelantworten, Zuständen und Kosten](evidence/pt06s/scope_scores.json) · [Versuchsskript](../scripts/trial_scope06s.py) · [Erster vollständiger Lauf](https://github.com/Griggelor/VibeWeights/actions/runs/50669370496)

Bei PT06R bewirkten die ersten beiden Hinweise vier Wechsel. Die dritte Meldung bestätigte in zwei Themen die neue Wahl. In den zwei anderen wurde nur die erste Beobachtung für einen möglichen Rückwechsel vorgemerkt. PT06S ließ beide unberechtigten Änderungen aus. Der Unterschied liegt im Zeitpunkt der Entscheidung und in der besonderen Rolle der getrennten Kontrolle. **Der Aufwand war in der Summe gleich.** Bei PT06S kostete eine Annahme 54 und eine Ablehnung 42 Textaufrufe. PT06R brauchte bei den drei Werten für dieselben Anträge 42 beziehungsweise 54. PT06S führte 256 automatische Einzelbewertungen je Durchlauf aus. Die Kosten umfassen hier nur die Anträge, ohne Ersteinrichtung und spätere Tests.

### Einzelfälle, Erhalt und Widerruf

| Nach Öffnen der jeweiligen Sitzung | Ergebnis je Belegung |
|---|---:|
| Lokale Ausnahmen | 8/8 |
| Zuvor richtige Fragen nach den lokalen Änderungen | 16/16 |
| Nach Widerruf einer Ausnahme | 7 gültige Ausnahmen und 1 ursprünglicher Wert korrekt |
| Nach zwei angenommenen und zwei abgelehnten Wechseln | 16/16 und alle sieben noch aktiven Ausnahmen erhalten |
| Nach Widerruf des ersten Wechsels, mit späterem Wechsel und erneuerter Ausnahme | 16/16 und 8/8 Ausnahmen |
| Nach Widerruf aller Korrekturen | 16/16 und 8/8 ursprüngliche Werte, ursprüngliche Gewichte wiederhergestellt |

Die Prüfungen nach den einzelnen Schritten verwenden dieselben Fragen. Es handelt sich um Zustandsvergleiche. Die Auswertung vergleicht neben dem Ergebnis die tatsächliche Antwort und ihre Herkunft. Die früheren Antworten und Mitglieder wurden nach vollständigem Widerruf wieder erreicht. Die Historie hat neue Revisionen. Eigenaktivierung, Empfang und Material blieben erhalten. Ein zusätzlicher Test nimmt den ersten von zwei Wechseln zwischen drei verschiedenen Faktenpartnern zurück. Das später bestätigte Ziel bleibt aktiv. Vor jeder Annahme wurde der jeweilige Ersatz gegen alle Alternativen geprüft.

## Grenzen der Kontrollquelle

Der Gegenbeleg ist ein **separat bereitgestelltes, schon vor der Lektion festgelegtes Beispiel**. Der Versuchsaufbau legt anhand der jeweiligen Testbedingung fest, welche der beiden Antworten darauf gilt. Der Prüfer übergibt weder die Zielgruppe noch eine Partnerkennung. Das ist eine kontrollierte Simulation vertrauenswürdiger Rückmeldung. Die Software hat keine externe Wahrheit ermittelt.

In der gezielt irreführenden Gegenprobe stützten beide Lehrangaben und die Kontrolle denselben falschen Wechsel. Das betroffene Thema fiel in jeder Belegung auf **0/4**. Der Widerruf stellte **4/4** wieder her. Diese Probe wird separat geführt und geht nicht in die 16/16 ein.

## Zusatzversuch mit vorgezogener zweiter Gegenprobe

Die [Zusatzmessung](evidence/pt06s/panel_scores.json) verwendet bekanntes Material. Der [Zusatzplan](PT06S_PANEL.md) entstand nach dem ersten Befund. Das [Skript](../scripts/trial_panel06s.py) verwendet vier Formen in zwei Anordnungen. Jede Bedingung hat somit acht Entscheidungen mit je vier wiederverwendeten Prüfungsfragen. Die beiden Unterrichtswerte sprechen stets für einen Wechsel. Wir messen, was die Partnerwahl jeweils bewirkt, falls die neue oder die alte Quelle die richtige ist.

| Geplante Kontrollen in ihrer Prüfungsreihenfolge | Wechsel | Textaufrufe je Antrag | Automatische Bewertungen |
|---|---:|---:|---:|
| Erst Lehrbeispiele, dann Kontrolle gegen Wechsel | 0/8 | 42 | 56 |
| Zuerst eine Kontrolle gegen Wechsel | 0/8 | 6 | 8 |
| Eine Kontrolle für Wechsel, vor oder nach den Lehrbeispielen | jeweils 8/8 | 54 | 72 |
| Zwei Kontrollen, die erste gegen Wechsel | jeweils 0/8 bei beiden vorgesehenen zweiten Werten | 6 | 8 |
| Erste dafür, zweite dagegen | 0/8 | 24 | 32 |
| Beide dafür | 8/8 | 72 | 96 |

Von den 16 Entscheidungen mit widersprüchlichen Kontrollwerten führte keine zu einem Wechsel. Das verhindert 16 falsche Entscheidungen, **wenn die bisherige Quelle stimmt**. Es blockiert ebenso 16 berechtigte Wechsel, wenn tatsächlich die neue Quelle stimmt. Schon eine erste Gegenanzeige beendet die Prüfung. In diesem Fall wird die zweite geplante Kontrolle nicht mehr abgefragt. Stimmen beide Kontrollen und die Lehrperson gemeinsam falsch überein, bleibt das System fehlbar.

**Entscheidung für den Forschungsdialog.** Zwei getrennte, vorgezogene Kontrollfälle, weil die Versuchsumgebung sie bereitstellt und ein falscher Wechsel eine ganze Frageform betrifft. Die teurere Bestätigung kostet maximal 72 Textaufrufe. Dies ist der Zusatzversuch. Die Hauptmessung mit drei Angaben und maximal 54 Aufrufen bleibt erhalten. Der Dialog bietet für eine einzelne Korrektur immer den direkten Weg über die lokale Adresse. Vor einer produktiven Nutzung müssen Herkunft, Gültigkeitsbereich und Aktualität der Kontrollen geklärt werden.

## Reproduktion, Integrität und Prüfstand

Für die [Versuchsumgebung](../.github/workflows/pt06s.yml) gelten die CPU-Abhängigkeiten des Projekts. Die ersten beiden Skripte unten arbeiten in temporären Verzeichnissen. Der [Dialog](PT06S_DIALOG.md) erlaubt zusätzlich die ausdrückliche Auswahl einer Sitzungsdatei.

```sh
python scripts/trial_scope06s.py
python scripts/trial_panel06s.py
python -m pytest -q tests/test_dialog06s.py tests/test_scope06s.py tests/test_lesson06s.py
python scripts/lesson06s.py
```

Der [erste Lauf](https://github.com/Griggelor/VibeWeights/actions/runs/50669370496) bestand 26 gezielte Tests aus PT06R und PT06S. Der [zweite Lauf](https://github.com/Griggelor/VibeWeights/actions/runs/50669758436) bestand 28 Tests, reproduzierte die erste Messdatei bytegenau und ergänzte die Kontrollreihenfolge. Der abschließende PR-Lauf prüft beide Dateien. Die Ergebnisse für beide Python-Versionen auf Windows und Linux werden im GitHub-Entwurf festgehalten.

Die Kontrollreihenfolge und die Methode sind beim Einrichten an die Sitzung gebunden. Ein Neustart mit ausgetauschten Kontrollangaben wird abgewiesen. Die [Tests](../tests/test_scope06s.py) decken fehlende, überlappende und gegensätzliche Stützen, beschädigte Belege, fremde Sitzungen, unterbrochene Schreibvorgänge, ältere Widerrufe und konkurrierende Korrekturen ab. Die [Dialogtests](../tests/test_dialog06s.py) prüfen zusätzlich Abbruch, ausstehende Bestätigung und veraltete Vorschläge.

Die soziale Laufzeit protokolliert die eingefrorenen Einzelversuche. Eine Ablehnung oder ein Schreibabbruch darf solche Diagnosezeilen hinterlassen. Das Ereignis der Korrektur und die zugehörigen Gewichtsrevisionen werden gemeinsam in einer SQLite-Transaktion geschrieben. Die separate, verkettete Historie und ihre letzte Revision dienen der Erkennung von Beschädigungen. Das setzt ein vertrauenswürdiges lokales Journal und einen schreibenden Prozess voraus. Es ist keine Absicherung gegen absichtliche Manipulation und keine Löschung früherer Eingaben.

Offen bleiben insbesondere unbekannte Formulierungen, die automatische Wahl unabhängiger Informationsquellen und mehrere gleichzeitig aktive Leser. Der nächste Schritt soll eine selbst erlernte neue Formulierung an dieselbe korrigierbare Bedeutung binden und den Erhalt der bisherigen Fähigkeiten über Neustart und Widerruf prüfen.
