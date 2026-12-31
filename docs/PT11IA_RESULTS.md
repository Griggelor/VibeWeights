# PT11IA, ID, IH und IL · Die Reserve hilft nur in einzelnen Gruppen

[Vorabplan](PT11IA_PLAN.md) · [Lernregel](../src/vibeweights/displace11ia.py) · [FT-Lauf](../scripts/displace11ia.py) · [Tests](../tests/test_displace11ia.py) · [Messdaten](evidence/pt11/effort11hy/ia.json) · [Nachrechnung](evidence/pt11/effort11hy/verify_ia.py)

**Alle vier vorab festgelegten Ziele verfehlt.** Flexibles GS bleibt Referenz im Sprachlabor. Bei wechselnden Mitteln bringt der Schutz seltener Lektionen 25 zusätzliche Treffer gegenüber GS. Ohne die zwei besten Gruppen fehlen 16. Bei knappen Mitteln verändert die Lernregel keine einzige Zuteilung. Keine Aktivierung.

## IA · Zwei bezahlte Unterrichtsverläufe

Die Projektvorgabe verlangt eine Gruppenentscheidung unter Konkurrenz um dieselben Mittel. Der Versuchsaufbau legt vier Schüler, die GS-Gebote, eine einzelne Einheit Reserve und zwölf Merkmale fest. Die Gruppe lernt die Koeffizienten aus eigenen Anwendungen im synthetischen FT-Unterricht. Vor dem ersten Kauf jedes Periodenpaares entstehen zwei Kopien mit denselben Schülern und Geboten. Die Arme erhalten eigene FT-Sitzungen und bezahlen alle Entscheidungen gesondert. Ein vorab gezogener Arm liefert den Schülerstand für das nächste Paar. Die zweite Ausführung ist zusätzlicher Versuchsaufwand. Es gibt keinen kostenlosen Blick auf die Folgen unterlassener Käufe.

| Gruppen und Arm | Früh bezahlt | Spät bezahlt | Sichtbare Treffer früh | Sichtbare Treffer spät | Alle Treffer |
|---|---:|---:|---:|---:|---:|
| 60 Lernen, GS | 973 | 111 | 9.426 | 9.257 | 26.958 |
| 60 Lernen, Reserve | 863 | 221 | 9.376 | 9.266 | 26.889 |
| 16 Prüfung, GS | 237 | 23 | 2.307 | 2.347 | 6.848 |
| 16 Prüfung, Reserve | 202 | 58 | 2.300 | 2.368 | 6.889 |

In 180 Lernpaaren kostet die Reserve früh 50 sichtbare Treffer und bringt spät neun zurück. Die 48 neuen Paare liefern früh −7 und spät +21. Die Vorhersage des Nettoeffekts hat dort einen mittleren quadratischen Fehler von **19,041** gegenüber 18,250 bei stets null und 18,435 beim festen Lernmittel von −0,227778. Die Reserve gewinnt in 14 Paaren, verliert in zwölf und bleibt in 22 gleichauf. Der Preis bezieht sich auf das ganze neu geplante Paar. Er identifiziert keinen kausalen Einzelwert einer bestimmten Lektion.

Die Regression mit Strafe 32 erhält die Differenz der sichtbaren Teiltreffer beider bezahlter Wege in Millionsteln. Sie nutzt vor der ersten Entscheidung eine Konstante, den Etat, die Zahl der Käufe jeder Preisstufe, die Zahl geänderter Zuweisungen, einen ungenutzten Rest, die GS-Gebotssumme und deren Verlust bei Reserve sowie je Preis das größte und das mittlere positive Schülergebot einschließlich Nullen bei fehlendem Nutzen. Verdeckte Erfolge, spätere Gebote und Quellenkennungen bleiben außen vor.

## ID und IH · Jetzt kaufen oder später neu verteilen

ID hält bei positiver Schätzung früh mindestens eine Einheit zurück. IH lässt jede Werkstatt die Verschiebung verhindern, falls dadurch ihre konkrete seltene GS-Lektion entfiele. Selten bedeutet genau eine Anfrage für diese Tätigkeit beim Schüler in dieser Periode. Spät verteilt GS den tatsächlichen Rest. Für jede Prüfserie gibt es 16 frische Gruppen, 48 Fenster und 3.072 Anwendungen je Verfahren, darunter 768 seltene. Die Kontrollköpfe bei Mittelung und Entzug verwenden dieselben bezahlten Lektionen und ändern keine Rückmeldungen.

| Verfahren | Ein Wechsel | Selten | Knapp | Selten | Wechselnde Mittel | Selten |
|---|---:|---:|---:|---:|---:|---:|
| Flexibles GS | 7.154 | 1.793 | 7.213 | 1.858 | 7.148 | 1.773 |
| Stets eine Einheit zurückhalten | 7.140 | 1.779 | 7.214 | 1.845 | 7.168 | 1.766 |
| Früh höchstens die Hälfte | 7.193 | 1.824 | 7.271 | 1.860 | 7.130 | 1.728 |
| ID | 7.148 | 1.791 | 7.213 | 1.858 | 7.128 | 1.780 |
| ID nur Eigenlehre | 7.098 | 1.818 | 7.155 | 1.853 | 7.033 | 1.757 |
| ID einfaches Mittel | 7.140 | 1.791 | 7.207 | 1.857 | 7.115 | 1.777 |
| ID nach Entzug | 7.061 | 1.815 | 7.058 | 1.844 | 7.009 | 1.747 |
| IH | 7.154 | 1.793 | 7.213 | 1.858 | 7.173 | 1.780 |
| IH nur Eigenlehre | 7.114 | 1.821 | 7.155 | 1.853 | 7.077 | 1.752 |
| IH einfaches Mittel | 7.149 | 1.793 | 7.207 | 1.857 | 7.160 | 1.777 |
| IH nach Entzug | 7.061 | 1.815 | 7.058 | 1.844 | 7.053 | 1.739 |

