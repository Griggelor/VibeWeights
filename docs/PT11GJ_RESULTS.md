# PT11GJ · Wann lohnt sich eine Spezialisierung?

[Vorabplan](PT11GJ_PLAN.md) · [Operator](../src/vibeweights/branches11gj.py) · [Versuch](../scripts/branches11gj.py) · [Tests](../tests/test_branches11gj.py) · [Rohdaten](evidence/pt11/social11gf/branches11gj.json) · [Nachrechnung](evidence/pt11/social11gf/verify_gj.py)

**Der Wechsel gelingt teilweise.** Ändern sich zwei der vier Aufgaben im zweiten Kontext vorübergehend, gewinnt die lokale Wahl nach Gruppennutzen 212 vollständige Aufträge gegenüber ständiger Vereinigung. Sie liegt 13 hinter der Wahl nach Einzeltreffern. Bei stabilen Aufgaben kostet die Anpassung 38 Erfolge gegenüber ständiger Vereinigung. Das Ziel ist in beiden Welten verfehlt.

| Gelöste Aufträge | Stabile Regeln | Vorübergehender Wechsel |
|---|---:|---:|
| Lokal vereint | 6.684 | 6.098 |
| Lokal getrennt | 5.818 | 5.818 |
| Alle Linien vereint | 8.083 | 7.623 |
| Alle Linien getrennt | 7.513 | 7.522 |
| Gleich viele zufällige Teilungen | 7.983 | 7.598 |
| Teilung nach eigenen Treffern | 7.943 | 7.848 |
| Teilung nach gemeinsamem Nutzen | 8.045 | 7.835 |

Je Welt 96 Starts, drei Perioden, 13.824 Aufträge mit je zwei gleichzeitig nötigen Teilentscheidungen. Der stabile und der veränderliche Verlauf verwenden dieselben Zufallsziehungen und dieselbe erste Periode.

- In der stabilen Welt 221 neu gelöste und 259 verlorene Aufträge gegenüber ständiger Vereinigung. 26 Startsiege und 45 Niederlagen über je drei Perioden. Gegenüber ständiger Trennung liegt die Wahl 532 Aufträge vorn.
- In der Wechselwelt 491 neu gelöste und 279 verlorene Aufträge, 65 Startsiege und 22 Niederlagen gegenüber ständiger Vereinigung. Der Unterschied beträgt zuerst −7, während des Wechsels +233 und nach Rückkehr −14. Gegenüber der Entscheidung nach Einzeltreffern reichen 44 Siege und 43 Niederlagen bei einer Spannweite von −8 bis +9 nicht für den Gesamtsieg.

## Wie entstehen die Varianten?

Das Ziel offener Entwicklung stammt vom Projektinitiator. Der Versuch prüft einen von ChatGPT und den Agenten gewählten numerischen Operator innerhalb der [offenen Geburtsarchitektur](OPEN_EVOLUTIONARY_BIRTH_AND_SOCIAL_MATURATION.md). Weder die Zahl der Kontexte noch die Schwerpunkte oder diese Lernregel sind generelle Vorgaben für eine Population.

Vier Linien lernen in jeder Periode je 32 Beispiele pro Tätigkeit. Für zwei Tätigkeiten gilt die Regel des Empfängers, für die beiden anderen eine eigene zufällige Regel. Jede Linie bildet zwei identifizierbare Nachkommen mit je 16 Beobachtungen pro Tätigkeit und einem sichtbaren Kontext. Addiert man die beiden gelernten Gewichte, erhält man exakt den Kopf aus gemeinsamem Unterricht. Die beiden Nachkommen bleiben im gespeicherten Stand rekonstruierbar, auch wenn gerade die vereinte Fassung antwortet. Die Ausrichtung wie in [GH](PT11GH_RESULTS.md) verwendet je drei eigene Beobachtungen pro Tätigkeit und Kontext. Alle Formen haben dasselbe Lehrbudget je Periode von 512 fremden und 24 eigenen Entscheidungen sowie 48 weiteren eigenen Erprobungsentscheidungen.

