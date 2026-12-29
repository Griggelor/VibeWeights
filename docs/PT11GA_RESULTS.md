# PT11GA · Kann lokales Feedback schädliche Übernahme verhindern?

[Vorabplan](PT11GA_PLAN.md) · [Filter](../src/vibeweights/filter11ga.py) · [Versuch](../scripts/filter11ga.py) · [Tests](../tests/test_filter11ga.py) · [Bericht](evidence/pt11/demand11fr/filter11ga.json) · [Nachrechnung](evidence/pt11/demand11fr/verify_ga.py)

**Das Ziel wird in keiner der drei Welten erreicht.** Bei vollständig entgegengesetztem Bedarf vermeidet der Filter die 39 Punkte Verlust der ungefilterten [FZ](PT11FZ_RESULTS.md)-Aufnahme. Er wählt dann auf allen 384 Prüfvorgängen dieselbe Frage wie der weitergelernte lokale Kopf. Die einfache Richtungskontrolle erzielt sechs Treffer mehr, die lokale Tabelle 69 mehr. Keine Aktivierung.

| Bedarf | Lokal vorher | Lokal danach | Tabelle | FZ ungefiltert | Einfache Richtung | Zwei Stimmen |
|---|---:|---:|---:|---:|---:|---:|
| Wie beim Spender | 638 | 648 | 740 | 672 | 670 | 667 |
| Halb entgegengesetzt | 646 | 621 | 752 | 626 | 637 | 637 |
| Ganz entgegengesetzt | 634 | 658 | 727 | 619 | 664 | 658 |

Die Tabelle zeigt richtige spätere Zusagen aus je 1.920 Anwendungen. Keine falschen Zusagen. Je 24 gepaarte Starts. Die gleichen Starts erscheinen in allen drei Welten. Die vorherige lokale Wahl ist eine Diagnose. Ihre Gewichte stammen nur aus dem ersten Drittel des Empfängerunterrichts.

## Was ändert sich tatsächlich?

- **Passende Nachfrage.** Gegenüber dem fertig weitergelernten lokalen Kopf 36 neu gewonnene und 17 verlorene richtige Zusagen. 16 von 384 Fragen ändern sich. Vier Starts gewinnen, 20 bleiben gleich. Gegen die einfache Richtungskontrolle verliert der Filter einen Start und gewinnt keinen. Die Tabelle liegt 73 Punkte vorn.
- **Halber Konflikt.** 21 neu gewonnene und fünf verlorene richtige Zusagen aus acht geänderten Fragen. Zwei Starts gewinnen gegen lokal, 22 bleiben gleich. Gleichstand mit der einfachen Richtungskontrolle bei allen 24 Starts. Die Tabelle liegt 115 Punkte vorn.
- **Voller Konflikt.** Weder neue noch verlorene Treffer gegenüber lokal. Gegen FZ gewinnt der Filter elf Starts und verliert drei. Die einfache Kontrolle gewinnt einmal gegen den Filter und liegt sonst gleichauf.
- **Eigenes Weiterlernen.** Der reine lokale Wortkopf gewinnt durch die zwei Zusatzblöcke 185, 187 bzw. 196 richtige Anwendungen und verliert 175, 212 bzw. 172. Ein höherer Gesamtertrag kann also erhebliche Verluste verdecken. Eine Übernahme ist nur für die darüber hinausgehende Änderung verantwortlich.

## Was entscheidet der Empfänger?

Das Projektziel ist die Übernahme fremder Kompetenz bei Erhalt eigener Fähigkeiten. ChatGPT hat den Filter und die Schulungsumgebung entworfen. Die FT-Köpfe lernen ihre Wortgewichte aus dem Erfolg bezahlter Fragen. Vor dem Zusatzunterricht bestellt der Empfänger wie in FZ die zwei Tätigkeitswörter mit dem kleinsten absoluten lokalen Gewicht. Der Spender erhält 64 Lehrkontakte je Start. Der Empfänger investiert pro Welt 16 Kontakte vor und 32 nach Bestellung. Alle Vergleichsarme sehen dieselbe Sendung. Lokaler Kopf und Tabelle nutzen sie nicht. Die Nutzlast beträgt je Arm insgesamt 1.095, 1.100 bzw. 1.107 Byte je Welt. Pro Start und Welt fallen in jedem Arm zusätzlich 32 Prüfkontakte an.

