# Weiterentwicklung von VibeWeights nach PT01

> **Aktualisierung vom 20. Dezember 2026.** Die [aktive Roadmap](ACTIVE_ROADMAP.md) ersetzt die damalige Empfehlung zum parallelen Modellversuch. Der [Entscheidungsvermerk](LEARNING_DECISION_08.md) begründet den Vorrang für das Lernen. Der folgende Stand bleibt als historische Referenz erhalten.

**Arbeitsvorschlag auf dem Forschungszweig.** Die [fünf ursprünglichen Ziele](VISION_ARCHITEKTUR_v05.md), die [Populationsarchitektur](POPULATION_FIRST_LEARNING_ARCHITECTURE.md) und die [Priorität für Lernen aus Sprache](EVOLUTIONARY_CONVERSATIONAL_LEARNING.md) bleiben erhalten. Die [letzte Übergabe](HANDOFF_PT01.md) dokumentiert den ersten Versuch mit den PT01-Daten. Der [neue Vergleich](HANDOFF_DIAGNOSIS07.md) trennt vier Fähigkeiten, die beim Begriff Assimilation leicht vermischt werden.

| Was soll das System können? | Heutiger Nachweis | Was für das Ziel noch fehlt |
|---|---|---|
| Fremdes Material ausführen | Reproduzierbare native Modellstände und frühere [strukturelle Importe](ASSIMILATION_TARGET_AND_STATUS.md) | Eigene kompatible Material- und Kommunikationsverträge je Architektur, tatsächliche Kosten auf der Zielhardware |
| Einen Sachverhalt im aktuellen Gespräch verstehen | Eingefrorene Modelle mit expliziter Evidenz, neuen Formulierungen und Gegenwelten | Robuster Umgang mit Referenzen, Quellenkonflikten und Widerruf in freien Gesprächen |
| Eine bestätigte Erkenntnis dauerhaft nutzen | [Journal und deutsche Episode](JOURNAL_EPISODE_RESULTS.md), Auswahl nach aktuellem Schlüssel | Semantische Auswahl durch das System, Nachweis über neue Sitzungen ohne manuell mitgegebenen Schlüssel |
| Eine neue Fähigkeit dauerhaft in einer Population etablieren | Technisch veränderte Gewichte, [kleine Spezialisten](PARAMETRIC_SPECIALISTS_RESULTS.md) und einzelne soziale Beiträge | Lehrerfreier Transfer auf neue Fälle, kausaler Mehrwert gegenüber der bisherigen Gruppe und Erhalt anderer Kompetenzen über mehrere reale Generationen |

## Konkrete Modellentscheidung

[Die drei verglichenen Modelle](DIALOGUE07_RESULTS.md) liefern keinen Grund für einen direkten Austausch von Phi. Qwen3-4B-Instruct-2507 verdient einen zweiten Blick auf fremde Welten und widersprüchliche Hinweise. Bei den zwei Widerrufen erreicht es 0/2. Das ist gerade für langfristiges Wissen eine zentrale Einschränkung. Granite hat hier einen deutlichen Kostenvorteil auf CPU, aber zu viele inhaltliche Ausfälle für die Rolle des sprachlichen Referenzexperten.

**Erste Lieferung der nächsten Runde** ist deshalb ein gemeinsamer Versuch mit unbekannten deutschen Gesprächsverläufen und dem bestehenden Journal. Phi und Qwen bekommen dieselben Eingaben. Im ersten Teil steht die aktive Aussage nach einer Korrektur oder einem Widerruf fest. Im zweiten Teil muss sie aus dem Journal ausgewählt werden. Im dritten Teil wird auf denselben Aufgaben gemessen, ob der Beitrag des anderen Experten der Gruppe hilft oder schadet. Zuvor Prüfmaterial, Fallzahlen, Kommunikationsbudget und Abbruchbedingungen versionieren. Wenn beide Modelle bei vollständigem Originalkontext scheitern, die aufbereitete Evidenz aber nutzen können, hat die Arbeit an Auswahl und Darstellung Vorrang. Wenn schon der aktive Auszug nicht genügt, ist ein stärkerer Sprachexperte als nächste Vergleichsgruppe begründet.

