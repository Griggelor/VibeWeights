# PT11KQ · Fast jede aktive Geberzeile geht in alle acht Klassen ein

**Die Mehrfachprojektion verfehlt das Nutzenziel.** Bei vollständig passenden Quellen beantwortete sie 1.010 von 3.072 neuen Aufgaben richtig, 25 weniger als der Eigenkopf und 103 weniger als die gegenseitig eindeutige Zuordnung. Ohne passende Klasse verlor sie 67 Treffer gegenüber lokal. In dieser Lage war sie in allen acht Schulen schwächer als der Eigenkopf.

Die Beschränkung auf eine einzige positive Zielklasse pro Geberzeile erreichte 1.079 Treffer bei vollständiger Passung. Sie gewann in allen acht Schulen gegen lokal, lag aber 34 Treffer hinter der gegenseitigen Zuordnung. Auch sie schadete bei fremden Quellen. **Keine der vier Varianten erfüllt alle Kriterien.** Wir behalten die einfacheren Zuordnungen als Kontrollen bei. Eine automatische Übernahme ist nicht begründet.

[Vorabplan](PT11KQ_PLAN.md) · [Festlegung 49b4e5a3](https://github.com/Griggelor/VibeWeights/commit/49b4e5a3) · [Messstand 73b43a3b](https://github.com/Griggelor/VibeWeights/commit/73b43a3b) · [Originaldatenlauf 53023849456](https://github.com/Griggelor/VibeWeights/actions/runs/53023849456) · [Archiv](evidence/pt11/lease11kk/kq.json) · [Auswertung](evidence/pt11/lease11kk/report_kq.py)

## KQ.1 bis KQ.4 · Was die Projektion lernt

Die acht [KL-Schulen](PT11KL_RESULTS.md) mit jeweils zwei Empfängern sind **Entwicklungsdaten**. Die Auswahl der englischen Beiträge und ihre Grenzen stehen im [KK-Plan](PT11KK_PLAN.md). Jeder Empfänger kennt acht Klassen. Er lernt anfangs an zwei Beispielen pro Klasse. Vor jeder der zwölf weiteren Lektionen beantwortet er jeweils zwei neue Fragen pro Klasse. Erst danach erhält er die Lösungen. Alle Verfahren sehen denselben Eigenunterricht. Zusätzlich fragen wir dieselben 1.280 zurückgehaltenen Aufgaben vor und nach den zwölf Lektionen ab.

Die [Projektion](../src/vibeweights/projection11kq.py) verwendet die anonymen Gebergewichte und die schon aufgelösten lokalen Beispiele. Sie entfernt leere Zeilen, Mehrfachkopien und exakte Eigenkopien. Für jede verbleibende Zeile misst sie, wie stark die mittlere Antwort auf jede lokale Klasse vom Gesamtmittel abweicht. Die Abweichung kann positiv oder negativ sein. Die geschätzte Streuung innerhalb der Klassen schwächt unsichere Beiträge. Bei fehlendem Kontrast oder nur einem Beispiel je Klasse bleibt der Beitrag null.

Die Beiträge werden in Einheiten von 1/32.768 gerundet, vorzeichenrichtig zum Eigenkopf addiert und die veränderten Zeilen neu normiert. Bei vollständiger Auslöschung bleibt die eigene Zeile erhalten. Jeder neue Stand beginnt beim reinen Eigenkopf. Ein exportierter Kopf enthält bereits die ganze Mischung.

| Variante | Auswahl der Koeffizienten |
|---|---|
| Projektion (`project`) | Alle Kontraste mit Streuungskorrektur |
| Halbiert (`weaker`) | Dieselben Beiträge vor der Rundung halbiert |
| Ungekürzt (`raw`) | Alle Kontraste ohne Streuungskorrektur |
| Einzelziel (`single`) | Nur das eindeutige positive Maximum jeder korrigierten Geberrichtung |

Die neuen Vergleichsverfahren `mutual` und `full` übernehmen zugeordnete Gewichte jeweils mit halber Stärke. Das erste verlangt auf beiden Seiten ein eindeutiges bestes Gegenstück, das zweite maximiert die Summe über eine vollständige Zuordnung. Die festen Viertel und Hälften aus KL verwenden dessen teilweise Zuordnung. KD schätzt die Stärke für jede vorgeschlagene Zeile. Nur das gemeinsame Training kennt zusätzlich die passenden Originalbeispiele des Gebers samt Zielklassen und bleibt daher außerhalb der Gewichtsvergleiche.

## KQ.5 · Neue Aufgaben und dieselben Kontrollfragen

Jede Zeile umfasst 3.072 Vorhersagen vor der jeweiligen Lektion. Reparaturen und neue Fehler beziehen sich auf den Eigenkopf. Die Spalte „Vierfach“ berechnet Reparaturen abzüglich der vierfachen Zahl neuer Fehler bei unveränderter Auswahl. Die letzten beiden Spalten zählen richtige Antworten auf den 1.280 festen Kontrollfragen. Angebot und Verfahren erzeugen wiederholte Anwendungen auf denselben Aufgaben.

| Passung | Verfahren | Richtig | Repariert | Neu falsch | Vierfach | Anfang | Ende |
|---|---|---:|---:|---:|---:|---:|---:|
| Ohne Geber | Eigenkopf | 1.035 | 0 | 0 | 0 | 258 | 523 |
| Mit Beispielen | Gemeinsames Training | 1.210 | 371 | 196 | −413 | 430 | 549 |
| 8 von 8 | KD | 1.031 | 127 | 131 | −397 | 260 | 500 |
| 8 von 8 | Vollständige Zuordnung | 1.105 | 216 | 146 | −368 | 297 | 527 |
| 8 von 8 | Gegenseitige Zuordnung | 1.113 | 202 | 124 | −294 | 305 | 536 |
| 8 von 8 | Feste Hälfte | 1.081 | 128 | 82 | −200 | 275 | 531 |
| 8 von 8 | Festes Viertel | 1.066 | 75 | 44 | −101 | 268 | 542 |
| 8 von 8 | Einzelziel | 1.079 | 156 | 112 | −292 | 285 | 527 |
| 8 von 8 | Projektion | 1.010 | 151 | 176 | −553 | 271 | 500 |
| 8 von 8 | Ungekürzt | 960 | 247 | 322 | −1.041 | 287 | 447 |
| 8 von 8 | Halbiert | 1.035 | 103 | 103 | −309 | 270 | 515 |
| 4 von 8 | KD | 1.010 | 61 | 86 | −283 | 258 | 511 |
| 4 von 8 | Vollständige Zuordnung | 1.007 | 153 | 181 | −571 | 276 | 503 |
| 4 von 8 | Gegenseitige Zuordnung | 1.021 | 131 | 145 | −449 | 284 | 514 |
| 4 von 8 | Feste Hälfte | 1.042 | 72 | 65 | −188 | 272 | 526 |
| 4 von 8 | Festes Viertel | 1.037 | 37 | 35 | −103 | 267 | 534 |
| 4 von 8 | Einzelziel | 1.031 | 101 | 105 | −319 | 274 | 520 |
| 4 von 8 | Projektion | 984 | 134 | 185 | −606 | 268 | 483 |
| 4 von 8 | Ungekürzt | 843 | 215 | 407 | −1.413 | 248 | 411 |
| 4 von 8 | Halbiert | 1.017 | 92 | 110 | −348 | 266 | 505 |
| 0 von 8 | KD | 1.020 | 31 | 46 | −153 | 258 | 517 |
| 0 von 8 | Vollständige Zuordnung | 972 | 139 | 202 | −669 | 248 | 483 |
| 0 von 8 | Gegenseitige Zuordnung | 985 | 106 | 156 | −518 | 263 | 478 |
| 0 von 8 | Feste Hälfte | 1.027 | 36 | 44 | −140 | 259 | 518 |
| 0 von 8 | Festes Viertel | 1.030 | 20 | 25 | −80 | 259 | 523 |
| 0 von 8 | Einzelziel | 1.012 | 58 | 81 | −266 | 259 | 496 |
| 0 von 8 | Projektion | 968 | 86 | 153 | −526 | 260 | 467 |
| 0 von 8 | Ungekürzt | 819 | 184 | 400 | −1.416 | 227 | 382 |
| 0 von 8 | Halbiert | 1.004 | 53 | 84 | −283 | 258 | 492 |

Auf den festen Kontrollfragen lag die Projektion mit vollständig passender Quelle am Anfang vor dem Eigenkopf. 48 Reparaturen und 35 neue Fehler ergaben +13. Am Ende standen 65 Reparaturen 88 neuen Fehlern gegenüber, also −23. Bei zur Hälfte passender Quelle wechselte die Differenz von +10 auf −40, bei völlig fremder von +2 auf −56. Im getrennten Strom der neuen Aufgaben gewann die Projektion bei voller Passung in der ersten Lektion acht Treffer gegenüber lokal (74 zu 66). Über die übrigen elf Lektionen verlor sie 33.

**Welche Änderung macht den Unterschied?** Bei vollständiger Passung gewinnt die Korrektur für Streuung 50 Treffer gegenüber der ungekürzten Projektion. Beim direkten Vergleich derselben Antworten ist die korrigierte Variante 193-mal allein richtig und 143-mal allein falsch. Der Vergleich mit dem Einzelziel kehrt die Bilanz um. Die volle Projektion löst 101 Aufgaben, die das Einzelziel verfehlt, und verfehlt 170 Aufgaben, die das Einzelziel löst. Das belegt einen Nachteil der breit verteilten Beiträge in dieser Anordnung. Ob negative Beiträge, kleine Nebenbeiträge oder deren Zusammenwirken dafür verantwortlich sind, bleibt offen.

### Schulvergleich bei vollständig passenden Quellen

Jede Zelle zeigt **Trefferdifferenz / gewonnene zu verlorenen Schulen / Rest** gegenüber der genannten Referenz. Beide Empfänger einer Schule zählen gemeinsam. Der Rest ist die Summe nach Entfernen der zwei größten Schuldifferenzen, auch wenn diese negativ sind. Erforderlich sind eine positive Differenz, mehr Siege als Niederlagen und ein positiver Rest gegen jede Gewichtsreferenz und lokal. Bei rein fremdem Geber ist zusätzlich mindestens Gleichstand mit lokal erforderlich.

| Referenz | Projektion | Halbiert | Ungekürzt | Einzelziel |
|---|---:|---:|---:|---:|
| Eigenkopf | −25 / 3∶5 / −38 | 0 / 4∶4 / −8 | −75 / 0∶8 / −67 | +44 / 8∶0 / +23 |
| Gemeinsames Training | −200 / 0∶8 / −174 | −175 / 0∶8 / −144 | −250 / 0∶8 / −203 | −131 / 0∶8 / −106 |
| KD | −21 / 2∶5 / −40 | +4 / 4∶4 / −13 | −71 / 1∶7 / −66 | +48 / 6∶2 / +18 |
| Vollständige Zuordnung | −95 / 1∶7 / −92 | −70 / 1∶6 / −71 | −145 / 0∶8 / −124 | −26 / 2∶5 / −29 |
| Gegenseitige Zuordnung | −103 / 0∶7 / −101 | −78 / 0∶7 / −73 | −153 / 0∶8 / −128 | −34 / 0∶7 / −33 |
| Feste Hälfte | −71 / 1∶7 / −72 | −46 / 1∶7 / −46 | −121 / 0∶8 / −97 | −2 / 4∶3 / −10 |
| Festes Viertel | −56 / 2∶6 / −63 | −31 / 3∶5 / −33 | −106 / 0∶8 / −93 | +13 / 7∶1 / +3 |

Das Einzelziel übertrifft lokal, Viertel und KD nach allen drei Schulkriterien. Schon gegen die feste Hälfte fehlen insgesamt zwei Treffer, nach Entfernen der beiden günstigsten Schulen zehn. Bei völlig fremden Quellen verlieren die vier Varianten gegenüber lokal 67, 31, 216 und 23 Treffer in der Spaltenfolge der Tabelle. Bei vierfachem Schadenpreis bleibt der Eigenkopf in allen drei Lagen vor jedem Übertragungsweg.

## KQ.6 · Wie breit die Geberzeilen wirken

Die folgenden Zahlen beziehen sich auf `project`. Je Angebot gibt es 128 Zeilen pro Stand, also 1.664 Beobachtungen derselben Geber über 13 Stände. Aktiv bedeutet mindestens einen von null verschiedenen Koeffizienten nach Rundung. Das ist noch kein Beleg dafür, dass sich eine Antwort ändert oder eine Klasse von der Übertragung profitiert.

| Passung | Kein Ziel | Genau eines | Mehrere | Davon alle acht | Neu aktiv | Inaktiv geworden | Breite bei fortbestehender Aktivität geändert |
|---|---:|---:|---:|---:|---:|---:|---:|
| 8 von 8 | 280 | 0 | 1.384 | 1.383 | 105 | 60 | 1 |
| 4 von 8 | 477 | 0 | 1.187 | 1.185 | 119 | 81 | 2 |
| 0 von 8 | 647 | 0 | 1.017 | 1.015 | 149 | 118 | 2 |

Alle übrigen aktiven Fälle betreffen sieben Klassen. Bei vollständiger Passung hat das Einzelziel ebenfalls 1.384 aktive Zeilenbeobachtungen, jede mit genau einer Zielklasse. Die ungekürzte Projektion belegt in allen drei Lagen sämtliche acht Zielklassen jeder Zeile.

| Bereits aufgelöste Lektionen | Aktiv bei 8 von 8 | Aktiv bei 4 von 8 | Aktiv bei 0 von 8 |
|---:|---:|---:|---:|
| 0 | 76 | 74 | 64 |
| 1 | 92 | 71 | 59 |
| 2 | 94 | 78 | 61 |
| 3 | 100 | 76 | 63 |
| 4 | 103 | 86 | 76 |
| 5 | 102 | 83 | 77 |
| 6 | 108 | 90 | 76 |
| 7 | 114 | 97 | 82 |
| 8 | 118 | 105 | 90 |
| 9 | 118 | 104 | 92 |
| 10 | 119 | 104 | 89 |
| 11 | 119 | 107 | 93 |
| 12 | 121 | 112 | 95 |

**Die Breite allein zeigt keinen Klassenwechsel.** Das KQ-Archiv enthält die Zahl der ungleich null gewichteten Klassen je kanonischer Geberzeile. Es enthält keine Liste der betreffenden Klassen oder der Vorzeichen. Bei gleichem Umfang kann sich die Zusammensetzung ändern, bei unveränderter Zusammensetzung das Vorzeichen. Die letzte Spalte der Aktivitätstabelle zählt ausschließlich Änderungen der Anzahl zwischen benachbarten aktiven Ständen. Die genaue Zuordnung und Vorzeichenwechsel werden in [KR.8](PT11KR_PLAN.md) gesondert nachgerechnet. Dieser Teil von KQ.6 ist mit dem KQ-Archiv allein offen.

## KQ.7 · Entzug und unabhängige Nachrechnung

Der [Messlauf](../scripts/project11kq.py) prüft bei jedem der 208 Empfängerstände den Entzug gegen die reine lokale Regression. Ohne Geber ist die Beitragsmatrix leer und der Kopf gleich dem Eigenstand. Über 624 Angebote entstehen 3.744 Köpfe aus vier Varianten und zwei Zuordnungskontrollen. Die [isolierte JO-Anwendung](../scripts/intent11jo.py) prüft für jeden Kopf die Ausgabe zu 80 Kontrollfragen. Das sind 299.520 technische Vergleiche, davon nur der erste und letzte Stand für die Kontrollbilanz. Keine der Kontrollfragen dient zum Lernen.

Die [unabhängige Nachrechnung](evidence/pt11/lease11kk/verify_kq.py) rekonstruiert aus den KK-Matrizen zunächst [KL](evidence/pt11/lease11kk/kl.json), dann die Projektionen mit ganzzahligen Kontrast- und Streuungssummen. Sie rundet die Koeffizienten durch exakte Vergleiche quadrierter Ganzzahlen. Der Abgleich umfasst die Kopfkennungen, Klassenantworten und Anzahlen der Zielklassen. Eine weitere lokale Gegenrechnung aus den beiden Antwortarchiven bestätigte die 33 Verfahrenszeilen, die drei Aktivitätsfolgen und alle Übergangszahlen aus `report_kq.py`. Dazu wurden die Antworten nach Schule und Empfängerseite gepaart und die richtigen, reparierten und beschädigten Antworten anhand der festen Klassengruppen neu gezählt.

**Grenzfall.** In einem synthetischen Test erhielten drei Klassen jeweils dieselben fünf Antworten mit der Summe 32.768. Bei der Mittelung in Gleitkommazahlen entstand ein winziger scheinbarer Kontrast. Die ungekürzte Variante verstärkte ihn auf dreimal −18.919 statt null. Vor der Normierung werden nun die ganzzahligen Summen zentriert. Die [elf Tests](../tests/test_projection11kq.py) bestanden lokal unter Python 3.12 mit Optimierung und Warnungen als Fehler in 0,273 Sekunden. Sie umfassen diesen Fall, eine handgerechnete Zeile mit +23.170 und −23.170, ungleiche Zeilenzahlen, Kopien, Umordnung, Gleichstände, Rauschen, Auslöschung und Entzug.

## KQ.8 · Aufwand und Entscheidung

Im Versuch entstehen pro Angebot und Lernstand acht Skalarprodukte je lokalem Beispiel, jeweils über 2.048 Merkmale. Bei 16 Empfängern, drei Angeboten und 2 bis 26 Beispielen je Klasse in Zweierschritten sind das 559.104 zusätzliche Skalarprodukte. Die vier Projektionsvarianten teilen sich diese Werte. Regression, Zuordnungskontrollen und Aufbau der Einsatzköpfe kommen hinzu. Bei einer Anfrage an einen fertigen Kopf genügt anschließend eine Klassenentscheidung ohne zweite Prüfvorhersage.

Im verlinkten CI-Lauf dauerte der gesamte KQ-Versuch mit allen Varianten und isolierter Ausgabeprüfung 10,273 Sekunden. Die unabhängige Nachrechnung einschließlich KL dauerte 12,537 Sekunden. Daraus lässt sich keine gemessene Zeitersparnis pro Anfrage ableiten.

Die gegenseitige Zuordnung gewinnt bei vollständiger Passung 78 Treffer gegenüber lokal und verliert bei rein fremden Gebern 50. [KR](PT11KR_PLAN.md) prüft deshalb, ob sich die Wahl aus früheren Ergebnissen treffen lässt, ohne die tatsächliche Passung zu kennen. Auch ein positiver Folgebefund auf diesen Schulen erfordert neue unabhängige Daten. Die aktive Population bleibt unverändert.

### Nachbau

Der erste Befehl erzeugt die Archivtabellen. Für den zweiten muss das Verzeichnis `POOLS` die geprüften KK-Dateien `kk.json`, `pools.npz` und die zugehörige `kl.json` enthalten. Die [Prüffolge](../.github/workflows/pt11kk-check.yml) dokumentiert den Neuaufbau aus den Originalen.

```bash
D=docs/evidence/pt11/lease11kk
python -I -S -B "$D/report_kq.py"
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -I -B -W error "$D/verify_kq.py" "$D/kq.json" "$POOLS"
PYTHONPATH=src:scripts:tests python -OB -W error -m unittest -v test_projection11kq
```
