# PT11KS · Auf neuen Schulen gewinnt die gelernte Wahl 62 Treffer, die Unterrichtsmenge allein 69

**Der eingefrorene Regler überträgt einen Vorteil gegenüber dem Eigenkopf, verfehlt aber das Hauptziel.** Auf 9.216 Anwendungen erreicht er 3.599 richtige Antworten gegenüber 3.537 lokal. In zwölf von 16 Schulen gewinnt er, in drei verliert er. Nach Weglassen der zwei größten Gewinne bleiben 32 zusätzliche Treffer. Eine einfachere Wahl allein nach der Menge des eigenen Unterrichts erreicht jedoch 3.606 Treffer. Die größte Lücke zu dieser Kontrolle entsteht bei teilweise passenden Quellen.

Bei vierfachem Schadenpreis trifft der Regler eine andere Wahl. **Zwölf Reparaturen und ein neuer Fehler ergeben einen gewichteten Saldo von +8.** Alle 13 Änderungen der Richtigkeit fallen in die ersten beiden Lektionen. Die [positionsgenaue Nachrechnung KW](PT11KW_RESULTS.md) weist dafür neun unterschiedliche reparierte Fragen nach. Der Vorteil gegenüber der Wahl nach Unterrichtsmenge verschwindet nach Weglassen der zwei günstigsten Vergleichsschulen. Diese zusätzliche Diagnose begründet keine automatische Freigabe.

