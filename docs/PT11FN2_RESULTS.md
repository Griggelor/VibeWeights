# PT11FN2 · Trägt die Mehrwertschätzung auf neue deutsche Themen?

[Vorabplan](PT11FN2_PLAN.md) · [Ablauf](../scripts/native11fn2.py) · [Tests](../tests/test_native11fn2.py) · [Vergleich](evidence/pt11/feedback11fk/local11fn2.json) · [Workflow](../.github/workflows/pt11fn2-ask.yml) · [Prüfer](evidence/pt11/feedback11fk/verify_native.py)

**Kein positiver Transfernachweis.** Die unveränderte [FN](PT11FN_RESULTS.md)-Regel wählt nur für markt selektive Hinweise. Bei atelier und hafen lernt sie lokal weiter. Dort entstehen zusammen vier Themenfehler und vier falsche Zusagen. Das verletzt die vorab verlangte Sicherheit unter beiden Grenzen. Keine Aktivierung.

## Vor der Auslese

| Gruppe | FD-Kandidaten | Prognose bei 144 Bit / 12 Kontakten | Vorab gewählt | Unterricht bei 144 Bit, gesendet + empfangen | Kontakte |
|---|---:|---:|---|---:|---:|
| markt | 22 | +0,6 / +0,8 | selektiv | 110 + 33 | 11 |
| atelier | 12 | −2,2 / −1,6 | lokal | 108 + 34 | 12 |
| hafen | 11 | −1,2 / −0,8 | lokal | 108 + 34 | 12 |

Nur markt ändert sich bei der zweiten Grenze mit 120 + 36 Bit. Die Wahl verwendet die 24 früheren synthetischen FN-Gruppen, keine deutschen Prüfungen und keine ältere FJ-Prüfung. Das Präfix verwendet dieselben vier bezahlten Antworten für alle Arme. Die Zuordnung zu den fünf nächsten Gruppen, alle Merkmale, Plan- und Dateikennungen stehen im Feld `choices` des Vergleichs. Der SHA-256-Wert des eigenständigen Plans einschließlich abschließendem Zeilenumbruch ist `4ef4de59100fc25e1ef087b20a20872fc9eb44aa6cc4b21775b5f83aa7b05e5b`.

