# PT11GG · Gemeinsam früh planen, später neu entscheiden?

[Vorabplan](PT11GG_PLAN.md) · [Nachprüfung vor dem zweiten Lauf](PT11GG_GO_REPEAT_PLAN.md) · [Verdeckte Sprachfolgen als zweiter Teil](PT11GG2_RESULTS.md) · [Planer](../src/vibeweights/horizon11gg.py) · [Labor](../scripts/horizon11gg.py) · [Hauptlauf](evidence/pt11/social11gf/horizon11gg.json) · [Wiederholung](evidence/pt11/social11gf/repeat11gg.json) · [Prüfer](evidence/pt11/social11gf/verify_gg.py)

**Die gemeinsame Planung vor dem ersten Kauf bewährt sich im Versuch. Das bedingungslose spätere Öffnen der Liste hat keinen gesicherten Zusatznutzen.** Der Hauptweg gewinnt gegen die bisherige direkte FY-Kontrolle in beiden Serien. Er unterliegt aber dem bereits zu Beginn erstellten gemeinsamen Plan. Die Nachprüfung bestätigt dessen Vorsprung nur im Mittel. Die größten beiden Startvorteile entscheiden über das Vorzeichen.

## Was der Planer weiß

Auftrag des Projektinitiators sind selbstständige Lernentscheidungen bei knappen Mitteln. Die Umsetzung verwendet die bisher gelernten FA/FE-Werte, die FY-Vorhersage, für bisher unbeanstandete freie Antworten auch den GC-Wert. Für gemeldete Probleme stammt der freie Wert aus FA. Zeit bis zum zweiten Kauf und zusätzliche Ausfallwahrscheinlichkeit sind hier sichtbare Angebote. Die Lehrerausfälle aus FA kommen hinzu. Der Planer erhält weder spätere Anwendungen noch die Klasse der Bedarfsänderung.

Pro Angebot ist die erwartete Verbesserung bei zusätzlichem Ausfallrisiko q gleich (1 − q) mal bisheriger Vorteil abzüglich q mal Wert der kostenlosen Antwort. Ein ausgefallener bezahlter Kauf führt zur Enthaltung. Deshalb kann auch das Verdrängen einer schädlichen Antwort nützlich sein. Gewichtung je Schlüssel anhand von Themenanteil und Zahl der Nutzungen über alle Zeitabschnitte bzw. verbleibende Zeitabschnitte, geteilt durch die Anzahl der möglichen Zeitindizes. Die späteren Nutzungen sind vor dem Erstkauf Schätzungen.

Die dynamische Programmierung führt für jedes erreichbare Paar aus erster und zweiter Zahlung den bisher höchsten geschätzten Wert. Eine Frage darf pro Arbeitsplatz nur einmal bezahlt werden. Verschiedene Aufgaben dürfen gleich benannte Fragen haben. Die spätere Auswahl ist damit schon vor der ersten Ausgabe finanzierbar. Der neue Planer löst das additive Schätzproblem exakt, beobachtet jedoch weder die wahren Werte noch die späteren Häufigkeiten. Kein Mindestkontingent pro Arbeitsplatz. Der Vergleich mit FK und FY verwendet denselben neuen Optimierer für die zweite Zahlung. Bei Gleichstand ist die Reihenfolge der Fälle und Schlüssel maßgebend. Das ist eine gemeinsame Wertung der früheren Methode, keine Verpflichtung auf die Gleichstandsregel des alten Zweiervergleichs.

## Gemessene Anwendungen

Je Serie 32 Starts, 512 Arbeitsplätze, 327.680 Anwendungen je Weg. Richtige Anwendungen minus viermal falsche. Offene Anwendungen bringen null. Ausgaben je Weg im Hauptlauf 1.609 und 1.363, in der Wiederholung 1.612 und 1.359. Alle sieben Wege zahlen je Gruppe in beiden Phasen exakt gleich viel. Vergleichszahlen gegenüber dem Hauptweg in der Reihenfolge Siege, Niederlagen und Differenz nach Entfernen der zwei stärksten Startvorteile des Hauptwegs.