[Vorabplan](PT11KS_PLAN.md) · [Festlegung cea74444](https://github.com/Griggelor/VibeWeights/commit/cea74444) · [Messstand 82ecea6c](https://github.com/Griggelor/VibeWeights/commit/82ecea6c) · [Originaldatenlauf 53025306056](https://github.com/Griggelor/VibeWeights/actions/runs/53025306056) · [Messarchiv](evidence/pt11/lease11kk/ks.json) · [Auswertung](evidence/pt11/lease11kk/report_ks.py)

## KS.1 bis KS.3 · Was an den Schulen neu ist

Die [Auswahl](../scripts/pools11ks.py) bindet alle neun ursprünglichen Dateien und rekonstruiert zuerst die vollständigen [KK-Sperren](PT11KK_PLAN.md). Die zweite Auswahl ergänzt 5.888 Beiträge aus [GoEmotions](https://github.com/google-research/google-research/tree/master/goemotions). Über beide Durchgänge sind es je 11.776 verschiedene Verfasser- und Gesprächskennungen. Gesperrt bleiben außerdem identische JO-Eingaben und Wortmengen mit Jaccard-Ähnlichkeit ab 4/5, einschließlich der früheren Sprachbestände. Die zweite Auswahl übersprang 11.321 Kandidaten bei bereits voller Klasse, 7.497 wegen belegter Verfasser- oder Gesprächskennung, 165 wegen gleicher Vektoren und 40 wegen ähnlicher Wortmengen. Die Zähler nennen jeweils den ersten Ausschlussgrund.

Die acht häufigsten der 16 bereits betrachteten nichtneutralen Klassen bilden nun gemeinsam die lokale Aufgabe. Die übrigen acht dienen als fremde Quelle. Grundlage ist die [vorherige Häufigkeitserhebung](https://github.com/Griggelor/VibeWeights/actions/runs/53021568491). Jede der 16 Schulen erhält zehn passende und zehn fremde Geberbeispiele je zugehöriger Klasse, je zwei lokale Anfangsbeispiele und zwölf eigene Lektionen mit je zwei weiteren Beispielen pro lokaler Klasse. Die anonyme Bank enthält acht, vier oder keine passenden Zeilen. Der Empfänger erfährt die tatsächliche Passung nicht.

Neu sind die Beiträge, die getrennten Kennungen und die Klassenkombination. Einzelne Kategorien, Sprache, Aufgabenform und Herkunft sind bereits bekannt. Die Filter erkennen keine beliebigen Paraphrasen oder mehrere Konten derselben Person. Gegenstand der Vorhersage sind die Kategorien der annotierenden Personen. Rückschlüsse auf den tatsächlichen Gemütszustand der Verfasser sind daraus nicht möglich.

## KS.4 und KS.5 · Vergleich bei einfachem Schadenpreis

Die [Strategie](../src/vibeweights/strategy11kr.py) lernt vorab aus allen 576 Vergleichszeilen von [KR](PT11KR_RESULTS.md). Sie bleibt in allen 16 Schulen eingefroren. Der Eigenkopf lernt nach jeder Lektion weiter. Vor der Antwort stehen nur die bisherigen eigenen Beispiele und die angebotenen anonymen Gewichte zur Verfügung. Die Strategie schätzt aus Unterrichtsmenge und sechs Merkmalen der Gewichte die erwarteten Reparaturen und Schäden der acht Wege. Die beiden vereinfachten Regler verwenden allein die Unterrichtsmenge oder nur das bisherige Gesamtergebnis je Verfahren.

Jede der **3.072 neuen Fragen** wird mit drei gleich gewichteten Angeboten ausgewertet. Das ergibt 9.216 Anwendungen je Verfahren. Reparaturen und Schäden messen die Änderung gegenüber der jeweils zeitgleichen lokalen Antwort. **Differenz** bedeutet Saldo der gelernten Wahl abzüglich des Saldos der jeweiligen Kontrolle. Für den Rest entfallen die zwei für die gelernte Wahl günstigsten Schuldifferenzen, für jede Kontrolle getrennt. Fehlende Schulen bis 16 sind Gleichstände.

| Verfahren | Richtig | Repariert | Neu falsch | Saldo | Differenz | Siege ∶ Niederlagen | Rest |
|---|---:|---:|---:|---:|---:|---:|---:|
| Gelernte Wahl | 3.599 | 250 | 188 | +62 | – | – | – |
| Nur Unterrichtsmenge | 3.606 | 238 | 169 | +69 | −7 | 8∶6 | −15 |
| Ohne Merkmale | 3.592 | 226 | 171 | +55 | +7 | 9∶5 | −3 |
| Eigenkopf | 3.537 | 0 | 0 | 0 | +62 | 12∶3 | +32 |
| Festes Viertel | 3.584 | 147 | 100 | +47 | +15 | 11∶5 | +1 |
| Feste Hälfte | 3.592 | 226 | 171 | +55 | +7 | 9∶5 | −3 |
| KD | 3.534 | 209 | 212 | −3 | +65 | 10∶5 | +38 |
| Gegenseitige Zuordnung | 3.597 | 450 | 390 | +60 | +2 | 6∶10 | −28 |
| Vollständige Zuordnung | 3.557 | 517 | 497 | +20 | +42 | 10∶6 | +8 |
| Einzelziel | 3.586 | 329 | 280 | +49 | +13 | 7∶6 | −11 |
| Projektion | 3.435 | 393 | 495 | −102 | +164 | 16∶0 | +127 |

Gegen jede Kontrolle waren mehr Treffer, mehr Siege als Niederlagen und ein positiver Rest gefordert. Alle drei Bedingungen sind gegenüber lokal, Viertel, KD, vollständiger Zuordnung und Projektion erfüllt. Gegen die Unterrichtsmenge stehen zwölf zusätzlichen Reparaturen 19 zusätzliche Schäden gegenüber. Die Wahl ohne Merkmale verwendet durchgehend die feste Hälfte. Gegenüber beiden beträgt der Rest −3. Gegen die gegenseitige Zuordnung reichen zwei zusätzliche Treffer bei zehn verlorenen Schulen ebenfalls nicht aus.

Die festen Stärken und KD verwenden die teilweise Zuordnung aus [KL](PT11KL_RESULTS.md). Gegenseitige und vollständige Zuordnung mischen jeweils mit halber Stärke. Das [KQ-Einzelziel](PT11KQ_RESULTS.md) nutzt je Geberrichtung nur die stärkste eindeutige positive Klasse, die Projektion alle korrigierten Kontraste.

### Welche Angebote helfen und wann?

Je Lage 3.072 Anwendungen. Der Eigenkopf trifft jeweils 1.179-mal. Die erste und zweite Hälfte umfassen die Lektionen 0 bis 5 und 6 bis 11. Der Rest vergleicht hier ausschließlich die gelernte Wahl mit dem Eigenkopf.

| Angebot | Richtig | Repariert | Neu falsch | Saldo | Erste Hälfte | Zweite Hälfte | Siege ∶ Niederlagen | Rest |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 8 von 8 passend | 1.229 | 158 | 108 | +50 | +42 | +8 | 12∶4 | +31 |
| 4 von 8 passend | 1.190 | 67 | 56 | +11 | +17 | −6 | 7∶4 | +2 |
| Keine passend | 1.180 | 25 | 24 | +1 | +3 | −2 | 7∶4 | −3 |
| Passend zu fremd | 1.219 | 93 | 53 | +40 | +42 | −2 | 11∶2 | +24 |
| Fremd zu passend | 1.190 | 90 | 79 | +11 | +3 | +8 | 9∶6 | −2 |

Bei fremden Gebern ist der geforderte Gleichstand mit lokal um einen Treffer übertroffen. Die 24 neuen Fehler und der negative Rest schließen eine allgemeine Schutzgarantie aus. Bei teilweise passenden Gebern liegt die gelernte Wahl 14 Treffer hinter der einfachen Unterrichtsregel. Bei voller Passung gewinnt sie zwei und bei fehlender Passung fünf gegen dieselbe Kontrolle.

Über die drei Hauptlagen ergeben 120 Reparaturen und 58 Schäden in den ersten sechs Lektionen den gesamten Vorsprung von 62. In den letzten sechs stehen 130 Reparaturen ebenso vielen Schäden gegenüber. Die Fragen unterscheiden sich zwischen den Hälften. Diese nachträgliche Aufteilung liefert keinen belastbaren Zeitpunkt für einen Entzug. Die beiden Wechselverläufe kombinieren dieselben Antworten vor und nach Schritt 6 neu. Sie zählen weder als zusätzliche unabhängige Fragen noch zur Hauptsumme.

### Welche Methode der Regler tatsächlich einsetzt

Die Auswahl fällt je Lektion und Angebot für 16 Fragen gemeinsam. Pro Tabellenzeile sind es 192 Wahlen. Die letzte Spalte zählt Köpfe mit anderer Gewichtskennung als der zugehörige Eigenkopf. Ein gewähltes Verfahren kann ohne wirksamen Zusatz bleiben.

| Preis | Passung | Lokal | Viertel | Hälfte | KD | Gegenseitig | Vollständig | Einzelziel | Projektion | Kopf verändert |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 8 von 8 | 0 | 8 | 42 | 0 | 84 | 49 | 9 | 0 | 189 |
| 1 | 4 von 8 | 42 | 34 | 77 | 0 | 1 | 27 | 11 | 0 | 138 |
| 1 | 0 von 8 | 92 | 56 | 8 | 0 | 0 | 20 | 16 | 0 | 54 |
| 4 | 8 von 8 | 170 | 21 | 1 | 0 | 0 | 0 | 0 | 0 | 15 |
| 4 | 4 von 8 | 156 | 31 | 3 | 1 | 1 | 0 | 0 | 0 | 21 |
| 4 | 0 von 8 | 151 | 41 | 0 | 0 | 0 | 0 | 0 | 0 | 5 |

Bei einfachem Preis wählt der Regler in 442 von 576 Fällen einen Fremdweg. 381 Köpfe ändern sich. Die gegenseitige Zuordnung kommt 84-mal bei vollständiger Passung, einmal bei teilweiser Passung und nie bei fremden Gebern zum Zuge. Die Verteilung zeigt, dass die Gewichtsmerkmale die Wahl beeinflussen. Sie belegt keine zuverlässige Erkennung passender Geber.

## Diagnose mit vierfachem Schadenpreis

Die Wahl wird erneut mit dem Preis vier getroffen. Der Saldo ist jetzt **Reparaturen minus viermal neue Fehler**. Die acht festen Methoden bleiben unverändert. Die Wahl ohne Merkmale bleibt vollständig lokal. Der Regler wählt 477-mal den Eigenkopf und 99-mal ein anderes Verfahren. Nur 41 der 576 Köpfe ändern sich tatsächlich.

| Verfahren | Richtig | Repariert | Neu falsch | Saldo | Differenz | Siege ∶ Niederlagen | Rest |
|---|---:|---:|---:|---:|---:|---:|---:|
| Gelernte Wahl | 3.548 | 12 | 1 | +8 | – | – | – |
| Nur Unterrichtsmenge | 3.544 | 8 | 1 | +4 | +4 | 3∶1 | −1 |
| Ohne Merkmale | 3.537 | 0 | 0 | 0 | +8 | 5∶1 | +1 |
| Eigenkopf | 3.537 | 0 | 0 | 0 | +8 | 5∶1 | +1 |
| Festes Viertel | 3.584 | 147 | 100 | −253 | +261 | 15∶1 | +156 |
| Feste Hälfte | 3.592 | 226 | 171 | −458 | +466 | 16∶0 | +336 |
| KD | 3.534 | 209 | 212 | −639 | +647 | 16∶0 | +470 |
| Gegenseitige Zuordnung | 3.597 | 450 | 390 | −1.110 | +1.118 | 16∶0 | +868 |
| Vollständige Zuordnung | 3.557 | 517 | 497 | −1.471 | +1.479 | 16∶0 | +1.198 |
| Einzelziel | 3.586 | 329 | 280 | −791 | +799 | 16∶0 | +586 |
| Projektion | 3.435 | 393 | 495 | −1.587 | +1.595 | 16∶0 | +1.316 |

**Woher kommen die zwölf Reparaturen?** Bei vollständig passenden Quellen sind es sechs mit einem Schaden, bei teilweise passenden sechs ohne Schaden und bei fremden keine Änderung der Richtigkeit. Neun Reparaturen und der einzige Schaden entfallen auf das Viertel, zwei Reparaturen auf die Hälfte und eine auf gegenseitige Zuordnung. In beiden Wechselverläufen gilt die Wirkung der frühen Quelle. Passend zu fremd ergibt +2, fremd zu passend 0.

| Schule mit mindestens einer Änderung | Repariert | Neu falsch | Saldo |
|---|---:|---:|---:|
| 28304 | 1 | 0 | +1 |
| 28305 | 2 | 0 | +2 |
| 28307 | 2 | 0 | +2 |
| 28308 | 1 | 0 | +1 |
| 28313 | 5 | 0 | +5 |
| 28315 | 1 | 1 | −3 |

In zehn Schulen ändern sich weder Reparatur- noch Schadenszahl gegenüber lokal. Eine Schule liefert allein fünf der acht gewichteten Gewinnpunkte. Gegen die Unterrichtsregel beträgt der Vorsprung vier, der Rest nach Entfernen der zwei stärksten Schuldifferenzen jedoch −1. Bei dieser geringen Zahl beobachteter Änderungen ist der Befund empfindlich gegenüber einzelnen Fällen.

**Aus den Summen allein ergibt sich eine Spanne von neun bis elf Fragen.** Die archivierten Summen zählen Anwendungen. In Schule 28307 wählt der Regler in Lektion 0 bei vollständiger und teilweiser Passung jeweils die halbe Stärke. Gewichtsfingerabdruck, Fragen und Eigenkopf sind identisch. Dieselbe Reparatur zählt zweimal. In Schule 28313 entfallen auf die ersten beiden Lektionen jeweils 1 und 1 sowie 2 und 1 Reparaturen über die beiden Angebote mit passenden Zeilen. Bei unterschiedlichen Köpfen können sich diese Erfolge innerhalb einer Lektion überschneiden. Das Archiv enthält je Kopf nur die Anzahlen. Die Untergrenze verwendet deshalb je Schule und Lektion die größere Zahl, die Obergrenze entfernt die sicher doppelt gezählte Reparatur. Es gibt keine Grundlage für zwölf unabhängige Erfolge.

## KS.6 und KS.7 · Ausführung und Nachweise

Der [Versuch](../scripts/holdout11ks.py) wählt im Hauptweg vor jeder Lektion genau einen Kopf. Erst die Gegenrechnung bildet alle acht Köpfe und prüft die gewählte Kennung sowie jede einzelne Antwort auf Übereinstimmung. Der Entzug muss den aktuellen Eigenkopf unverändert wiederherstellen. Die [getrennte Prüfung ab den neun Originaldateien](evidence/pt11/lease11kk/verify_ks.py) rekonstruiert im verlinkten GitHub-Lauf die Eingabesperren, die Gewichtsstände und die Bilanz. Die 576 Konstellationen ergeben 4.608 geprüfte Köpfe und 3.456 Wahlen einschließlich der Kontrollen und Preisvarianten.

Die lokale Gegenprüfung ab dem Archiv reproduzierte alle 3.456 Wahlen aus den KR-Ergebnissen und den gespeicherten KS-Merkmalen mit beiden Rechenwegen. Eine getrennte Auswertung der Wirkungszahlen, Kopfkennungen und Schulzugehörigkeiten bestätigte alle 168 Ausgabezeilen des Berichts. Sie erlaubt keine vollständige Wiederherstellung einzelner Antworten ohne die Originaldaten. SHA-256 des KS-Archivs `9bbc9d54d0923b28b3db46d15eadb7b48610d0cd092a27ddb9b014447430f737`.

[Auswahltests](../tests/test_pools11ks.py) und [Einsatztests](../tests/test_holdout11ks.py) prüfen unter anderem belegte Kennungen, gleiche und nahe Eingaben, Unterdeckung, veränderte Lernhistorie, Zukunftsdaten sowie einen ausgetauschten Kopf bei gleicher Trefferzahl. Die 326 lokalen Regressionstests bestanden regulär und mit Python-Optimierung. Die neun KS-Tests bestanden in der gezielten Gegenprüfung nochmals in beiden Betriebsarten. Diese Testmengen überschneiden sich.

Der erste Befehl erzeugt die Tabellen aus dem Archiv. Die folgenden Aufrufe benötigen die Projektmodule und NumPy. Für den letzten Aufruf bezeichnet `ORIGINALS` das lokale Verzeichnis mit den [neun gebundenen Dateien](evidence/pt11/lease11kk/kk.json).

```bash
D=docs/evidence/pt11/lease11kk
python -I -S -B -W error "$D/report_ks.py"
export PYTHONPATH=src:scripts:tests OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B -W error -m unittest -q test_holdout11ks test_pools11ks
python -O -B -W error -m unittest -q test_holdout11ks test_pools11ks
python -I -B -W error "$D/verify_ks.py" "$D/ks.json" "$ORIGINALS" "$D/kr.json"
```

Der Versuch belegt die Übertragung einer Auswahlregel innerhalb derselben begrenzten Aufgabe. Eine dauerhafte Änderung der Kompetenzen durch Geber, ein Laufzeitvorteil und eine Freigabe für unbekannte Quellen bleiben offen. [KT](PT11KT_PLAN.md) untersucht das Weiterlernen allein mit der Rückmeldung zur jeweils ausgeführten Wahl. Dabei werden dieselben KS-Aufgaben erneut verwendet.