Beim ersten Test spricht die Schätzung in 16 von 48 Fenstern für die Reserve. Nur dreimal verändert das die frühe Zuteilung, weil GS teilweise ohnehin Restmittel lässt. ID verliert zwei Gruppen und gewinnt keine. IH verhindert alle drei Änderungen und erhält sechs Treffer mehr als ID, zwei davon selten. Gegen GS bleibt jede Gruppe gleichauf.

## IL · Übertragung ohne Nachlernen

Alle Verfahren zahlen pro Serie genau 284, 121 bzw. 192 Einheiten. Eine Einheit bezahlt eine Frage oder Übernahme, zwei bezahlen eine Doppelfrage oder Prüfung mit Kaufoption einschließlich Ablehnung. Die Eigenkontrollen zahlen auch je Schüler und Periode exakt gleich. Die sechs Vorfragen je Schüler, Spendertraining und Anwendungen liegen außerhalb des Etats. Die folgende Tabelle trennt die engeren und weiteren Fenster. Die Treffer zählen über beide Perioden.

| Serie | Etat je Fenster | Bezahlt gesamt je Verfahren | GS | ID | IH |
|---|---:|---:|---:|---:|---:|
| Ein Wechsel | 4 | 100 | 3.670 | 3.670 | 3.670 |
| Ein Wechsel | 8 | 184 | 3.484 | 3.478 | 3.484 |
| Knapp | 2 | 46 | 3.410 | 3.410 | 3.410 |
| Knapp | 3 | 75 | 3.803 | 3.803 | 3.803 |
| Wechselnd | 2 | 48 | 3.685 | 3.675 | 3.666 |
| Wechselnd | 6 | 144 | 3.463 | 3.453 | 3.507 |

Bei zwei oder drei Einheiten empfiehlt die Schätzung nie eine Reserve. Die einfache Halbierung schlägt beide Lernwege um 58 Treffer. Bei zwei und sechs Einheiten verändert ID 14 frühe Vergaben. IH verhindert zwei Änderungen und verändert zwölf Vergaben. Das Plus von IH gegenüber ID von 45 Treffern stammt aus einer einzigen Gruppe, seltene Treffer bleiben gleich. Gegen GS gewinnen und verlieren beide in je fünf Gruppen. Bei zwei Einheiten unterscheiden sich die Ergebnisse trotz gleicher Entscheidungsregel durch die bereits gelernten persönlichen Lektionen aus früheren Fenstern. Die späten Zahlungen bei wechselnden Mitteln betragen drei für GS, 17 für ID und 15 für IH.

Ein nächster Versuch sollte den Preis gezielt dort schätzen, wo eine Reserve wirklich einen Kauf verdrängt, und kleine Etats schon im Unterricht abdecken. Die einfache Halbierung bleibt wichtige Kontrolle. Über neue menschliche Sprache sagen diese Ergebnisse nichts aus.

## Nachbau und Grenzen

```bash
export PYTHONPATH=src:scripts:tests OPENBLAS_NUM_THREADS=1
python -B -W error -m unittest test_displace11ia
d=docs/evidence/pt11/effort11hy
python -B -W error scripts/displace11ia.py > /tmp/ia.json
cmp /tmp/ia.json "$d/ia.json"
python -B -I -S -W error "$d/verify_ia.py"
python -B -O -I -S -W error "$d/verify_ia.py"
```

Der Hauptlauf unter Python 3.12.16 und NumPy 2.3.5 dauerte 101,93 s. Die optimierte Wiederholung mit geändertem Hash-Start ergab in 106,16 s dieselben 166.444 Bytes. Alle 16.320 gepackten Köpfe lieferten ohne Spender im isolierten Prozess dieselben Entscheidungen. Sieben Tests bestanden in 7,16 s ohne Warnungen oder Auslassungen. Der Test mit veränderten verdeckten Treffern erhält die Lernbeispiele unverändert.

Der unabhängige Prüfer rekonstruiert aus den komprimierten Einzelbelegen Gebotsauswahl, Sichtbarkeit, Regression mit Brüchen, tatsächliche Zahlungen, seltene Treffer, Entscheidungen und Gesamturteile. Er erkannte acht einzelne Änderungen an Wahl, Rückmeldung, Gebot, Koeffizient, seltenem Treffer, bereinigtem Vorsprung, Kopfzahl und Urteil. Die Erzeugung der GS-Gebote, die Weiterführung des gezogenen Schülerstands und die FT-Anwendungen selbst erfordern den Hauptlauf. Der Wiederanlauf ist ein eigener Versuch.
