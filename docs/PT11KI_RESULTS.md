# PT11KI · Wo der Vorteil der gemeinsamen Übernahme verschwindet

[Diagnoseplan](PT11KI_PLAN.md) · [KG-Ausgang](evidence/pt11/utility11jy/kg.json) · [Rechnung](evidence/pt11/utility11jy/diagnose_ki.py) · [Datensatz](evidence/pt11/utility11jy/ki.json) · [Unabhängige Gegenrechnung](evidence/pt11/utility11jy/verify_ki.py)

**Mit den alten Gewichten bringt die gewählte Kombination auf den getrennten Anfragen noch 39 zusätzliche Treffer.** Nach der Eigenrevision bleiben bei unveränderten Geberplätzen und Stärken sechs. Die reguläre Neuzuordnung und neue Stärkewahl verringern den Vorteil weiter auf einen Treffer. Von den 38 verlorenen Treffern relativ zum Eigenstand entfallen in dieser Reihenfolge 33 auf den Wechsel des Eigenkopfs und fünf auf die Anpassung der Geberbeiträge.

## KI.1–3 · Was miteinander vergleichbar ist

Entwicklungsanalyse auf denselben Anfragen wie [KG](PT11KG_PLAN.md). Acht Auslosungen 27868 bis 27875 mit je zwei getrennten Seiten und drei Lagen ergeben 48 Entscheidungen. Nur zwölf davon setzen mindestens eine Quelle ein. Bei 36 vollständigen Verzichten bleibt jeweils der passende Eigenkopf exakt erhalten. Die zwölf aktiven Kombinationen sind anhand späterer eigener Lektionen ausgewählt. Sie sind keine unabhängigen Versuche. Dieselben Anfragen werden in mehreren Schulen und Lagen beantwortet.

Die Verfahrensnummern stammen unverändert aus KG. Die Gegenprüfung stellt für jede Seite die 25 Bewertungen auf den späteren Lektionen wieder her. Keine Anpassung nutzt die Antworten aus Prüfgruppe 9.

| Aktive Kombinationen | Anwendungen | Eigenkopf | Mit Beiträgen | Korrigiert | Verloren | Saldo | Differenz in Prozentpunkten |
|---|---:|---:|---:|---:|---:|---:|---:|
| Zur Auswahl genutzte Lektionen | 1.440 | – | – | 66 | 8 | +58 | +4,03 |
| Prüfung mit bisherigem Kopf | 2.400 | 1.766 | 1.805 | 79 | 40 | +39 | +1,63 |
| Prüfung nach Eigenrevision, alte Plätze und Stärken | 2.400 | 1.875 | 1.881 | 59 | 53 | +6 | +0,25 |
| Prüfung nach regulärer Revision | 2.400 | 1.875 | 1.876 | 59 | 58 | +1 | +0,04 |

Die erste Zeile beruht auf den archivierten Änderungen gegenüber dem bisherigen Eigenkopf. KG hält für diese Entscheidung die Wechsel fest. Eine Differenz von 58 zu 39 ist kein Verlust von 19 Antworten auf denselben Fragen. Es ändern sich Material, Zahl der Fragen und ihre Rolle bei der Auswahl. Die drei folgenden Zeilen verwenden dagegen exakt dieselben Prüfanfragen.

## KI.4–5 · Welche Lagen betroffen sind

| Passende Beiträge je Geber | Aktiv von 16 | Saldo auf Lektionen | Alter Kopf | Neue Eigengewichte, alte Beiträge | Regulär revidiert |
|---|---:|---:|---:|---:|---:|
| Zehn | 9 | +46 | +39 | +15 | +12 |
| Zwei | 3 | +12 | 0 | −9 | −11 |
| Keine | 0 | 0 | 0 | 0 | 0 |

Bei zwei passenden Zeilen verschwindet der gesamte Auswahlvorteil bereits beim Wechsel zu den Prüfanfragen. Der spätere Unterricht verschärft den Rückstand. Bei zehn passenden Zeilen bleibt ein messbarer Vorteil auf den Prüfanfragen, der nach weiterer Eigenlehre kleiner wird.