| Verfahren | Punkte 816–847 | Vergleich | Punkte 848–879 | Vergleich |
|---|---:|---|---:|---|
| Gemeinsam, dann mit FY neu planen | 92.063 | Hauptweg | 92.392 | Hauptweg |
| Gemeinsam, zweite Wahl beibehalten | 92.675 | 6 / 25 / −689 | 92.508 | 12 / 20 / −352 |
| Ohne Ausfallbewertung | 90.502 | 27 / 5 / +1.130 | 90.920 | 24 / 8 / +904 |
| Frühen Nutzen allein optimieren | 91.916 | 19 / 12 / +61 | 92.599 | 13 / 18 / −356 |
| FK, dann direkt mit FY | 91.024 | 25 / 7 / +741 | 90.895 | 26 / 6 / +902 |
| FK, dann mit FY und Ausfallbewertung | 91.592 | 19 / 12 / +309 | 91.536 | 22 / 9 / +349 |
| Ursprüngliche FK-Liste | 91.412 | 23 / 8 / +443 | 91.275 | 21 / 11 / +688 |

Die **Nachprüfung** betrachtet umgekehrt den festen gemeinsamen Plan als Kandidaten. Gegen die spätere Neuplanung ergeben sich +612 und +116, ohne die zwei stärksten Vorteile des festen Plans +332 und −116. Gegen FK mit direkter FY-Wertung +1.651 und +1.613, gekürzt +1.261 und +973. Die Alternative, zuerst nur den sofortigen Nutzen zu berücksichtigen, liegt im zweiten Lauf sogar 91 vor dem festen Plan.

| Neuplanung minus fester Plan | Hauptlauf | Nachprüfung |
|---|---:|---:|
| Gruppen mit einer Aufgabe | −50 | −61 |
| Zwei Aufgaben | −3 | −63 |
| Vier Aufgaben | −151 | −191 |
| Acht Aufgaben | −408 | +199 |
| Fehlerpreis zwei, alle | −710 | −608 |
| Fehlerpreis acht, alle | −416 | +868 |

Die Gruppensummen umfassen unterschiedlich viele Aufgaben. Bei acht Aufgaben kehrt sich der Unterschied um. Der feste Plan gewinnt in der Wiederholung 1.100 richtige Anwendungen, hat aber 246 zusätzliche Fehler. Bei seltenen Schlüsseln mit höchstens zwei Nutzungen hat der Hauptweg 7.968 richtige und 475 falsche gegenüber 8.034 und 527. Im zweiten Lauf 8.399 und 515 gegenüber 8.480 und 564. Zuvor richtige Anwendungen verloren beim Hauptweg 6.086 bzw. 8.239, beim festen Plan 5.662 bzw. 7.579. Ausfälle 689 und 751 gegenüber 655 und 722. Mindestens eine Abweichung vom ursprünglichen Kauf einschließlich Zeitpunkt in 507 und 503 gegenüber 505 und 504 Aufgaben.

## Zuverlässigkeit und Grenzen

[Direkte Tests](../tests/test_horizon11gg.py) prüfen alle 49 Preispaare für drei kleine Aufgaben gegen vollständiges Aufzählen, einschließlich unlösbarer Kombinationen, gleich benannter Schlüssel und negativer Erträge. [Unabhängige Eingriffe](../tests/test_guard11gg.py) konnten nach dem zweiten Kauf während der allerletzten Lieferung den ersten Beleg löschen, das frühe Modell austauschen oder gezählte Nutzungen entfernen. Alle drei Fälle waren reproduzierbar. Nun werden beide Sätze bezahlter Entscheidungen, die Bindungen der Arbeitskopien und die abgegrenzten frühen Nutzungen nach dem letzten Abruf und zum Gruppenabschluss geprüft. Der Prüfer berechnet Gruppierung, Termine, Gebühren und gepaarte Kennzahlen aus dem Archiv nach. Die tatsächliche erneute Modellausführung erfolgt getrennt über den [Nachbau](COURSE11GF.md).

Die Zahlungspflicht gehört zum Vergleich. Sie wäre als allgemeine Lernregel falsch, sobald das Zurückhalten von Mitteln erlaubt ist. Für die nächste Stufe den Wert **der Änderung** gegenüber dem bereits festgelegten Plan aus eigenen bezahlten Folgen lernen, einschließlich der Kosten verdrängter Handlungen und der Option auf Verzicht. Kein pauschales Umschalten.