Zuerst beantwortet die bisherige Gruppe 24 bezahlte Zweieraufträge. Die ausgegebenen Antworten werden an den Stand und die konkreten Eingaben gebunden. Aus der anschließenden binären Rückmeldung für beide Teile kann der Empfänger die Wirkung einer einzelnen geänderten Beteiligung berechnen. Für jede Tätigkeit vergleicht jede Linie ihre gemeinsame und ihre getrennte Form bei unveränderten anderen Beiträgen. Ein besserer zweiter Teil hilft dem Auftrag nur, wenn der erste stimmt. Das Vorzeichen der Differenz entscheidet über die künftige Form. Bei null bleibt die letzte erhalten. Alle Linien entscheiden gleichzeitig. Die Kontrolle nach Einzeltreffern betrachtet nur die fachlichen Antworten der jeweiligen Linie.

## Was bleibt nach dem Wechsel?

| Periode der Wechselwelt | Neu geteilt | Wieder vereint | Aktiv geteilt | Nutzen gegenüber stets vereint |
|---|---:|---:|---:|---:|
| Ausgang | 135 | 0 | 135 | −7 |
| Andere Regel | 249 | 15 | 369 | +233 |
| Ursprüngliche Regel | 105 | 68 | 406 | −14 |

Pro Periode gibt es 1.536 mögliche Teilungen. In der Wechselwelt spezialisieren sich in 253 von 1.152 Fällen mehr als eine Linie auf dieselbe Tätigkeit und Periode. Bei 3.458 von 4.608 Entscheidungen über eine Teilung beträgt die gemessene Wirkung auf den Gesamterfolg null. Ein historischer Vorteil kann dadurch nach einem Wechsel bestehen bleiben. Auch bei stabilen Regeln wächst die Zahl aktiver Teilungen von 135 auf 316. Das spricht dafür, gezielt die Wiederbewertung bei fehlender Evidenz zu prüfen. Die gemeinsame Wirkung mehrerer gleichzeitiger Änderungen ist im Voraus unbekannt.

Es entstehen erlernte, getrennt rekonstruierbare Fachgewichte. Zwischen den Perioden wird die gewählte Form vererbt, der Fachunterricht beginnt neu. Der Versuch belegt weder offene Evolution noch die autonome Entstehung der Kontextmerkmale. Die Elternstände bleiben erhalten. Keine produktive Verantwortung oder Änderung der aktiven Population.

## Nachbau

`splits` nennt den vorherigen Stand, die Gruppenwahl, die Einzelwahl und die zufällige Kontrolle als Bitfelder. Bit null ist die erste Tätigkeit der ersten Linie in alphabetischer Reihenfolge. `advantages` enthält in dieser Reihenfolge die Differenzen nach gemeinsamem und einzelnem Nutzen. `pairs` nutzt die GH-Masken. Die Nachrechnung verwendet [verify_gh.py](evidence/pt11/social11gf/verify_gh.py), erzeugt je Tätigkeit und Kontext alle 16 Kombinationen und prüft jedes Gegenbeispiel durch Umschalten einer einzigen Linie.

```sh
export PYTHONPATH=src:scripts:tests OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B -W error -m unittest test_branches11gj
set -o pipefail
PYTHONHASHSEED=122 python -B -W error scripts/branches11gj.py | cmp docs/evidence/pt11/social11gf/branches11gj.json -
python -I -B -W error docs/evidence/pt11/social11gf/verify_gj.py
python -I -O -B -W error docs/evidence/pt11/social11gf/verify_gj.py
```

Der erste vollständige Versuch lief in 12,831 s. Eine unabhängige Gegenprobe prüfte zusätzlich alle 192 Einzeländerungen auf den Starts 21000 und 21037 in beiden Welten und allen Perioden. Die Nachrechnung aller 9.216 Entscheidungen über Teilungen und 193.536 Prüfaufträge stimmt auch mit ausgeschalteten Assertions.

Der vollständige Nachbau nach der in [GM](PT11GM_RESULTS.md) beschriebenen Härtung der Neustarts war in 20,411 s bytegleich.
