# Sprachmuster aus Unterricht und bekanntem Wissen

20. Dezember 2026 · [Übergabe und Benutzung](HANDOFF_PT06L.md) · [Roadmap](ACTIVE_ROADMAP.md) · [Vorheriger Stand](PT06_RESULTS.md)

**Ergebnis.** VibeWeights kann aus zwei Beobachtungen zu bekannten Fakten eine bisher unbekannte sprachliche Konstruktion erschließen. Auf dem unabhängigen PT06G-Bestand wurden 16 neue Formen gelernt und 32/32 neue Eingaben nach dem Laden korrekt verarbeitet. Eine Gegenprobe vertauschte im Vorwissen die Rollen von Welt und Objekt. Die erlernte Deutung derselben Texte wechselte bei allen 32 Aufgaben wie erwartet. Das gelingt unter engen Bedingungen, die erste Hälfte dieses Berichts beschreibt sie.

Der zweite Befund setzt eine wichtige Grenze. Die Kombination bekannter Ausdrucksteile erreichte im letzten neuen PT06L-Bestand 10/12. Nur 2/4 neu zusammengesetzte Fragen gelangen. Die vorab geforderte Mindestquote von 75 Prozent je Kategorie bleibt verfehlt. Bei sechs ganz neuen Satzformen ohne passende Lernbeispiele enthielt sich das System sechsmal. Dieser Befund bleibt auch nach dem Erfolg mit zwei bekannten Situationen bestehen.

## PT06G · Lernen aus zwei Situationen

