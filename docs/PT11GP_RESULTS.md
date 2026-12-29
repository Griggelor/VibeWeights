# PT11GP · Die Einzelprüfung verdrängt Käufe

[Vorabplan](PT11GP_PLAN.md) im Stand `5ecb9a9b`. [Rohdaten](evidence/pt11/selection11gp/probe11gp.json) · [Versuch](../scripts/probe11gp.py) · [Empfänger](../src/vibeweights/probe11gp.py)

**Das Ziel ist verfehlt.** Bei zwei passenden Gebern löst der Empfänger mit Einzelprüfungen 1.188 von 3.072 Dreieraufträgen, mit einfachem Mitteln 1.877. Bei einer gemeinsamen falschen Regel kehrt sich der Vergleich um. Die vollständige GH-Mischung bleibt in allen vier Welten stärker als die Einzelprüfung.

## Was tatsächlich gelernt wird

Je Start sind 14 eigene Beobachtungen auf 0, 2, 4 und 8 Beispiele verteilt. Vier Tätigkeiten benötigen 12, 16, 20 und 24 Anwendungen. Beides wird unabhängig permutiert. Zwei getrennte [GM-Geber](PT11GM_RESULTS.md) lernen aus je 792 vorangegangenen Entscheidungen. Auch in der beschränkten Welt wird der zweite Geber ausgebildet. Der Empfänger erreicht dort nur die drei Angebote des ersten Gebers außerhalb der Lücke. In den gestörten Welten ist pro Geber eine Regel umgekehrt. Bei unabhängiger Wahl kann zufällig dieselbe betroffen sein.

Die vom Projektinitiator gewünschte selbständige Prüfung ist hier eine vorgegebene Auswahlregel. ChatGPT hat den Versuchsaufbau und die Prioritäten festgelegt. Die lokalen Gewichte und je Angebot die Bilanz aus beobachteten Erfolgsdifferenzen entstehen im Lauf. Eigene Lehre zählt mit Nachfrage geteilt durch bisherige Lehrzahl plus fünf. Bei neutraler Bilanz kostet eine weitere Prüfung Priorität im Verhältnis 1 zu viermal der nächsten Prüfzahl. Positiver Saldo zählt proportional zum Bedarf und geteilt durch Prüfzahl plus zwei. Verzicht zählt ein Zwölftel der Spitzennachfrage. Eine neue Lektion oder ein Kauf löscht veraltete Vergleiche des Fachs. Ein Kauf friert die bisherige Bilanz der erworbenen Zeile ein. Deren Gewicht verbindet zweimal die geschätzte Zusatzwirkung mit zweimal der positiven quadrierten Kosinusähnlichkeit zur lokalen Zeile. Nachfolgende eigene Lehre verändert die Ähnlichkeit.

## Vollständig gelöste Aufträge

Je Zelle stehen die Werte am Ende der zehn Gelegenheiten und nach vier weiteren eigenen Beispielen je Tätigkeit. Die 128 Starts sind innerhalb jeder Welt gepaart. Für alle Verfahren sind die Prüfaufträge identisch und vom Unterricht getrennt.

| Weg | Passend | Unabhängig gestört | Gemeinsam gestört | Beschränkt |
|---|---:|---:|---:|---:|
| Ausgangsstand | 744 / 1.162 | 744 / 1.162 | 744 / 1.162 | 744 / 1.162 |
| Gleichmäßig lokal | 1.108 / 1.311 | 1.108 / 1.311 | 1.108 / 1.311 | 1.108 / 1.311 |
| Gezielt lokal | 1.081 / 1.309 | 1.081 / 1.309 | 1.081 / 1.309 | 1.081 / 1.309 |
| Gezielt mit exakt bezahlter Zahl | 1.081 / 1.309 | 1.081 / 1.309 | 1.081 / 1.309 | 1.080 / 1.309 |
| Mittel | 1.877 / 2.057 | 1.091 / 1.289 | 870 / 990 | 1.396 / 1.631 |
| GH | 1.445 / 1.960 | 1.324 / 1.775 | 1.273 / 1.710 | 1.321 / 1.647 |
| Nur in der Lücke kaufen | 1.213 / 1.460 | 1.099 / 1.337 | 1.045 / 1.273 | 1.081 / 1.309 |
| Nur eine Kontrolle je unverändertem Angebot | 1.185 / 1.497 | 1.044 / 1.385 | 1.052 / 1.347 | 1.160 / 1.452 |
| Selbst gewählt | 1.188 / 1.498 | 1.049 / 1.386 | 1.058 / 1.350 | 1.173 / 1.433 |

Gegen GH gewinnt die freie Wahl direkt auf 29, 32, 33 und 34 Starts und verliert auf 81, 86, 82 und 77. Gegen das einfache Mittel gewinnt sie bei gemeinsamer Störung auf 73 und verliert auf 36. Bei passenden Quellen ist die Bilanz 2 zu 121. Weitere Prüfungen desselben unveränderten Angebots liefern gegenüber der Einmalprüfung nur 3, 5, 6 und 13 zusätzliche Aufträge.