## Warum der Engpass mehrere Ursachen haben kann

- Ein schwacher Ausgangsexperte kann selbst bei vollständigem Kontext scheitern. Ein starker Ausgangsexperte kann trotz guter Kontextleistung durch eine ungeeignete Gewichtsänderung schlechter werden. Die Vorprüfung der Gesprächsleistung und der Vergleich vor und nach einem Eingriff beantworten verschiedene Fragen.
- In [dev473](ASSIMILATION_TARGET_AND_STATUS.md) gelang beiden Granite-Nachkommen zusammen nur ein passendes Faktenpaar von acht. Auch die expliziten Arme waren schwach. [dev520](DEVELOPMENT_CONTINUATION_DEV522.md) veränderte andere Gewichte von Granite und erreichte bei den direkten Regel- und Paraphrasefragen ebenfalls keine belastbare Übertragung. Die konkreten Aufgaben und Eingriffe weichen von PT01 ab.
- Die frühere [Messung zur Projektionsbasis](DEVELOPMENT_CONTINUATION_DEV534.md) zeigt bereits die Nähe der Reaktionen auf positive und negative Fragen und Abweichungen zwischen den Berechnungen mit und ohne vorgegebene Folge. In [dev536](DEVELOPMENT_CONTINUATION_DEV536_ACTUAL.md) erbrachte eine pauschale Abschwächung des Eingriffs keinen brauchbaren Kompromiss aus Regelantwort, Geltungsbereich und Erhalt anderer Fähigkeiten. Das spricht gegen eine weitere reine Suche nach der passenden Schrittweite.
- [dev596 und dev602](DEVELOPMENT_CONTINUATION_DEV604.md) zeigen zwei soziale Probleme. Die Gruppe erzielte 7/8 wie der einzelne Elternexperte, weil der Spezialist vollständig verstummte. Damit ging sogar ein exklusiver Treffer verloren. Im zweiten Versuch war bereits die Quelle im zurückgehaltenen Teil zu schwach. Diese Fälle begründen getrennte Prüfungen von Quellkompetenz, Veröffentlichung und Aufnahme.

## Prioritäten für die nächsten Runden

### 1 · Vom freien Gespräch zum aktuellen Wissen (S0/S1)

Mit neuen, unabhängigen deutschen Gesprächsverläufen starten. Dieselbe Person in zwei Welten, zeitlich begrenzte Aussagen, Namensähnlichkeit, indirekte Bezugnahme, Widerspruch, unbestätigter Vorschlag und Rücknahme einer von mehreren Aussagen. Separate Arme mit vollständigem Originalkontext, aktuellem bestätigtem Auszug, leerem Kontext und selbstständig abgerufenem Eintrag nach Neustart. Im letzten Arm erhält das System nur die freie Frage und den legitimen Sitzungsrahmen. Der erwartete Schlüssel und die Antwort bleiben beim Prüfer.

Für jeden Fehler den ersten fehlerhaften Schritt bestimmen. Falsche Extraktion, falsche Revision, falsche Auswahl, richtige Evidenz mit falscher Antwort und unbegründete Antwort ohne Evidenz getrennt erfassen. Vollständige Enthaltung allein zählt nicht als Erfolg. Bei unklarer Referenz auch die Rückfrage und die anschließende Auflösung prüfen. Den Journalstand nach Korrektur und Widerruf reproduzieren. Keine automatische Übernahme einer Modellbehauptung als bestätigtes Wissen.

### 2 · Ergänzung durch andere Experten parallel testen (S0/S3)