Der Eigenkopf gewinnt in den zwölf aktiven Fällen absolut 109 Treffer hinzu. Mit gleichbleibenden Geberplätzen und Stärken sind es 76, nach vollständiger Revision 71. Die fremden Gewichte haben also weniger zusätzlichen Nutzen, obwohl der gemeinsam eingesetzte Kopf absolut mehr Anfragen richtig beantwortet. Beim ersten Übergang fallen 20 Korrekturen weg und 13 weitere richtige Antworten gehen verloren. Die anschließende Anpassung der Beiträge lässt die Zahl der Korrekturen unverändert und erhöht die Zahl der Verluste um fünf. Die Salden bezeichnen Unterschiede in Anzahlen. Die einzelnen betroffenen Fragen können wechseln.

Bei der Revision wechseln 28 Zuordnungen und 43 Stärken. In 22 Fällen ändert sich beides, also insgesamt 49 Stellen mit mindestens einer Änderung. Gezählt wird je Quelle und lokaler Klasse nur, wenn vorher oder nachher eine positive Stärke vorliegt. Vorher sind 156 von 226 übernommenen Zeilen richtig zugeordnet, danach 156 von 234. Das erklärt den Nettoeffekt einzelner Änderungen noch nicht. Die Zerlegung misst zuerst die Eigenrevision und danach die erneute Bestimmung der Geberbeiträge. Wechselwirkungen können vom gewählten Vergleichsweg abhängen.

Über alle 48 Fälle einschließlich der 36 Verzichte ergibt der reguläre Kopf 7.555 von 9.600 Anwendungen gegenüber 7.554 lokal. Damit ist der [KG-Hauptvergleich](PT11KG_PLAN.md) wiederhergestellt. Eine sinnvolle nächste Frage ist, ob der erwartete **Zusatznutzen nach eigener Revision** aus mehreren zeitlich getrennten Unterrichtsschritten gelernt werden kann. Dazu wären vorab neue Prüfgruppen festzulegen. Keine neue Modellwahl und keine Aktivierung.

## KI.6 · Nachbau und Gegenproben

Im Projektstamm mit den sechs gebundenen JZ-Dateien im Verzeichnis `INPUTDIR`. Keine neuen Eingaben und keine Rohtexte im Archiv.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
p=docs/evidence/pt11/utility11jy
python -I -B -W error "$p/diagnose_ki.py" "$INPUTDIR" > /tmp/ki.json
cmp /tmp/ki.json "$p/ki.json"
python -I -O -B -W error "$p/diagnose_ki.py" "$INPUTDIR" > /tmp/ki-opt.json
cmp /tmp/ki-opt.json "$p/ki.json"
python -I -B -W error "$p/verify_ki.py" "$p/ki.json" "$INPUTDIR"
```

Linux, Python 3.12.16 und NumPy 2.3.5. Diagnose in 54,125 s und mit Optimierung in 58,493 s bytegleich. Die unabhängige Rekonstruktion aus den Originalen und dem gebundenen KD-Modell lieferte in 61,758 s alle 29.731 Bytes identisch. Der isolierte Prüfaufruf bestätigte zusätzlich alle 48 Fälle in 63,266 s. Keine Warnung, Auslassung oder Zeitüberschreitung. SHA-256 `bbba0af36bd39ff65b6f803ddb311996d7ead7fb3d0a792e36daba770e1a4e89`.

Der Diagnosepfad verwarf drei veränderte Archivfassungen und einen ausgetauschten Geber im Vergleich der Zuordnungen. Eine synthetische Kombination mit den Verfahrensnummern 2 und 4 erkannte Änderungen an Reihenfolge, Lehrwirkung, Auswahl, Endkopf und Eigenwert. Nach Rücknahme stimmte die Wiederholung wieder überein. Die unabhängige Kontrolle wies 19 Änderungen im Ergebnis sowie je ein verändertes Byte in den Eingängen KG, JZ und KD zurück.
