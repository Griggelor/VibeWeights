# PT11FW · Weniger Fehler durch eine höhere Schwelle?

[Vorabplan](PT11FW_PLAN.md) im Commit fad33cca · [Regel](../src/vibeweights/caution11fw.py) · [Lauf](../scripts/caution11fw.py) · [Tests](../tests/test_caution11fw.py) · [Daten](evidence/pt11/demand11fr/caution11fw.json) · [Gegenrechnung](evidence/pt11/demand11fr/verify_fw.py)

**Ziel in beiden Verläufen verfehlt.** Bei gleichbleibenden Quellennamen verhindert die strengere Freigabe 21 falsche Anwendungen und verliert 125 richtige. Nach Namenswechseln verhindert sie nur einen Fehler bei 32 verlorenen Treffern. Der Nettowert sinkt um 41 bzw. 28 Punkte. Auch die ursprüngliche Auswahl aus [FS](PT11FS_RESULTS.md) bestätigt ihren ersten Vorteil auf diesen neuen Starts nicht. Keine Aktivierung.

## Vergleich bei exakt denselben Käufen

Neue Starts 640–671 mit 1.147 Fällen und 7.192 Anwendungen. Beide Verläufe verwenden dieselben Fälle, Urteilsziehungen, Preise und Qualitätswechsel. Der zweite enthält sieben Namenswechsel. Abgesehen von eigenen Zufallsspuren für Namen und Qualität folgt die Simulation FS. In 25 von 32 Starts ist die erste Stimme die verlässlichere. Das begünstigt die feste Wahl dieser Position, die bei unveränderten Namen auch die Wahl nach bisheriger Genauigkeit bestimmt. Ein einzelner Verlauf erlaubt keine allgemeine Rangfolge.

ChatGPT hat im Auftrag des Projektinitiators die Grenze für die Freigabe von vier auf sechs zu eins erhöht. Das entspricht für diese Entscheidung einem um die Hälfte höheren erwarteten Fehlerpreis. Die Bewertung aller Arme bleibt ein Punkt je Treffer minus vier je Fehler minus bezahlte Punkte. Die neue Regel und die auf Widersprüche beschränkte Ablation lesen dieselben gekauften Antworten wie FS. Sie berechnen keine eigenen Käufe. Der Kopf lernt weiterhin nur die Schätzungen aus der jüngsten abgeschlossenen Vorgeschichte. Keine Veränderung an Population, Experten oder Weltbildkern.

Erster Wert bei festen Namen, zweiter bei wechselnden Namen. Identische Werte stehen einmal.

| Verfahren | Richtig | Falsch | Offen | Käufe | Ausfälle | Preis | Netto |
|---|---:|---:|---:|---:|---:|---:|---:|
| Sechs zu eins | 4500 / 4515 | 309 | 2383 / 2368 | 159 / 158 | 20 / 21 | 243 / 233 | 3021 / 3046 |
| Streng nur bei Widerspruch | 4509 / 4535 | 309 | 2374 / 2348 | 159 / 158 | 20 / 21 | 243 / 233 | 3030 / 3066 |
| FS vier zu eins | 4625 / 4547 | 330 / 310 | 2237 / 2335 | 159 / 158 | 20 / 21 | 243 / 233 | 3062 / 3074 |
| Gleiche Schätzung ohne Kauf | 4411 / 4228 | 290 / 256 | 2491 / 2708 | 0 | 0 | 0 | 3251 / 3204 |
| Bei Konflikt nachfragen | 4669 / 4662 | 246 / 253 | 2277 | 260 | 41 | 602 | 3083 / 3048 |
| Beste bisher | 4196 / 3823 | 198 / 280 | 2798 / 3089 | 0 | 0 | 0 | 3404 / 2703 |
| Beste der letzten vier | 3974 / 3698 | 276 / 285 | 2942 / 3209 | 0 | 0 | 0 | 2870 / 2558 |
| Erste Position | 4196 | 198 | 2798 | 0 | 0 | 0 | 3404 |
| Zweite Position | 3120 | 463 | 3609 | 0 | 0 | 0 | 1268 |

Die strengere Regel verhindert bei festen Namen nur in zwei Starts überhaupt Fehler, davon 17 allein bei 667. Bei Namenswechseln verhindert sie nur an Start 663 einen Fehler. Sie gewinnt gegen FS an 2 bzw. 1 Starts und verliert an 6 bzw. 4. Die übrigen enden gleich. Ohne die zwei größten Vorteile liegt sie um 82 bzw. 29 Punkte zurück. Die Einschränkung auf Widersprüche bewahrt 9 bzw. 20 Treffer bei gleicher Fehlerzahl. Auch diese Ablation bleibt hinter FS.

Gegen Nachfrage bei Konflikt gewinnt die strengere Regel zwar 17 bzw. 20 Starts und verliert 13 bzw. 11, aber allein Start 642 kostet in beiden Verläufen 134 Punkte. Ohne die beiden besten Differenzen beträgt der Rückstand gegen Konflikt 149 bzw. 111 Punkte und gegen Verzicht auf den Kauf 286 bzw. 266. FS selbst verliert gegen Verzicht bereits 189 bzw. 130 Punkte. Im zweiten Verlauf bringt FS gegenüber der Konfliktregel 26 Punkte mehr, nach Ausschluss der zwei größten Vorteile bleiben −83. Der stark wechselnde Wert einer Nachfrage spricht dafür, vor einem weiteren Schwellenversuch die Vorhersage des zusätzlichen Nutzens nach Art des Konflikts und Abhängigkeit der Stimmen getrennt zu prüfen.

## Nachbau

Mit den [FL-Umgebungsvariablen](PT11FL_RESULTS.md) benötigte `python -B -W error scripts/caution11fw.py` mit PYTHONHASHSEED 401 und 802 jeweils 30,561 und 32,550 s unter paralleler Last. Beide Ausgaben waren bytegleich, 27.508 Bytes, SHA-256 `165e537244867107f33e04dee73bf360e16b3d4d1a8da66c7dd4dd09f434c9e8`. `python -B -W error -m unittest -q test_sources11fs test_adapt11fl test_reopen11fg test_caution11fw` bestand mit 33 Tests in 8,562 s ohne Auslassungen, Warnungen oder Abbrüche.

`python -B -O -W error docs/evidence/pt11/demand11fr/verify_fw.py` rechnet beide Verläufe mit dem unabhängigen [FS-Prüfer](evidence/pt11/demand11fr/verify_fs.py) aus archivierten Fällen nach und erkennt zwölf Mutationen. Die Gegenrechnung vergleicht direkt die Chancen nach der gekauften Antwort mit vier bzw. sechs. Nur der Hauptlauf erzeugt die Ratskopien und die Eingabefälle. Die Speicherprobe ist Gegenstand von FS.