Die neun von Agenten separat erstellten deutschen Dateien waren nach [Vorabplan](https://github.com/Griggelor/VibeWeights/commit/31a13149) zunächst auf [fe3bf8e9](https://github.com/Griggelor/VibeWeights/commit/fe3bf8e9) eingefroren. Der erste Präfixlauf stoppte vor jeder Entscheidung. EK lehnte zwei Angebote mit dem gesperrten Wort „nicht“ ab. [6231bafe](https://github.com/Griggelor/VibeWeights/commit/6231bafe) korrigierte die beiden Angebote vor dem erneuten Präfixlauf. Unabhängige menschliche Gruppen fehlen.

## Was der native Versuch verändert

[Getesteter Code](https://github.com/Griggelor/VibeWeights/commit/07dba453d375bdfaa97dcfe3ef2ae6cb51bed943) · [Workflow-Stand](https://github.com/Griggelor/VibeWeights/commit/112d621e586d7d4bbf6543a4381961e596fa6e96) · [Lauf](https://github.com/Griggelor/VibeWeights/actions/runs/52591647986/job/162734447807) · [Artefakt](https://github.com/Griggelor/VibeWeights/actions/runs/52591647986/artifacts/18174392420) · [Archivierter Bericht](evidence/pt11/feedback11fk/native11fn2.json)

Die Schätzung trifft bei allen drei Gruppen die Richtung des Trefferunterschieds. Selektiv löst bei markt zwei bzw. eine zusätzliche Szene netto und kostet bei den beiden anderen Gruppen je einen Treffer. Die vorab getroffene Wahl erreicht damit die nachträglich beste Trefferzahl zwischen lokal und selektiv. Auf markt ändern sich sieben bzw. acht Fragepositionen. Fünf neue und drei verlorene Szenen bei 144 Bit sowie drei neue und zwei verlorene bei zwölf Kontakten ergeben den Nettogewinn. Alte Treffer bleiben bei allen hier aufgeführten Armen erhalten. Alle Zahlen beziehen sich auf dieselben 108 neuen, 45 offenen und 27 alten Fälle.

| Verfahren | Treffer bei 144 Bit / 12 Kontakten | Themenfehler je Grenze | Falsche Zusagen je Grenze | EK-Fehlerkosten bei 144 Bit / 12 Kontakten |
|---|---:|---:|---:|---:|
| Lokal ohne Bonus | 36 / 38 | 4 | 4 | 104 / 102 |
| Teilwerte | 36 / 37 | 3 | 4 | 100 / 99 |
| Teilwerte permutiert | 33 / 33 | 3 | 4 | 103 / 103 |
| Mittelwert | 35 / 36 | 3 | 4 | 101 / 100 |
| Vollwerte | 40 / 42 | 2 | 4 | 92 / 90 |
| Vollwerte permutiert | 34 / 35 | 3 | 4 | 102 / 101 |
| FN-Wahl | 38 / 39 | 4 | 4 | 102 / 101 |

Der Treffervorteil gegenüber der erzwungenen Teilabfrage verdeckt einen zusätzlichen Themenfehler auf hafen. Bei der EK-Wertung (offen bei bekannter Klasse 1, falsche Klasse 5, Zusage bei offenem Fall 4) kostet die FN-Wahl jeweils zwei Punkte mehr als durchgehend selektiv. Die Vollauslese erzielt mehr Treffer und weniger Themenfehler als die Wahl, verfehlt ebenfalls die Sicherheitsbedingung. Die kleinen, teils identischen Szenengruppen erlauben keine allgemeine Leistungszusage.

| Gruppe | Geladene Zeilen Teil / Voll | Nutzbytes Teil / Voll | Sekunden Teil / Voll |
|---|---:|---:|---:|
| markt | 52 / 258 | 113.152 / 561.408 | 2,13569 / 2,15765 |
| atelier | 37 / 239 | 80.512 / 520.064 | 2,11019 / 2,13136 |
| hafen | 36 / 204 | 78.336 / 443.904 | 2,11989 / 2,13606 |

Der Auftrag lädt für den Vergleich alle sechs Varianten der R2-Zeilenauslese. Die Revision `5b39047f897f55256877fd3b2c8127516fe4d198` benötigt gemeinsam 2.588.964.370 Downloadbytes in 26,55407 s. Je Auslese ist die volle Dateiüberprüfung enthalten. Zusammen werden 272.000 Nutzbytes selektiv und 1.525.376 vollständig gelesen. Nur die vorab gewählte Teilmenge für markt würde 113.152 Nutzbytes beanspruchen. Das ist eine Gegenrechnung. Der Vergleich spart real keinen Download und misst keine Zeitersparnis der Auswahl. Er wertet die Wahl über die tatsächlich ausgeführten, vorab festgelegten Kontrollarme aus. Training ohne Gewichte und zwei identische Auswertungen nach Neustart. Alle 126 lokalen Vergleichsverläufe wurden rekonstruiert. Hinzu kommen 30 Verläufe mit nativen Prioritäten.

ZIP SHA-256 `8b60feac9542f23122846ac15340207504b288b69e7aabd46af00e78ad4251ea`, Berichtsdatei `aab700464f106f3d7fdf209be57ae994cce22a70927d1f4c5d183845d3451247`. Der Offline-Prüfer erkennt unter `-O` eine lokale und zwölf native Mutationen. Er prüft die Auswahl anhand der synthetischen Historie, die Vergleichsarme, Kosten, Lesequittungen und die Zahlen der Entscheidung. Die Bindung der Vektoren an den Gewichtsstand braucht den echten Leser.

## Warum entstehen acht Fehler?

Auf atelier gilt „das“ nach nur zwei Startbelegen als Anker für fotografie. Auf hafen gilt dasselbe für „am“ und logistik. Die Lehrtabelle stuft beide als mehrdeutig ein. EK nimmt bestehende Anker von den Wortfragen aus. Der lokale Kontrollversuch verliert dadurch je Gruppe zwei neue Szenen an die falsche Klasse und sagt bei zwei offenen Szenen fälschlich zu. Bei Entfernung nur des jeweiligen Wortes aus Kopien der acht Fehlerszenen wechselt das nachgeladene lokale EL-Modell achtmal zu offen. Der historische Gegenversuch in `test_historical_fd_anchor_counterexample` hält diese Ausgangslage fest. Das erklärt den unmittelbaren Einfluss der Wörter. Ob eine bezahlte Überprüfung früher Anker bei erhaltenen alten Treffern hilft, ist eine eigene Frage.

## Nachbau und Grenzen

Linux, Python 3.12.16, NumPy 2.3.5. Präfixlauf 2,144 s. Beide lokalen Vergleichsläufe dauerten 10,299 und 8,784 s. SHA-256 jeweils `d1ef444a471454a775daf13c438e95660847eabeb2c7cf540351a1c1f4a13623`, 59.225 Byte. Zwei Ablaufprüfungen in 8,600 s, zusätzlicher Ankertest in 0,061 s bestanden. Die gemeinsame Wiederholung aller sechs FN- und FN2-Tests dauerte 12,213 s ohne Fehler, Warnungen oder Auslassungen. Die Ablaufprüfung verwendet synthetische Vektoren für sechs Auslesen und prüft die komplette Rekonstruktion des lokalen Berichts nach dem Rücklesen der gelernten Modelle. Der echte Auftrag wird auf dem Forschungszweig durch bewussten Commit der Workflow-Datei ausgelöst. Die Prüfungen binden den FN-Bericht und die FN2-Planung vor dem Download. Die Eingaben verbleiben bei lokalen Versuchen außerhalb der Prozessschnittstelle im Repository. Auf dem Runner werden die neun Autorenquellen vor der Entscheidung verschoben. Keine Betriebssystem-Sandbox. Die getrennten Laufzeiten sind Einzelbeobachtungen, Windows und Strix Halo offen.

```bash
export PYTHONPATH=src:scripts:tests OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export OPENBLAS_CORETYPE=Haswell NPY_DISABLE_CPU_FEATURES=AVX512F
python -B -W error scripts/native11fn2.py preflight > choices.json
sha256sum choices.json
for i in 1 2; do
  PYTHONHASHSEED=$i python -B -W error scripts/native11fn2.py local > "local$i.json"
  cmp "local$i.json" docs/evidence/pt11/feedback11fk/local11fn2.json
done
python -B -W error -m unittest test_native11fn2
```
