# PT11KM · Pausen sparen 19.312 Prüfungen, der Eigenkopf bleibt vorn

**Nach Abzug der Prüfkosten schlägt der Regler den Dauerbetrieb in allen acht Schulen, verliert aber in jeder Schule gegen reine Eigenlehre.** Das gilt bei sofortiger und bei verzögerter Rückmeldung. In der vorab festgelegten KD-Hauptprüfung bleiben 9.878 Treffer gegenüber 9.880 lokal. Zu zwei fehlenden Treffern kommen Kosten für 11.408 zusätzliche Vorhersagen. Der Saldo beträgt −180,25 Trefferwerte. Das Ziel ist verfehlt.

Gegenüber dauerhaftem Einsatz gewinnt der Regler 40 Treffer. Er vermeidet 533 neue Fehler, lässt aber 493 mögliche Reparaturen aus. Die einfache Verdopplung der Prüfabstände kommt ebenfalls auf 9.878 Treffer. Sie braucht dafür 1.632 Prüfungen weniger als der Regler. Eine automatische Freigabe lässt sich aus dieser Rechnung nicht ableiten.

[Vorabplan](PT11KM_PLAN.md) · [Festlegung 3cf8728b](https://github.com/Griggelor/VibeWeights/commit/3cf8728b) · [Grundlage KL](PT11KL_RESULTS.md) · [Regler](../src/vibeweights/retire11km.py) · [Ablauf](../scripts/pause11km.py) · [Verläufe](evidence/pt11/lease11kk/km.json) · [Auswertung](evidence/pt11/lease11kk/report_km.py)

## KM.1 bis KM.8 · Wann eine Quelle wieder an die Reihe kommt

Je Geberversion prüft der Regler die erste Lektion still. Der Eigenkopf antwortet. Erst nach Eingang dieser Rückmeldung darf ein positiver geschätzter Nutzen den Geber aktivieren. Der Regler halbiert den bisherigen Nutzen bei jeder neuen geprüften Lektion und addiert deren Reparaturen abzüglich der Schäden und Prüfkosten. Bei einem nicht positiven Rest folgt eine Pause. Erst wenn die **gemeldeten** lokalen Fehler in der Pause die angesammelte Schadenssumme übersteigen, setzt er eine neue stille Probe an. Der genaue ganzzahlige Rechenweg steht im [Plan](PT11KM_PLAN.md).

Die Vergleichsverfahren behalten die Quelle dauerhaft, verzichten von Anfang an, nutzen jede neue Version eine, zwei oder vier Lektionen lang oder verdoppeln nach erfolgloser Prüfung den Abstand zur nächsten Probe. Beide veränderlichen Verfahren verwerfen eine frühere Zustimmung beim Versionswechsel. Ausstehende Rückmeldungen der alten Phase zählen nur noch für die Bilanz und den lokalen Unterricht.

Jeder Empfänger entscheidet über zwölf Lektionen mit je 16 Fragen. Bei zwei Schritten Verzug erreicht Rückmeldung 0 den Regler und den Eigenkopf erst nach der Entscheidung in Runde 2. Die letzte Rücknahme erfolgt vor Schritt 12. Spätere Rückmeldungen dürfen keine alte Quelle reaktivieren. Die eigenständige Schlusskontrolle geht weder in die Lernentscheidung noch in die Bilanz ein.

## KM.9 bis KM.12 · Was die zusätzliche Vorhersage kostet

Die Hauptprüfung benutzt den [eingefrorenen KD-Schätzer](PT11KD_RESULTS.md) auf denselben Aufgaben wie KL. Fünf gleich gewichtete Verläufe und zwei Zeitlagen ergeben 30.720 Anwendungen je Verfahren auf **3.072 unterschiedlichen Fragen**. Die acht Schulen bleiben die Vergleichseinheiten. Beide Klassengruppen einer Schule sind zusammengefasst.

Eine Prüfung ist eine zusätzliche Klassenvorhersage, auch bei einer stillen Probe. Der Saldo gegenüber lokal ist `Reparaturen − neue Fehler − Prüfungen / 64`. Im letzten Feld wiegt jeder neue Fehler vierfach, die Entscheidungen bleiben gleich. Die Recheneinheit ist vorab vereinbart. Training und Übertragung sind darin nicht enthalten.

| KD-Verfahren | Richtig | Repariert | Neu falsch | Prüfungen | Davon still | Nutzungen | Saldo | Saldo bei vierfachem Schaden |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Regler | 9.878 | 111 | 113 | 11.408 | 9.888 | 1.520 | −180,25 | −519,25 |
| Eigenkopf | 9.880 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Dauerbetrieb | 9.838 | 604 | 646 | 30.720 | 0 | 30.720 | −522 | −2.460 |
| Verdopplung | 9.878 | 63 | 65 | 9.776 | 8.752 | 1.024 | −154,75 | −349,75 |
| Eine Lektion | 9.882 | 17 | 15 | 3.584 | 0 | 3.584 | −54 | −99 |
| Zwei Lektionen | 9.883 | 42 | 39 | 7.168 | 0 | 7.168 | −109 | −226 |
| Vier Lektionen | 9.872 | 132 | 140 | 14.336 | 0 | 14.336 | −232 | −652 |

**Von den 11.408 Prüfungen bleiben 9.888 still.** Sie liefern Hinweise für spätere Entscheidungen, können die aktuelle Antwort aber nicht verbessern. Schon ohne Prüfpreis fehlt dem Regler im Gesamtvergleich ein positiver Treffergewinn gegenüber lokal.

### Der Zeitpunkt der Rückmeldung ändert die Rangfolge

Je Zeitlage und Verfahren 15.360 Anwendungen. Der Regler erreichte sofort 5.170 Treffer gegenüber 5.175 lokal. Bei Verzögerung erreichte er 4.708 gegenüber 4.705 lokal. Die verzögerte Eigenlehre hat ebenfalls weniger Beispiele zur Verfügung. Entscheidend ist der Vergleich innerhalb derselben Zeitlage.

| Rückmeldung | Repariert | Neu falsch | Verpasste Reparaturen | Vermiedene Schäden | Prüfungen | Davon still | Nutzungen | Saldo | Saldo bei vierfachem Schaden |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Sofort | 84 | 89 | 293 | 351 | 8.512 | 7.328 | 1.184 | −138 | −405 |
| Nach zwei Runden | 27 | 24 | 200 | 182 | 2.896 | 2.560 | 336 | −42,25 | −114,25 |

Gegenüber dem Dauerbetrieb gewinnt der Regler bei sofortiger Rückmeldung 58 Treffer. Bei verspäteter Rückmeldung verliert er 18 Treffer. In beiden Zeitlagen reichen die eingesparten Prüfungen für einen positiven **Kostenvergleich mit dem Dauerbetrieb**. Die Verdopplung ist sofort günstiger, bei Verzögerung hat der Regler einen Kostenvorteil von 31 Trefferwerten.

### Vorab festgelegter Vergleich über Schulen

Jede Zelle enthält die Saldodifferenz des Reglers zur jeweiligen Kontrolle, die Zahl gewonnener und verlorener Schulen und den Rest nach Weglassen der zwei für den Regler günstigsten Schuldifferenzen. Fehlende Schulen bis acht sind Gleichstände. Das Ziel verlangt in jeder Zeitlage gegen jede Kontrolle eine positive Differenz, mehr Siege als Niederlagen und einen positiven Rest. Die verlangte Reduktion der Prüfungen gegenüber Dauerbetrieb gelang in beiden Zeitlagen.

| Kontrolle | Sofort · Differenz / Siege–Niederlagen / Rest | Zwei Runden · Differenz / Siege–Niederlagen / Rest | Zusammen · Differenz / Siege–Niederlagen / Rest |
|---|---:|---:|---:|
| Eigenkopf | −138 / 0–8 / −113,75 | −42,25 / 0–8 / −37,5 | −180,25 / 0–8 / −148,5 |
| Dauerbetrieb | +165 / 8–0 / +74 | +176,75 / 8–0 / +103,25 | +341,75 / 8–0 / +195,25 |
| Verdopplung | −56,5 / 1–7 / −52,75 | +31 / 7–0 / +16,75 | −25,5 / 1–7 / −36 |
| Eine Lektion | −111 / 0–8 / −95,75 | −15,25 / 2–6 / −17 | −126,25 / 0–8 / −108,5 |
| Zwei Lektionen | −82 / 0–8 / −71,75 | +10,75 / 6–1 / +3,75 | −71,25 / 0–8 / −64,5 |
| Vier Lektionen | −10 / 2–6 / −21,5 | +61,75 / 8–0 / +38,75 | +51,75 / 7–1 / +24,25 |

Der Saldo des Reglers gegenüber dem Eigenkopf liegt auch in der günstigsten Schule unter null. Die [vollständige Auswertung](evidence/pt11/lease11kk/report_km.py) weist die Schuldifferenzen zu allen sechs Kontrollen aus.

| Schule | Sofort | Zwei Runden | Zusammen |
|---|---:|---:|---:|
| 28100 | −17,75 | −5 | −22,75 |
| 28101 | −24 | −5 | −29 |
| 28102 | −11,25 | −5 | −16,25 |
| 28103 | −21 | −12,5 | −33,5 |
| 28104 | −13 | −4,5 | −17,5 |
| 28105 | −14,5 | −5 | −19,5 |
| 28106 | −15,25 | −0,25 | −15,5 |
| 28107 | −21,25 | −5 | −26,25 |

### Welche Quelle vorliegt

Über beide Zeitlagen je 6.144 Anwendungen, davon lokal 1.976 richtig. Ein Wechsel erfolgt unmittelbar vor Runde 6. Die Summen enthalten die Zeit vor und nach dem Wechsel.

| Verlauf | Regler richtig | Repariert | Neu falsch | Verpasst | Vermieden | Prüfungen | Saldo | Saldo des Dauerbetriebs |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Passend | 1.980 | 45 | 41 | 164 | 161 | 2.464 | −34,5 | −89 |
| Zur Hälfte passend | 1.975 | 14 | 15 | 84 | 103 | 2.224 | −35,75 | −116 |
| Fremd | 1.973 | 3 | 6 | 41 | 56 | 2.128 | −36,25 | −114 |
| Passend zu fremd | 1.972 | 4 | 8 | 53 | 61 | 2.176 | −38 | −108 |
| Fremd zu passend | 1.978 | 45 | 43 | 151 | 152 | 2.416 | −35,75 | −95 |

Selbst bei dauerhaft passender Quelle reichen vier zusätzliche Treffer nicht aus, um 2.464 Prüfungen zu bezahlen. Die Zahlen für verpasste Reparaturen und vermiedene Schäden stammen aus der getrennten Gegenrechnung mit allen Prognosen. Während einer ausgelassenen Prüfung kennt der Regler diese Alternative nicht.

### Andere Beimischungen

Bei fester Viertelstärke erzielte derselbe Regler zwölf zusätzliche Treffer, bei halber Stärke 62. Auch diese zusätzlichen Versuche verfehlen bei festgelegtem Preis einen positiven Saldo. Sämtliche Kontrollvergleiche und Kosten bei vierfachem Schaden liefert das [Auswertungsskript](evidence/pt11/lease11kk/report_km.py).

| Stärke | Treffer | Repariert | Neu falsch | Prüfungen | Saldo sofort | Saldo verzögert | Saldo zusammen | Vierfach zusammen |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Viertel | 9.892 | 61 | 49 | 12.048 | −130 | −46,25 | −176,25 | −323,25 |
| Hälfte | 9.942 | 173 | 111 | 12.816 | −113,25 | −25 | −138,25 | −471,25 |

## Nachrechnung und Folgerung

[Originaldatenlauf bei abc0faa3](https://github.com/Griggelor/VibeWeights/actions/runs/53022722969) · [Archivstand 49b4e5a3](https://github.com/Griggelor/VibeWeights/commit/49b4e5a3) · [Tests](../tests/test_retire11km.py) · [Getrennte Rekonstruktion](evidence/pt11/lease11kk/verify_km.py)

Im Projektstamm sind für die ersten beiden Befehle nur Python und die archivierten KL- und KM-Ergebnisse erforderlich. Die weiteren Befehle benötigen die Projektmodule und NumPy.

```bash
D=docs/evidence/pt11/lease11kk
python -I -S -B "$D/verify_km.py" "$D/km.json" "$D"
python -I -S -B "$D/report_km.py"
export PYTHONPATH=src:scripts:tests OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B -W error -m unittest -q test_retire11km
set -o pipefail
python -B -W error scripts/pause11km.py "$D" | cmp "$D/km.json" -
```

Die lokale Wiederholung erzeugte eine bytegleiche Datei. 19 synthetische Reglertests bestanden. Die getrennte Rekonstruktion bestätigte alle 480 Episoden mit 3.360 Entscheidungsverläufen. Eine zusätzliche Gegenrechnung aus KL-Klassenausgaben und tatsächlich protokollierten Einsatzentscheidungen bestätigte alle neun Zähler je Verlauf sowie alle 130 Ausgabezeilen des Berichts.

Die Auswertung in KM verwendet archivierte Prognosen. Die 19.312 eingesparten Prüfungen sind der Unterschied im Bedarf der einzelnen Verfahren, keine gemessene Zeitersparnis des gemeinsamen Versuchs. Das [KO-Labor](PT11KO_PLAN.md) prüft das tatsächliche Auslassen im Dateilauf. [KQ](PT11KQ_PLAN.md) untersucht als nächsten Schritt, ob mehrere Klassen von derselben Geberzeile profitieren können. Für diese Folgefrage sind die Schulen Entwicklungsdaten. Die aktive Population bleibt unverändert.