[Plan](PT06G_PLAN.md) · [eingefrorene Implementierung](https://github.com/Griggelor/VibeWeights/commit/8e0a878e67376e48656923776b705af4724682ab) · [Aufgaben](evidence/pt06l/context.json) · [Einzelbelege](evidence/pt06l/context_scores.json) · [Auswerter](../scripts/context_trial06l.py)

Zu Beginn kennt der lokale PT05-Experte zwei Fakten aus verschiedenen Welten. Eine zusätzliche Ablenkung gibt dem ersten Fakt noch eine zweite plausible Rolle. Der Beobachter erhält nur die beiden neuen Texte und den aktuellen Faktenstand. Bei Fragen wird pro Demonstration die schon bekannte Antwort mitgeteilt. Die Zuordnung zu einer Relation sowie die Position von Welt, Objekt und Wert werden nicht mitgeliefert. Die Referenzsätze in der Prüfdatei dienen zum Aufbau des Vorwissens und zur externen Bewertung. Die Felder mit der erwarteten Bedeutung gelangen nicht in den Dialog.

[context06l.py](../src/vibeweights/context06l.py) vergleicht die beiden Wortfolgen. Es müssen ausschließlich die Namen wechseln. Für eine Aussage ergeben sich höchstens sechs Zuordnungen der drei veränderten Positionen. Der Lerner prüft alle gegen die acht bestätigten Faktarten. Bei Fragen gibt es zwei mögliche Zuordnungen. Zusätzlich zu den acht Basisrelationen kann der Lerner dabei auch die beiden zusammengesetzten Antworten prüfen. Der unabhängige PT06G-Bestand deckt die acht Basisrelationen ab. Nur eine gemeinsame, eindeutige Lösung darf zur Bestätigung vorgelegt werden. Die Vorschau zeigt beide Situationen und die abstrahierte Form. Ohne Ja entsteht keine neue Konstruktion. Alle späteren Aussagen verlangen ein eigenes Ja.

| Prüfung | Ergebnis |
|---|---:|
| Unbekannte Aussageformen | 8/8 gelernt, 16/16 neue Aussagen exakt übernommen |
| Unbekannte Frageformen | 8/8 gelernt, 16/16 neue Fragen exakt beantwortet |
| Unverändertes PT06 auf diesen 32 neuen Eingaben | 0/32 |
| Gleiche Texte mit vertauschten Rollen im Vorwissen | 32/32 entsprechend geänderte Deutungen |
| Leeres Vorwissen, fehlende zweite Stütze, zwei konkurrierende Lesarten | Je 32/32 ohne Sprachübernahme |
| Ablehnung und umgekehrte Reihenfolge | Je 32/32 korrekt |

Die 32 Kontrollstände bestehen aus 16 Familien in jeweils zwei Rollenzuordnungen. Pro Familie wurden zwei Demonstrationen und zwei neue Situationen verwendet. Die 32 frischen Testtexte enthalten 16 verschiedene fachliche Fakten, je einmal als Aussage und als Frage. Die Rollenvertauschung verwendet dieselben Texte erneut. Keine dieser Zahlen steht für eine Stichprobe frei formulierter Nutzerfragen. Die Eingaben wurden gezielt außerhalb der bisherigen Grammatik gewählt. Namen sind synthetisch und pro Familie zwischen Unterricht und Prüfung getrennt. Es handelt sich um fiktive Fachbeziehungen. Insbesondere bezeichnen manche Versandformulierungen einen Versandcode wie ein Paket.

**[Gemeinsames Profil](evidence/pt06l/profile.json).** Ein zusätzlicher [Integrationstest](../scripts/profile06l.py) nach der unabhängigen Prüfung mischt alle 16 Konstruktionen. Die erste Sitzung erhält 16 bekannte Fakten und lernt 16 Formen. Alle 16 Fragen zu weiteren Fakten bleiben zunächst unbeantwortet. Anschließend werden allein über die neuen Formen 16 Fakten unterrichtet und nach Neustart 16 richtige Antworten gegeben. Nach dem Widerruf einer Frageform fallen genau zwei Fragen aus. Alle 14 anderen Antworten sowie alle 16 kanonischen Abfragen bleiben erhalten. Die frühere Datei bleibt unverändert. Zwei Reihenfolgen mit je acht isolierten Prozessen lieferten denselben Sprachprofil-Hash. Dies ist ein Integrationstest mit wiederverwendetem Material.

## PT06L · Lernen aus einer bestätigten Bedeutung

[Vorabplan](PT06L_PLAN.md) · [erster Stand](https://github.com/Griggelor/VibeWeights/commit/32c10c6da1e8635333f47b0518e07a7403067d55) · [Fehleranalyse](PT06L_SECOND.md) · [zweiter Stand](https://github.com/Griggelor/VibeWeights/commit/25f0cd8cd617c5d22a4195987eff98a1369fd362)

Der explizite Unterricht verknüpft einen freien Wortlaut mit einer PT06-Bedeutung. Auch unmittelbar nach der Bestätigung einer neuen Tatsache kann der Nutzer eine alternative Formulierung zeigen. [induction06l.py](../src/vibeweights/induction06l.py) bindet jeden eindeutigen Namen an seine semantische Rolle und speichert eine Struktur mit Platzhaltern. Die Anwendung braucht keine Originalnamen der Sprachbeispiele. Feste Wörter bleiben gespeichert und können ebenfalls vertrauliche Informationen enthalten.

Drei bestätigte Formen derselben Bedeutungsklasse können eine vierte erzeugen. Zu einem gemeinsamen Ausgangssatz werden zwei beobachtete Änderungen verglichen. Getrennte, kompatible Änderungen lassen sich kombinieren. Reine Umstellungen dürfen einen eindeutig wiederauffindbaren Ausdruck mitnehmen. Konkurrierende Änderungen an derselben Wortgrenze werden abgelehnt. Jede Ableitung muss auf drei direkt bestätigte Formen zurückgehen. Es gibt keine rekursive Verstärkung abgeleiteter Sätze. Mehrere unterschiedliche Lesarten führen zur Enthaltung. Die feste PT06-Grammatik hat Vorrang und wurde nicht geändert.

| Prüfung | Gelehrte Formen | Andere Namen | Neue Kombinationen | Unbelegte Formen | Unzulässige Eingaben abgewiesen |
|---|---:|---:|---:|---:|---:|
| [Erster Bestand](PT06L_BLIND.md), Erstlauf | 18 | 18/18 | 6/6 | 0/6 | 36/36 |
| [Zweiter Bestand](PT06L_CHALLENGE.md), Erstlauf | 30 | 6/6 | 16/24 | 0/6 | 12/12 |
| Erster und zweiter Bestand nach Korrektur, bekannte Fälle | 48 | 24/24 | 30/30 | 0/12 | 48/48 |
| [Unabhängige Abschlussprüfung](PT06L_FINAL.md), neue Fälle | 24 | 24/24 | 10/12 | 0/6 | 28/28 |

Alle Testrollen waren in jedem Bestand vom jeweiligen Vorrat an Unterrichtsnamen getrennt. Bei der Abschlussprüfung waren 4/4 neue Aussageverbindungen, 4/4 neue Lehrbeispiele und 2/4 neue Frageverbindungen richtig. Die komplette Positivmenge dieses Bestands ergibt 34/42. Bei den beiden fehlenden Fragen änderte sich zusätzlich zur Wortstellung ein Doppelpunkt. Der Vergleich einer reinen Umstellung schlug fehl. Es gab keine falsche aktivierte Bedeutung in diesen drei Beständen. Das belegt keine allgemeine Sicherheit. Ein neuer Text kann auch zufällig auf eine gelernte Struktur passen. Nach der Abschlussprüfung wurde der Auswahlalgorithmus nicht an diese Texte angepasst.

| Kontrolle in der Abschlussprüfung | Andere Namen | Kombinationen | Ohne passende Beispiele |
|---|---:|---:|---:|
| PT06 ohne Sprachlernen | 0/24 | 0/12 | 0/6 |
| Nur direkt gelernte Satzformen | 24/24 | 0/12 | 0/6 |
| Direkte und abgeleitete Formen | 24/24 | 10/12 | 0/6 |
| Linearer Gewichtsvergleich | 24/24 | 12/12 | 1/6 |

**Warum die lineare Variante getrennt bleibt.** Das [Perzeptron mit Rollenmodell](PT06L_WEIGHTS.md) erkannte alle zwölf abschließenden Kombinationen. Bei fünf von sechs unbelegten Formen gab es jedoch eine falsche Bedeutung aus. In den beiden früheren Beständen deutete es sechs von 48 Negativfällen. Die Gewichte dienen ausschließlich zum Vergleich. Der Dialog verwendet die überprüfbaren Strukturen. Die Auswahl der Konstruktion ist symbolisch. Die Tatsachen und die Auswahl der PT05-Beziehung liegen weiterhin in ihren eigenen Gewichten. Weder Phi noch ein anderer großer Sprachdecoder wurde trainiert.

## Reproduzierbarkeit

Alle Bestände wurden durch getrennte Agenten erstellt. Der erste und zweite Bestand wurden vor ihrer ersten Auswertung eingefroren. Für den dritten Bestand wurde der überarbeitete Lerner vor Einsicht in die neuen Fälle festgeschrieben. Die Blindheit ist eine Trennung der Arbeitsschritte im gemeinsamen Arbeitsbereich, keine externe Begutachtung. Die neue Messung für PT06G hat eine separate Fragestellung.

| Stand | Messdaten und Wirkung |
|---|---|
| Erste Auswertung | [Bedeutungen](evidence/pt06l/first.json) · [nachträgliche Wirkungskontrolle bei gleichem Lerner](evidence/pt06l/first_effects.json) |
| Korrigierter Wiederholungslauf | [Bedeutungen](evidence/pt06l/replay.json) · [Wirkung](evidence/pt06l/replay_effects.json) |
| Unabhängiger neuer Bestand | [Bedeutungen](evidence/pt06l/final_scores.json) · [Wirkung](evidence/pt06l/final_effects.json) |
| Aufgaben | [Erster Bestand](evidence/pt06l/blind.json) · [Herausforderung](evidence/pt06l/challenge.json) · [Abschluss](evidence/pt06l/final.json) |

Der [Auswerter](../scripts/trial_language06l.py) trainiert ausschließlich auf den Unterrichtspaaren. Ein neuer Prozess erhält gespeicherte Modelle und Texte ohne Referenzlabels. Für jede Eingabe werden die vollständige Bedeutung und die Bestätigungsschritte geprüft. Die [Wirkungskontrolle](../scripts/effects06l.py) ergänzt Aussagen durch Vergleich mit dem vollständigen kanonischen Modellzustand, Fragen durch echte Antwortprüfung und Lehrbeispiele durch einen zweiten Namen mit vier verschiedenen Zielen. Die Rückwärtsreihenfolge lieferte pro Bestand denselben gespeicherten Zustand. Die [Eingriffstests](../tests/test_induction06l.py) entfernen einzelne Unterstützungsbeispiele, wechseln die Zielrelation und vertauschen Rollen. Eine falsch benannte Referenz im ersten lokalen Widerrufstest wurde vor den Blindläufen bereinigt. Die betreffende Nichtübereinstimmung bleibt als separate Ablehnungsprüfung erhalten.
