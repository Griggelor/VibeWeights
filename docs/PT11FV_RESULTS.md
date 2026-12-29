# PT11FV · Wie belastbar sind Hinweise zur Ankerprüfung?

[Vorabplan mit Preisergänzung](PT11FV_PLAN.md) · [Regel](../src/vibeweights/transfer11fv.py) · [Unterricht](../scripts/transfer11fv.py) · [Tests](../tests/test_transfer11fv.py) · [Daten](evidence/pt11/demand11fr/transfer11fv.json) · [Prüfer](evidence/pt11/demand11fr/verify_fv.py)

**Das Ziel des verlustfreien Transfers ist verfehlt.** FV löst bei elf Kontakten 14 Szenen mehr als lokal. 61 zusätzliche Treffer stehen 47 verlorenen gegenüber. Die zwölf schädlichen Anker werden nur mit der besonders günstigen künstlichen Geometrie zuverlässig erkannt. Unter absichtlicher Störung bleibt jeder davon aktiv. Eine einfachere Prüfung aller mehrfach angebotenen schwach belegten Anker mit Teilhinweisen ist dann deutlich sicherer und günstiger. Kein nativer Auftrag, keine Aktivierung.

## Was verändert sich?

Für das Projektziel kumulativer Fähigkeiten hat ChatGPT eine Regel und einen Störversuch auf 24 weiteren synthetischen FU-Gruppen entworfen. Der unveränderte EL-Rat lernt nur aus den Startbelegen und den tatsächlich bezahlten Antworten. Der Klassenschwerpunkt ist hier das am häufigsten belegte Ankerwort je Klasse. Die Regel zieht den Vergleich zu diesem Wort vor der fünften Frage heran. Unter 0,75 Kosinusähnlichkeit erhält ein mehrfach angebotenes, teilweise gestütztes Startwort eine bezahlte Überprüfung. Eine Teilpriorität entsteht nur für einen FD-Kandidaten mit mindestens 0,8 Ähnlichkeit und 0,4 Vorsprung. Es gibt keine automatische Klassenänderung durch einen Vektor.

In FU sind gültige Anker perfekte Klassenprototypen. Die ursprüngliche Ansicht ist damit ein günstiger Grenzfall. Für die Störung erhält ein gültiger schwächer belegter Anker je Gruppe eine fremde Richtung und ein vorhandener mehrdeutiger Anker die Richtung seiner vermeintlichen Klasse. Diese absichtliche Fehlinformation betrifft die Prüfung und bei den FO-Kontrollen auch die Geometrie der Teil- und Vollwerte. Wortmaterial, Antworten und Prüfung sind unverändert. Die beiden Ansichten sind gepaart.

**Abbruch und Nachtrag.** Beim ersten Unterricht brach die Preisprüfung vor Auswertung der Modelle ab. In Gruppe 113785 unter Störung waren bei FO mit Vollwerten schon nach elf Kontakten alle Angebote zugeordnet. Die anderen Wege erreichten zwölf. Die [Ergänzung](PT11FV_PLAN.md) wurde in 6fa952d3 vor der ersten Prüfung festgelegt. Hauptvergleich sind elf feste Kontakte für jede Gruppe. Die ursprünglich geplanten beiden Grenzen bleiben als preisgleicher Vorabnachweis offen.

## Hauptvergleich mit elf Kontakten

Je Arm und Ansicht stehen 264 Kontakte mit 2.442 gesendeten und 792 empfangenen Bit zur Verfügung. 216 alte Treffer bleiben bei allen Wegen erhalten. 864 neue Themenaufgaben und 360 offene Aufgaben. Paare stehen für ursprüngliche / gestörte Ansicht. EK-Kosten zählen fehlende Themen einfach, falsche fünffach und falsche Zusagen vierfach.

