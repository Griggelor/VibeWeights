# PT11GY · Vier Empfänger teilen ihre Lerngelegenheiten

[Vorabplan](PT11GY_PLAN.md) · [Gruppenauswahl](../src/vibeweights/grants11gy.py) · [Ausführung](../scripts/grants11gy.py) · [Messdaten](evidence/pt11/selection11gp/grants11gy.json) · [Nachrechnung](evidence/pt11/selection11gp/verify_gy.py)

**Das veranschlagte Ertragsmaximum ist erreichbar, der tatsächliche Vorteil gegenüber einfacher Aufteilung bleibt offen.** Mit einer Gruppengrenze von vier Einheiten erzielt die gemeinsame Auswahl 44 Treffer weniger als gleichmäßige Verteilung. Bei sechs sind es fünf mehr bei 83 zusätzlichen Ausgaben. In der zweiten Prüfung endet der Vergleich gegen die Auswahl ohne Kontrollfragen mit 26 gewonnenen und ebenso vielen verlorenen Gruppen. Beide vorab gesetzten Gesamtziele sind verfehlt.

## Entscheidung und Unterricht

In 128 Gruppen haben je vier getrennte [GS-Werkstätten](PT11GS_RESULTS.md) insgesamt 512 neue Starts von 38000 bis 38511. Jede beginnt mit sechs eigenen Fragen über drei Tätigkeiten. Eine Tätigkeit bleibt offen. Passende, gemeinsam gestörte, unabhängige und nicht erreichbare Geber sind pro Gruppe einmal vorhanden. Der Empfänger kennt diese Zuordnung nicht. Der in GS aus eigenen Entscheidungen erlernte Wert bleibt eingefroren. Die öffentliche Auswahl erhält je Empfänger ein zufälliges Kennzeichen und eine Tabelle aus Preis und erwartetem Ertrag. Alle Auskünfte und Gewichte bleiben lokal.

Noch vor der Zahlung verändert sich der Bedarf von je zwei auf eine zufällige Anordnung von 1, 1, 2 und 4. Der [GQ-Optimierer](PT11GQ_RESULTS.md) ordnet die Mittel neu zu. Pro Werkstatt sind Verzicht, eigene Lehre, Erwerb einer Zeile oder eine Kontrollfrage mit bedingter Übernahme möglich. Welcher Weg den höchsten geschätzten Wert ergibt, hängt auch von den konkurrierenden Vorschlägen ab. Kontrollfragen kosten auch bei Ablehnung. Jede Vergleichsvariante beginnt mit demselben lokalen Stand. Die beiden Grenzen sind gepaart.

| Weg | Treffer bei 4 | Bezahlt | Treffer bei 6 | Bezahlt |
|---|---:|---:|---:|---:|
| Unverändert | 10.776 | 0 | 10.776 | 0 |
| Gemeinsam | 11.097 | 512 | 11.138 | 750 |
| Gleichmäßig | 11.141 | 495 | 11.133 | 667 |
| Wert pro Preis | 11.118 | 498 | 11.108 | 592 |
| Ursprüngliche Auswahl | 11.086 | 512 | 11.108 | 761 |
| Ohne Kontrollfrage | 11.119 | 510 | 11.130 | 706 |
| Nur eigene Lehre | 11.082 | 512 | 11.116 | 753 |
| Eigene Lehre mit gleicher Einzelzahlung | 11.037 | 512 | 11.106 | 750 |
| Gemeinsam nach Entzug | 10.869 | 512 | 10.908 | 750 |

Die Treffer zählen nachfolgende Anwendungen der FT-Entscheidungen. 73.728 binäre Entscheidungen über alle neun Wege und beide Grenzen wurden in einem getrennten Prozess aus den verdichteten Köpfen wiederholt. Zusätzlich wurde der gemeinsame Weg allein geprüft. In den Rohdaten steht unter `rows` jeweils der erste Gruppenstart mit Grenze und den vier Quellenlagen. Pro Lage stehen die neun Wege in der Reihenfolge von `arms`. Die Treffer in den von einem Entscheidungswechsel betroffenen Fällen stehen vor dem Wechsel in `lost` und danach in `gained`. Nur deren Differenz gibt den Nettoeffekt an. Die Daten erlauben keine Aussage, welche einzelne zuvor richtige Teilantwort im geänderten Fall richtig blieb.

| Grenze | Preis 0 / 1 / 2 | Direkte Importe | Prüfungen mit / ohne Import | Geänderte Entscheidungen | Treffer darin vorher / nachher |
|---|---:|---:|---:|---:|---:|
| 4 | 93 / 326 / 93 | 210 | 18 / 40 | 706 | 1.572 / 1.893 |
| 6 | 7 / 260 / 245 | 161 | 38 / 91 | 760 | 1.662 / 2.024 |

Gegenüber dem Eingang beträgt die Differenz nach Quellenlage bei Grenze vier +240, −2, 0, +83 und bei Grenze sechs +227, +16, +22, +97. Die Reihenfolge ist passend, gemeinsam gestört, unabhängig und abwesend. Abgelehnte Kontrollen mit fortgeltendem eigenen Unterricht erreichen +8 bzw. +24 Treffer, angenommene −2 bzw. +14. Diese Untergruppen wurden anhand der beobachteten Antwort gebildet. Für die Wirkung der Option zählt der Vergleich zur vollständigen Wahl ohne Kontrolle mit −22 bzw. +8. Gegen exakt gleich teure lokale Lehre bleiben +60 bzw. +32. Nach der gezielten Entfernung aller fremden Beiträge verbleiben +93 bzw. +132 aus eigener Lehre. Die Aktionsdaten der Entzugszeile bezeichnen die bereits bezahlte ursprüngliche Wahl.

## Nachweis der Zuständigkeit

Der Host darf die noch ungenutzte Zuteilung ersetzen. Er prüft die ausgegebene Revision, das einmalig verwendbare Recht, den Empfänger und die von dessen Werkstatt ausgegebene Tabelle vor Abbuchung. Die erste Einlösung beendet jede Neuzuteilung. Eine fremde Werkstatt mit gleichem Start und identischem Preis konnte früher eine andere Leistung ausführen. Ein weiterer Gegenversuch vertauschte die Gebote bei gleichem Preis. Beide werden jetzt vor Ausgabe zurückgewiesen. Die [Gegenproben](../tests/test_guard11gy.py) prüfen außerdem die tatsächliche Wahl gegen vollständige Aufzählung. Der unabhängige Prüfer berechnet für alle Gruppen die erreichbaren Maxima, Zahlungsbeträge und Anwendungen erneut. Diese Zusagen gelten innerhalb eines vertrauenswürdigen Prozesses. Die lokale Wiederaufnahme nach einem Prozessabbruch untersucht [GX](PT11GX_RESULTS.md) separat. Keine produktive Aktivierung.
