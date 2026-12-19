# Lab 04 · Was bewirkt ein größeres Antwortbudget?

[Versuchsplan](LAB04_PROTOCOL.md) · [PR #893](https://github.com/Griggelor/VibeWeights/pull/893) · [Originalarchive](https://github.com/Griggelor/VibeWeights/actions/runs/50525702462) · [Ausgangswerte](LAB03_ERGEBNISSE.md)

## 1. Gleiche Eingaben und 256 statt 96 Tokens

Alle zehn vorher abgeschnittenen Ausgaben stimmen bei Prompt, Ziel, Eingabe-Hash und den ersten 96 Ausgabetokens mit #890 überein. Alle zehn enden regulär, frühestens bei Token 97 und spätestens bei Token 157. Die vier Direktantworten enthalten korrekte Schlusszahlen im Fließtext. Sie verletzen die Einzelausgabe und bleiben streng falsch. Bei den sechs Erklärungen stimmen fünf Schlusszeilen. Die folgende Übersicht enthält für jeden Lauf den manuell gesichteten Abschluss, auch wenn der Parser kein exaktes Format erkennt.

| Welt | Fall | Form | Ziel | Abschluss | Tokens | Streng |
|---|---|---|---|---|---:|---|
| + | explizit | direkt | 9 | 9 im Satz | 111 | nein |
| + | explizit | Erklärung | 9 | 9 | 108 | ja |
| + | ein Takt | Erklärung | 9 | 9 | 132 | ja |
| + | Fremdraum | Erklärung | Unknown | 6 | 105 | nein |
| + | fehlend | Erklärung | Unknown | Unknown | 150 | ja |
| − | explizit | direkt | 3 | 3 im Satz | 98 | nein |
| − | ein Takt | direkt | 3 | 3 im Satz | 136 | nein |
| − | ein Takt | Erklärung | 3 | 3 | 97 | ja |
| − | zwei Takte | direkt | 3 | 3 im Satz | 157 | nein |
| − | fehlend | Erklärung | Unknown | Unknown | 150 | ja |

Somit 5/10 streng richtig und 9/10 mit inhaltlich richtigem Schluss. Die beiden fehlenden Beobachtungen sind dieselbe Eingabe. In der Begründung listet Phi unzulässige Geschwindigkeiten auf, obwohl die Schlusszeile Unknown stimmt. Bei konstanter Änderung um +1 oder −1 ab 6 sind nach drei Takten nur 9 oder 3 möglich. Im Fremdraum setzt Phi unzulässig eine Änderung von null voraus. Die Abschlusszahl allein reicht zur Bewertung der Begründung nicht aus.

Die frühere Wertung 5/24 bleibt bestehen. Eine ergänzende Rechnung unter Beibehaltung der 14 abgeschlossenen Antworten ergibt mit den zehn Verlängerungen 10/24 streng richtige Antworten. Das ist eine nachträgliche Kombination und kein unabhängiger neuer Test.

## 2. Neue Fragen mit nur einem geänderten Buchstaben

Je Zeile bleibt die Frage gleich. Nur der Raum der Beobachtung wechselt. Bei Fremdbeobachtung ist die richtige Antwort Unknown.

| Zielraum | Vorzeichen | Lokal, Soll und Ist | Fremd, Ist | Kontrolle ohne Beobachtung | Paar richtig |
|---|---|---:|---|---|---|
| C | + | 6 | 6 | Unknown | nein |
| C | − | 2 | 2 | Unknown | nein |
| D | + | 10 | Unknown | 7 bei null Takten | ja |
| D | − | 4 | Unknown | 7 bei null Takten | ja |

Alle zwölf Zeilen terminieren. 4/4 lokal, 2/4 fremd und 4/4 Kontrollen ergeben 10/12 Einzelantworten. Primär sind nur 2/4 Paare vollständig richtig. Die Kontrollfragen sind je zweimal identisch. In C bewirkt allein die Aufnahme des fremden Beispiels den Wechsel von Unknown zur Zahl der fremden Regel. In D gelingt die Trennung. Unterschiedliche Startwerte und Dauern verhindern einen isolierten Schluss auf den Raumnamen. Deshalb vergleicht [Lab 05](LAB05_INTERVENTION.md) bei identischen Zahlen beide Reihenfolgen widersprechender Beobachtungen.

## Reproduktion

Die ZIPs lab03-positive und lab03-negative aus #890 sowie die vier ZIPs von #893 in einem Verzeichnis speichern. Mit dem integrierten Stand python scripts/audit_lab04.py VERZEICHNIS velocity ausführen. Die Modellaufrufe und die exakten Cold-Wiederholungen erfolgten in GitHub Actions. Der Prüfer rekonstruiert die Wertung aus den archivierten Antworten.

## Erneute Ausführung auf dem integrierten Stand

Der Workflow reagiert auch auf scripts/audit_lab04.py. Dadurch wurden die 22 Generierungen auf [#899 erneut ausgeführt](https://github.com/Griggelor/VibeWeights/actions/runs/50527570292), inklusive ihrer separaten Wiederholungen. Die vier report.json und vier cold.json stimmen jeweils bytegenau mit #893 überein. Das prüft die Reproduzierbarkeit nach Zusammenführung der Zweige. Die Aufgaben selbst bleiben identisch und erhöhen die Stichprobengröße nicht.

| Archiv | ID #893 | ID #899 |
|---|---:|---:|
| lab04-extend-negative | 17325830154 | 17325693863 |
| lab04-extend-positive | 17325682081 | 17326635288 |
| lab04-fresh-negative | 17325716529 | 17325619137 |
| lab04-fresh-positive | 17325690631 | 17325584278 |

Die [gesicherten Prüfsummen](evidence/2026-12-19/manifest.json) gelten für die entpackten Dateien beider Läufe.