| Verfahren | Treffer | Falsches Thema | Fehlzusagen | EK-Kosten | Geprüfte Anker | Gelesene Zeilen |
|---|---:|---:|---:|---:|---:|---:|
| Lokal | 268 / 268 | 21 / 21 | 24 / 24 | 776 / 776 | 0 / 0 | 0 |
| FO | 254 / 254 | 7 / 7 | 8 / 8 | 670 / 670 | 18 / 18 | 0 |
| FO und Teilwerte | 261 / 248 | 8 / 9 | 8 / 10 | 667 / 692 | 18 / 17 | 344 |
| FO und Vollwerte | 270 / 277 | 7 / 7 | 8 / 8 | 654 / 647 | 18 / 18 | 2.367 |
| Alle Kandidaten prüfen | 229 / 229 | 0 / 0 | 0 / 0 | 635 / 635 | 38 / 38 | 0 |
| FV ohne Bonus | 256 / 255 | 0 / 21 | 0 / 24 | 608 / 789 | 12 / 11 | 104 |
| Alle Kandidaten und Bonus | 260 / 260 | 0 / 0 | 0 / 0 | 604 / 604 | 38 / 38 | 275 |
| FV mit vertauschtem Bonus | 265 / 258 | 0 / 19 | 0 / 24 | 599 / 778 | 12 / 11 | 316 |
| **FV** | **282 / 288** | **0 / 20** | **0 / 24** | **582 / 752** | **12 / 11** | **316** |

Auf 14 von 24 Gruppen verliert FV mindestens eine lokal richtige neue Antwort, in beiden Ansichten. Netto liegen in der ursprünglichen Ansicht zehn Gruppen vorn und fünf zurück. Neun bleiben gleich. Ohne die beiden stärksten Gruppen bleiben vier Treffer Vorsprung. Unter Störung stehen 64 Gewinne 44 Verlusten gegenüber. Alle elf bezahlten Prüfungen betreffen dann gültige Wörter. Selbst die höhere Trefferzahl verdeckt 44 falsche Entscheidungen. „Alle Kandidaten und Bonus“ verliert ebenfalls 65 bisherige Treffer und gewinnt 57. Keine der Regeln erfüllt das Erhaltungsziel.

**Ressourcen und Gegenprobe.** FV reserviert 350 Zeilen, liest 316 (20.224 Nutzbytes) und verwendet in 22 Gruppen mindestens einen Bonus. Die Vertauschung liest genau die gleichen Zeilen und verändert in 17 Gruppen die Zuweisung. Bei den übrigen Kontrollen sind nur die Lehrkosten gleich, die Vektorzugriffe ausdrücklich verschieden. Eine Kontrolle zählt die tatsächlichen Wortzugriffe und eine zweite die Lehreraufrufe der vier gemeinsamen Antworten und jeder einzelnen Folge. Vor jedem Arm wird eine neue Sitzung erzeugt. Nach dem Unterricht gehen allein gespeicherte EL-Modelle, Prüfsummen und Prüfaufgaben an den separaten Prüfprozess. Die Angaben pro Weg zählen keine Laufzeit und keine gemeinsam genutzten Caches. Im Vergleichslauf werden auch alle Alternativen und Zusatzdiagnosen berechnet.

## Zusätzliche Diagnose bei gemeinsam erreichter Länge

Für jede Grenze wurde zunächst der kürzeste tatsächlich erreichte Verlauf über alle Wege und beide Ansichten je Gruppe ermittelt. Ein zweiter Unterricht mit diesen Längen musste dieselben bezahlten Fragen bis zur Grenze und identische Ausgaben je Gruppe zeigen. Nur bei 113785 verändert sich die Obergrenze auf elf. Unter Störung erreicht FO mit Vollwerten von selbst nur elf Kontakte, alle anderen Verläufe der Gruppe hätten zwölf genutzt. Die längeren Verläufe und ihre Ergebnisse stehen unter `exceptions`. Sie kosten 108 + 36 statt 99 + 33 Bit. Die Kenntnis auch ungewählter Alternativen verhindert eine Deutung dieser Zusatzdiagnose als Vorabwahl.

| Gemeinsame Länge | Lokal | FO und Teil | FO und Voll | Alle Kandidaten und Bonus | FV | Verlorene lokale Treffer FV |
|---|---:|---:|---:|---:|---:|---:|
| Bis 144 Bit | 295 / 295 | 275 / 268 | 286 / 299 | 279 / 279 | 303 / 306 | 60 / 55 |
| Bis zwölf Kontakte | 305 / 305 | 282 / 278 | 295 / 304 | 284 / 284 | 311 / 316 | 62 / 58 |

**Nächster Versuch.** Zuerst eine Budgetreserve für die Wiedergewinnung verdrängter lokaler Fragen prüfen. Den Nutzen an einzelnen erhaltenen Antworten messen und nicht allein an der Summe. Die perfekte Ausrichtung der Anker in FU erlaubt keinen Rückschluss auf fremde Gewichte.

## Nachbau