| Welt | Kontrollen | Lehre | Käufe | Davon gestörte Regel | Verzicht | Lieferbytes | Einzelfälle in der Lücke von 768 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Passend | 807 | 189 | 284 | 0 | 0 | 26.872 | 531 |
| Unabhängig | 845 | 218 | 217 | 16 | 0 | 20.512 | 522 |
| Gemeinsam | 845 | 218 | 217 | 20 | 0 | 20.525 | 521 |
| Beschränkt | 517 | 593 | 165 | 0 | 5 | 15.601 | 493 |

Je Welt 1.280 Gelegenheiten. Die Größen betreffen die GM-Zeilen. Die vollständigen Kaufkontrollen erhalten 1.024, bei Beschränkung 384 Zeilen und verwenden verbleibende Gelegenheiten selbst. Die gleichmäßige lokale Wahl erreicht in der Lücke 537 Einzelfälle. Besonders bei passenden Gebern versäumt die Prüfung dort hilfreiche Käufe. Das Mittel erreicht 659.

## Bestand und Widerruf

Gewinne und Verluste betreffen dieselben Anwendungen. Ausgangspunkt ist unmittelbar vor der ersten Übernahme, andernfalls der Stand nach den zehn Gelegenheiten. Die erste Differenz enthält auch spätere bezahlte Lehre. Die zweite beginnt am Ende dieser zehn Gelegenheiten.

| Welt | Einzelfälle bis Kaufende neu / verloren | Dreieraufträge neu / verloren | Einzelfälle nach Fortlernen | Dreieraufträge nach Fortlernen |
|---|---:|---:|---:|---:|
| Passend | 399 / 93 | 560 / 119 | 405 / 221 | 612 / 302 |
| Unabhängig | 343 / 107 | 442 / 153 | 414 / 233 | 631 / 294 |
| Gemeinsam | 309 / 104 | 434 / 135 | 407 / 239 | 589 / 297 |
| Beschränkt | 317 / 120 | 502 / 161 | 387 / 202 | 530 / 270 |

883 Einzelentzüge nach Speicherung und Fortlernen stimmen mit der jeweiligen Neuberechnung ohne diese Zeile bei gleicher eigener Lehre und gleichen übrigen Lieferungen überein. Das prüft direkten Einfluss. Es macht frühere Entscheidungen unter dem Einfluss der Zeile nicht rückgängig. Der isolierte Neustart verwendet nur den GM-Kopf und neue Eingaben. Der Empfänger behält für spätere Entzüge die Herkunft der übernommenen Gewichte. Die Bestätigung stammt im Labor vom vertrauenswürdigen Versuchshost.

## Nachvollzug

Die [Gegenprüfung](../tests/test_guard11gp.py) deckte auf, dass ein Beleg über Hextext auch ein Paket bestätigen konnte. Typkennzeichen trennen beide jetzt. Die [eigenen Tests](../tests/test_probe11gp.py) prüfen unter anderem veraltete Urteile und typfalsche Neuanwendungen. Der zweite volle Lauf nach der Reparatur war bytegleich. Die unabhängige [Nachrechnung](evidence/pt11/selection11gp/verify_gp.py) verwendet die GH-Grundrechnung der Standardbibliothek und wiederholt den Versuch aus den Starts. Beide Modi bestanden. Die Rohdaten führen pro Weg zwei Masken und zuletzt den Stand vor der ersten Übernahme. Je sechs Hexstellen kodieren die 24 Einzel- und 24 Dreieraufträge, erstes Ergebnis im niederwertigsten Bit. Aktionsbytes 0–3 bedeuten Lehre, 4–11 Prüfung, 12–19 Kauf und 20 Verzicht. Fachfolge ist Wartung, Betrieb, Diagnose, Einsatz, Geberfolge A und B.

```bash
export PYTHONPATH=src:scripts:tests
D=docs/evidence/pt11/selection11gp
python -B -W error -m unittest test_probe11gp test_guard11gp
python -B -W error scripts/probe11gp.py | cmp "$D/probe11gp.json" -
python -I -S -B -W error "$D/verify_gp.py"
python -I -S -B -O -W error "$D/verify_gp.py"
```

Der vollständige Wiederholungslauf dauerte hier rund 38 Sekunden. [GT](PT11GT_PLAN.md) prüft, ob derselbe bezahlte Vergleich mehreren Käufen zugutekommen kann. Keine Aktivierung und keine Änderung von Population oder Kern.

[Anschlussversuch mit gelernter Mischung und ungesehenen Störungen](PT11GP2_RESULTS.md) · [Gesamtübersicht](COURSE11GP.md)
