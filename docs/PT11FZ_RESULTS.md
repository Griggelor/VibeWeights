# PT11FZ · Wann helfen zwei fremde Wortgewichte?

[Vorabplan](PT11FZ_PLAN.md) · [Kopf](../src/vibeweights/partial11fz.py) · [Versuch](../scripts/partial11fz.py) · [Tests](../tests/test_partial11fz.py) · [Gegenprobe](../tests/test_guard11fz.py) · [Bericht](evidence/pt11/demand11fr/partial11fz.json) · [Nachrechnung](evidence/pt11/demand11fr/verify_fz.py)

**Das Ziel gelingt nur bei gleicher Nachfrage.** Dort gewinnt die selektive Aufnahme 66 spätere Treffer gegenüber dem lokalen Wortkopf und 17 gegenüber der eigenen Tabelle. Bei zwei oder vier abweichenden Tätigkeiten verliert sie 10 bzw. 12 gegenüber dem eigenen Kopf. Geringes lokales Gewicht belegt keine fremde Zuständigkeit. Keine Aktivierung.

| Bedarf der Empfängerseite | Lokal | Tabelle | Zufällige zwei | Vertauschte zwei | Alle vier | Selektive zwei |
|---|---:|---:|---:|---:|---:|---:|
| Wie beim Spender | 408 | 457 | 460 | 379 | 487 | 474 |
| Zwei abweichend | 426 | 454 | 410 | 438 | 422 | 416 |
| Vier abweichend | 374 | 393 | 325 | 374 | 329 | 362 |

Je Zelle 16 gepaarte Starts mit insgesamt 1.280 späteren Anwendungen. Alle Werte sind richtige Zusagen, keine falschen. Bei gleicher Nachfrage gewinnt die selektive Wahl gegen lokal neun Starts ohne Niederlage, gegen die Tabelle sieben bei drei Niederlagen, gegen Zufall vier bei zwei Niederlagen. Die restlichen Starts enden gleich. Unter vollständigem Konflikt gewinnt sie gegen lokal zweimal und verliert achtmal. In den drei Welten ändert die Übernahme 44, 52 bzw. 60 von 256 Fragen. Die Anwendungen einer Frage sind voneinander abhängig.

## Ablauf und Grenzen

Das übergeordnete Ziel des Projektinitiators ist die Übernahme abnehmbarer Kompetenzen. ChatGPT hat die Versuchsbedingungen und die Auswahlregel entworfen. Die Köpfe lernen nur aus den Folgen real ausgeführter [FT](PT11FT_RESULTS.md)-Entscheidungen in synthetischen Welten. Die Grammatik, zulässigen Fragen, Rollen und Zuverlässigkeit der Stimmen sind gegeben. Der Empfänger bestellt die zwei Tätigkeitswörter mit dem kleinsten Betrag im eigenen Wortkopf. Die Quelle gibt nur deren Gewichte heraus. Übernommen werden rohe, additive Ertragssummen. Der Spender erhält viermal so viel Unterricht wie der Empfänger. Die Größenordnung dieser Beiträge ist damit nicht kalibriert.

- Pro Start 64 Lehrkontakte des Spenders. Pro Empfängerwelt 16 eigene Lehrkontakte, keine Wiederholung von Spenderunterricht. Je Arm 32 Prüfkontakte. Im Unterricht stehen „wartung“ und „betrieb“ mit „heute“, „diagnose“ und „einsatz“ mit „morgen“. Im Test wechseln Zeitangabe, Wortfolge und Gegenstände. Die Tabelle verwendet bei unbekanntem Paar den besseren mittleren Ertrag zur Tätigkeit, einschließlich der FT-Regel für unbeobachtete Fragen.
- Die Auswahl erhält weder fremde Gewichte zur Vorschau noch Prüfantworten. Die Vertauschung tauscht die beiden gelieferten Werte. Über alle 48 Empfänger verbraucht die Auswahl 2.201 Byte, die Vertauschung ebenso, die Zufallsauswahl 2.178 und alle vier Wörter 3.633 Byte. Gleiche Anzahl Einträge kann wegen variabler Textlängen verschiedene Bytepreise ergeben. Externe Hostbelege und vorhandene FH-Basis sind nicht enthalten.
- Zwei isolierte Prozesse prüfen die Wahl aus materialisierten Gewichten. Einer sieht nur die selektiven Köpfe und Hinweise. Der andere rechnet alle Vergleichsarme. Der Host wendet die Fragen danach über FT an. Die weitere Quelle B erhält separat 16 Kontakte pro Start. Nach Hinzufügen von B mit überlappenden Wörtern, Speichern und Rücklesen entfernt der Host A. In allen 48 Fällen bleiben der lokale Stand und der vollständige Beitrag B exakt erhalten. Die Antworten der fünf FH-Kontrollen pro Rollenbelegung bleiben unverändert.
- Der vertrauenswürdige Host vergibt stabile Quellrevisionen A und B je Werkstatt. Seine Bestätigung bindet das Paket an Quellrevision und vollständigen Empfängerstand einschließlich Empfängerkennung. Dieselbe Revision bleibt nach Entzug gesperrt. Identische Werte aus einer separat bestätigten Quelle sind zulässig. Die Software kann falsche Herkunftsbehauptungen des Hosts oder das gemeinsame Zurücksetzen des Empfängers und seiner externen Bestätigung nicht erkennen.

## Nachweis

Eine unabhängige Gegenprobe änderte über eine verschachtelte Liste das wirksame Gewicht von +1 auf −104 trotz eingefrorenem Empfänger. Jetzt müssen alle Einträge unveränderlich sein. Ein zunächst nur über die Paketbytes geprüfter Beleg ließ sich unter einer neuen ID wiederverwenden. Nach Bindung an Quelle und Empfänger lehnt der Empfänger auch diesen Beleg ab. Der Bericht wurde mit der erweiterten Speicherform neu gerechnet. Die Treffer blieben gleich. Neun Tests bestanden in 1,843 s ohne Warnungen, Auslassungen oder Abbruch.

```sh
export PYTHONPATH=src:scripts:tests OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export OPENBLAS_CORETYPE=Haswell NPY_DISABLE_CPU_FEATURES=AVX512F
python -B -W error -m unittest discover -s tests -p 'test_*11fz.py'
python -B -W error scripts/partial11fz.py | cmp docs/evidence/pt11/demand11fr/partial11fz.json -
python -I -B -W error docs/evidence/pt11/demand11fr/verify_fz.py
```

Der Standardbibliotheksprüfer rekonstruiert mit und ohne `-O` die 4.608 Entscheidungen, Kosten, Größen, Folgen und den Digest der Neustartwahl. Die Anwendung selbst wird durch den Versuch und die Tests geprüft. [GA](PT11GA_PLAN.md) prüft nun, ob zusätzliche unabhängige Empfängerfolgen die Richtung eines fremden Beitrags hinreichend absichern. Kern und aktive Population bleiben unverändert.