Jeder der beiden neuen Blöcke liefert für jedes Tätigkeitswort zwei beobachtete Erträge aus zufällig gewählten Fragen. Eine Stimme entsteht nur, wenn beide Fragen in diesem Block vorkommen und die mittleren Erträge verschieden sind. Die einfache Regel fasst beide Blöcke vor dieser Prüfung zusammen. Der Filter wertet beide einzeln aus. Zwei passende Stimmen erlauben den vollen Beitrag. Eine passende ohne Gegenstimme halbiert ihn mit Rundung zur Null. Ansonsten bleibt er wirkungslos.

| Bedarf | Voll übernommen | Halbiert und wirksam im Gewicht | Halbiert auf null | Zurückgestellt |
|---|---:|---:|---:|---:|
| Wie beim Spender | 2 | 13 | 3 | 30 |
| Halb entgegengesetzt | 4 | 9 | 2 | 33 |
| Ganz entgegengesetzt | 0 | 4 | 1 | 43 |

Die Bezeichnung „wirksam im Gewicht“ bedeutet eine Änderung der Zahl. Selbst vier geänderte Gewichte im letzten Fall ändern keine Frage. Der Befund gilt für zwei Beobachtungen pro Wort und Block, vier Tätigkeiten, wiederverwendete Sprache und simulierte Stimmen. Ob ein Filter bei größerer lokaler Datenbasis mehr leistet, ist offen. Die starke Tabelle ist für den nächsten Vergleich beizubehalten.

## Reproduktion

Der Anwendungskopf wird vor der Prüfung materialisiert und in einem isolierten Prozess ohne Spender oder Unterrichtsbelege angewandt. Ein zweiter Lauf sieht allein die gefilterten Köpfe. Separat werden weitere acht lokale Fälle mit 16 Kontakten pro Empfängerwelt gelernt. Nach Speicherung, Wiederherstellung und Entzug des fremden Beitrags stimmen alle 72 verbleibenden Köpfe mit dem direkten Lernen aus den vier eigenen Blöcken überein. Die spätere Aufnahme beeinflusst die Prüfwahl nicht. Die FH-Kontrollen bleiben erhalten. Keine Änderung der Population oder des Weltbildkerns.

Der erste Kurzlauf endete vor der Prüfung, weil der FZ-Generator die zusätzliche Phase nicht kannte. GA erzeugt die disjunkten Lernblöcke jetzt selbst. Ein unabhängiger Vergleich prüfte 7.776 Kombinationen der Stimmen und Halbierung. Der Standardbibliotheksprüfer benötigt [verify_fz.py](evidence/pt11/demand11fr/verify_fz.py) im selben Verzeichnis. Er rekonstruiert mit und ohne `-O` 6.912 Entscheidungen und vergleicht die Mengen der richtigen Anwendungen einschließlich der Verluste. Die Ergebnisdateien für GA und FZ waren bei geändertem Hash-Start bytegleich. 19 FT/FZ/GA-Tests bestanden in 3,226 s ohne Warnungen, Auslassungen oder Abbruch.

```sh
export PYTHONPATH=src:scripts:tests OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export OPENBLAS_CORETYPE=Haswell NPY_DISABLE_CPU_FEATURES=AVX512F
python -B -W error -m unittest test_partial11fz test_guard11fz test_filter11ga test_meaning11ft
PYTHONHASHSEED=122 python -B -W error scripts/filter11ga.py | cmp docs/evidence/pt11/demand11fr/filter11ga.json -
python -I -B -W error docs/evidence/pt11/demand11fr/verify_ga.py
```
