# PT11JJ · Seltene Aufgaben durch zusätzliche eigene Lektionen erhalten

[Plan](PT11JJ_PLAN.md) · [Unterricht](../scripts/retain11jj.py) · [Vergabe](../src/vibeweights/domain11ji.py) · [Prüfung](evidence/pt11/transfer11ji/verify_jj.py) · [Tabellen](evidence/pt11/transfer11ji/report_ji.py)

**Die eigenen Fehler und Meinungsunterschiede helfen auf KMNIST. Auf Fashion gewinnt die reine Mengenregel insgesamt.** Die Zusatzlektionen bleiben nach dem Entzug nützlich. Der vorab verlangte einheitliche Vorteil gegenüber jeder Zuteilung ist verfehlt.

## JJ.1–8 · Was bezahlt wird

[UCI](evidence/pt11/transfer11ji/jj.json) 27640–27647 zur Entwicklung, [Fashion](evidence/pt11/transfer11ji/jj_fashion.json) 27648–27655 und [KMNIST](evidence/pt11/transfer11ji/jj_kmnist.json) 27656–27663 zur Prüfung. Extern je Klasse die 200 Positionen ab 200. Acht verschiedene Auslosungen der Schulen, gleiches Prüfmaterial je Bestand. Je Schule 640 Geberbeispiele, 138 eigene, dann acht zusätzliche eigene Unterrichtseinheiten außer in der Nullkontrolle. Geberlage wie im JD-Mischfeld, aber die Unterrichtsmengen variieren tatsächlich nach Klasse von fünf bis 21.

Die Zuteilung kennt eigene Datenmengen und 18 eigene Paarprognosen pro Klasse vor der Rückmeldung. In der Hauptvariante bestimmen eigene Fehler plus Konflikte plus eins, geteilt durch die Unterrichtsmenge mal deren Nachfolger, den nächsten Kauf. Eine Lektion ist ein bezahltes beschriftetes Bild der angefragten Klasse. Sie unterrichtet neun Paare. Die Planung aktualisiert die gebuchten Mengen nach jeder Wahl. Sie erhält erst danach die Bilder. Die Formel ist vorgegeben, die Prognosen und die konkrete Auswahl entstehen aus den Beobachtungen. Eine Seltenheitsmarke geht nicht ein.

| Mit allen ursprünglichen Quellen | Käufe selten Fashion / KMNIST | Fashion gesamt | Selten | KMNIST gesamt | Selten |
|---|---:|---:|---:|---:|---:|
| Kein Kauf | 0 / 0 | 11.459 | 892 | 8.281 | 590 |
| Fehler und Konflikte | 45 / 48 | 11.544 | 1.049 | 8.559 | 868 |
| Kleinste Menge | 42 / 42 | 11.571 | 1.045 | 8.494 | 803 |
| Eigene Fehler | 20 / 22 | 11.529 | 991 | 8.418 | 732 |
| Zyklisch | 7 / 5 | 11.505 | 925 | 8.344 | 604 |

Je bezahltem Verfahren 64 zusätzliche Bilder je Bestand. 16.000 Entscheidungen je Bestand, davon 1.600 bei der jeweils am seltensten unterrichteten Klasse. Die 157 bzw. 278 zusätzlichen seltenen Treffer gegenüber keiner Nachfrage sind ein Unterschied bei höherem Aufwand. Gegen die gleich teure Mengenregel vier bzw. 65 zusätzliche seltene Treffer und insgesamt −27 bzw. +65.

## JJ.9–15 · Geberverzicht und Entzug

| Ablation nach dem Kauf | Fashion gesamt / selten | KMNIST gesamt / selten |
|---|---:|---:|
| Ein Beitrag je Paar entfernt | 11.445 / 1.040 | 8.363 / 810 |
| Alle entfernt | 11.201 / 1.030 | 8.028 / 775 |
| Alle entfernt, kein Kauf | 11.038 / 821 | 7.613 / 419 |
| Alle entfernt, kleinste Menge | 11.232 / 1.030 | 7.961 / 718 |

Die Einkäufe bleiben bei jedem Widerruf bestehen. Ohne Quellen liefern alle Gewichtungen exakt das neu gebildete eigene Modell. Der getrennte Verzicht auf gemeinsam höchstens zwei richtige von vier Vorhersagen greift bei 12 bzw. 24 der 360 Zeilen und bringt −14 bzw. +4 Treffer gegenüber JD. Bei den seltenen Klassen gehen ein bzw. 16 Treffer verloren. Auf KMNIST liegt die gewichtete Menge bei identischer Hauptzuteilung mit 8.580 über den 8.559 des JD. Die Viererwahl erreicht dort 888 seltene Treffer. Keine allgemeine Ablösung.

[Auswahltests](../tests/test_retain11jj.py) und [unabhängige Gegenproben](../tests/test_verify11ji.py) umfassen unmögliche binäre Verläufe, Budgetfehler, geänderte Meldungen und eine noch nicht gekaufte Unterrichtsposition. Vor dem Kauf blieb die Änderung in allen 45 Zeilen unsichtbar, danach betraf sie genau neun. Die kleinen vollständigen Vergleiche sind synthetisch. UCI 114,748 s und optimiert mit geändertem Hashstart 92,786 s bytegleich. Externe Neuberechnung und Grenzen im [Nachbau](COURSE11JI.md).