Jeden Kandidaten vor einem Training auf frischen Fällen mit denselben Texten und eigenen nativen Vorlagen messen. Exklusive korrekte Beiträge, verlorene Treffer, Fehlbehauptungen, Latenz und Speicher paarweise berichten. Eine nachträgliche Auswahl durch den Prüfer ist nur eine obere Schranke für möglichen Nutzen.

Bei einem relevanten Vorteil den Kandidaten separat technisch importieren und über den bestehenden SocialPopulation-Vertrag erproben. Vergleich zwischen Ausgangsgruppe, exaktem Klon, zweitem Experten mit erzwungener Veröffentlichung und erlernten lokalen Entscheidungen. Festes Expositionsbudget, abwechselnde Quellen, tatsächliche Gegenprobe durch Entfernen des Beitrags. Entscheidungen fallen vor Kenntnis des Prüferurteils. Ausgeschaltete Spezialisten, bloß höhere Rechenzeit und Wiederholung der Elternantwort gesondert sichtbar machen. Kein zentraler Modellwähler. Ein schwacher Einzelwert kann bei belegtem exklusivem Gruppenbeitrag trotzdem relevant sein.

### 3 · Erst danach einen neuen parametrischen Vergleich festlegen (S2)

Frische, autorisierte synthetische Dialoge mit kontrafaktischen Zwillingen. Für jeden Zwilling bleibt die Frage gleich, während relevante Welt oder Merkmal die korrekte Antwort umkehrt. Ausgangsmodell, unveränderter Klon, Journalarm und getrennt materialisierte Nachkommen zu beiden Welten vorab festlegen. Protokoll und Lernbudget vor dem Fit einfrieren. Die auswertenden Kontrollfragen bleiben getrennt von eventuellen Übungsbeispielen zur Enthaltung.

Die nächste Lernhypothese muss die Unterscheidung zwischen den Gegenwelten erklären. Auf Übungsmaterial die getrennte Reaktion auf relevanten Inhalt und auf gemeinsamen Satzbau vorab prüfen. Als Kandidat bietet sich ein lokaler, kontrastiver Lernschritt an den tatsächlich entscheidenden Eingabepositionen mit eigenen negativen Übungsbeispielen an. Mit unverändertem Update-Budget gegen eine einfache, bereits dokumentierte Referenz vergleichen. Die Vermutung ist offen. Keine Auswahl nach dem bisherigen Entwicklungs- oder Abschlussergebnis. Maßgeblich sind freie Antworten, unbekannte Objekte und neue Formulierungen, Widerruf, Erhalt von Fremdwissen sowie tatsächliche Beiträge zur Gruppe.

### 4 · Generationen, Recherche und Exploration (S3–S5)

Einen nachweislich beitragenden materiellen Nachkommen als Elternteil wiederherstellen und mit seinen lokalen sozialen Köpfen weiterentwickeln. Kosten und seltene Fähigkeiten über mehrere unabhängige Verläufe messen. Danach neue Quellen mit Herkunft, Gegenbelegen, Berechtigungen und Revisionen in denselben Erkenntnispfad einbinden. Exploration anhand des Zugewinns gegenüber einer gleich teuren Kontrolle bewerten. Das LGM bleibt ein möglicher zusätzlicher Geburtsweg. Kein externer Lehrer während eines behaupteten eigenständigen Kompetenznachweises.

## Betriebsgrenzen

Die [offene experimentelle Geburt](OPEN_EVOLUTIONARY_BIRTH_AND_SOCIAL_MATURATION.md) bleibt von beschränkter sozialer Erprobung, langlebiger Übernahme und produktiver Verantwortung getrennt. Bestehende Abnahmeregeln bleiben bestehen. Die native CPU-Referenz belegt keine physische Skalierung auf Windows 11 / Strix Halo mit 96 GiB GPU-Budget. Dort zusätzlich reale Speicherbelegung, Quantisierungsverluste, Reaktivierung, Latenz und Rechenaufwand pro nützlichem Beitrag messen. Die vorherigen Antworten und diese Diagnoseaufgaben bleiben Entwicklungsmaterial.