Mit den [Umgebungsvariablen der Vorgängerrunde](COURSE11FK.md). Der erste abgebrochene Lauf dauerte 10,182 s. Der diagnostische Neuansatz lief mit PYTHONHASHSEED 905 und 906 bytegleich. Die erste Auswertung der komprimierten Datei traf auf verschachtelte Verweise gleicher Preisgrenzen. Die endgültige Ausgabe verweist direkt auf die identische Zeile. Mit 907 und 908 zwei parallele vollständige Läufe in 25,976 und 27,475 s, 61.585 Byte, SHA-256 `c431286d9cfc53cbd0299726cbfdb7acb2351b38a5c4c8cfdce4f27a3656100a`. Die FU-Nachrechnung nach Einführen der optionalen Kontaktgrenze blieb bytegleich. Die 20 Tests bestanden in 7,184 s ohne Fehler, Warnungen oder Auslassungen. Die Gegenrechnung erkennt 18 Eingriffe nach dem Einlesen. Der semantische Wiederaufbau der Fragefolgen benötigt den Hauptlauf.

```bash
python -B -W error scripts/transfer11fv.py > fv.json
cmp fv.json docs/evidence/pt11/demand11fr/transfer11fv.json
python -O -B -W error docs/evidence/pt11/demand11fr/verify_fv.py
python -B -W error -m unittest test_transfer11fu test_transfer11fv test_anchor11fo test_value11fn
```

## Unabhängige Gegenprobe nach dem Hauptlauf

Bei 113776 sollte FV das Wort `iwrgfm` vor der Freigabe prüfen. Ein einzelner in den Arbeitsspeicher eingespeister NaN- oder Unendlichkeitswert löschte diese Prüfung stillschweigend aus dem Plan. Eine ungültige Strategiebezeichnung wählte die Wiederholungsregel und eine unbekannte Budgetbezeichnung erlaubte zwölf Kontakte. Bei der FU-Umwandlung konnten Nachkommastellen abgeschnitten werden. Diese Fälle betreffen die direkten Schnittstellen. Die generierten Daten enthalten ausschließlich ganzzahlige Zeilen, die JSON-Ausgabe erlaubt keine nicht endlichen Zahlen.

[Die Gegenprobe](../tests/test_guard11fv.py) lieferte vor der Änderung elf fehlgeschlagene und drei mit Fehler abgebrochene Teilprüfungen. FU und FV prüfen jede angeforderte Zeile vor der Verwendung auf 32 ganze Werte im vorzeichenbehafteten 16-Bit-Bereich. FV weist außerdem ungültige Normen, Strategien und Präfixlängen ab. Der gemeinsame Unterricht verweigert unbekannte Preisgrenzen und ungültige Kontaktlimits.

Für lokal, FO mit Teilwerten, FV und dessen Vertauschung genügten im Wiederholungstest die vier bereits bezahlten Antworten und jeweils die sieben tatsächlich gewählten Folgeantworten. Alle weiteren Lehrerantworten wurden entfernt, ebenso alle Vektoren außerhalb des erlaubten Teilbestands, lokal sämtliche Vektoren. Die Pfade, Modellprüfsummen und Preise von 99 + 33 Bit blieben identisch. Die unabhängig aus Startwörtern und bezahlten Antworten abgeleiteten Zuordnungen stimmen mit denen im gespeicherten Rat überein. Im regulären Vergleichslauf stehen dem Unterrichtsprozess die vollständigen synthetischen Tabellen für alle Kontrollarme zur Verfügung. Selektiv sind die Zugriffe im Speicher je Arm. Die 64 Bytes pro Zeile bezeichnen die Nutzmenge bei 16-Bit-Kodierung. Sie messen weder die Größe der Python-Listen und des JSON-Transports noch physische Zugriffe auf fremde Gewichte.

Nach der Änderung ergaben die vollständigen Nachläufe mit PYTHONHASHSEED 715 (FU, 16,231 s) und 716 (FV, 32,039 s) per `cmp` bytegleich die oben und in [FU](PT11FU_RESULTS.md) archivierten Ergebnisse. Die Laufzeiten unter gleichzeitiger Last sind kein Leistungsvergleich. Mit `python -B -W error -m unittest -q test_guard11fv test_transfer11fu test_transfer11fv test_anchor11fo test_value11fn` bestanden alle 23 Tests in 6,100 s ohne Warnungen oder Auslassungen.
