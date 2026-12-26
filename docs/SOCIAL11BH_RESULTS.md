# BH1 · Beteiligung und Nutzen nach Ende der Förderung

**Kein Kandidat erfüllt die [Vorabkriterien](SOCIAL11BH_PLAN.md).** Die Kopie erreicht auf 384 Wertungen genauso viele richtige Entscheidungen wie der Einzelkopf. Ihr zweiter Kopf hat nach Ende der Förderung einen messbaren Beitrag. Entfernt man ihn, gehen elf Treffer verloren und fünf zuvor falsche Entscheidungen werden richtig. Die beiden zusätzlichen seltenen Treffer stammen nur aus Start 13101.

| Variante | Richtige je 96 in Reihenfolge 13101–13104 | Selten richtig / 32 | B gewählt / 384 | Andere Wahl als A | Gewinne / Schäden durch B | Verlorene BB-Treffer |
|---|---|---:|---:|---:|---:|---:|
| Unverändertes BB | 68, 59, 74, 65 | – | – | – | – | 0 |
| Nur A | 69, 59, 76, 65 | 13 | 0 | 0 | 0 / 0 | 17 |
| A und B | 67, 58, 75, 62 | 12 | 234 | 41 | 21 / 20 | 7 |
| Zufall | 67, 57, 77, 65 | 13 | 225 | 32 | 17 / 15 | 8 |
| Nullstart | 67, 57, 77, 66 | 13 | 228 | 33 | 18 / 15 | 8 |
| Kopie | 69, 58, 77, 65 | 15 | 225 | 16 | 11 / 5 | 17 |
| Mutation | 67, 58, 75, 62 | 12 | 234 | 41 | 21 / 20 | 7 |
| Rekombination | 68, 58, 77, 63 | 15 | 225 | 38 | 21 / 17 | 14 |
| Neue Verbindung | 67, 58, 75, 62 | 12 | 231 | 41 | 21 / 20 | 7 |
| Verhaltensübertragung | 67, 57, 75, 65 | 13 | 212 | 26 | 13 / 13 | 7 |
| Gelernte Skalierung | 67, 58, 75, 62 | 12 | 244 | 38 | 19 / 19 | 7 |

**Interventionen.** Die Kopie erhält 73 der 128 freien Lernschritte über alle Starts. Gegenüber dem Entfernen von B gewinnt sie zwei seltene Treffer und verliert keinen. Die Rekombination erzielt ebenfalls 15 seltene Treffer. Hier ändert das Entfernen von B keinen seltenen Treffer. Ohne A bleiben 14. Bei der neuen Verbindung bleibt jeder Trefferstatus beim nachträglichen Trennen der Leitung gleich. 231 gewonnene Vergleiche belegen allein keinen Nutzen der Leitung.

Alle direkten BB-Rechnungen liegen innerhalb der Toleranz. Am Ende werden die Kombinationen aus den beiden gelernten Zuständen gebildet. Bei der neuen Leitung wird die lineare Verbindung vor der isolierten Prüfung in die zweite Matrix eingerechnet. Nach Entfernung von A ist auch dessen Beitrag zur Leitung entfernt. Vier getrennte Neustarts je Start prüfen Gruppe, A allein, B allein und wiederhergestellte Gruppe in umgekehrter Variantenreihenfolge. Keine Lernbeispiele oder Sollwerte im Prüfprozess. Zustandsprüfung zusätzlich durch identischen nächsten Lernschritt nach Rücklesen. Das in der Gegenprobe konstruierte seltene Beispiel fällt beim Entfernen von B zwingend aus.

**Grenzen.** Die Einzelkontrolle berechnet beide Vorschläge bei der Übung, nutzt den zweiten aber nie. Der gemeinsame ursprüngliche Unterricht des zweiten Kopfes bleibt dort ohne Entscheidungseinfluss. Je Variante 128 Lernschritte mit 5.000 Matrixwerten, zwei weitere Probeschritte auf weggeworfenen Kopien zur Wiederaufnahmeprüfung. Die neue Regel ist die Zuordnung vorhandener BB-Rechenwege unter Ablenkung. Die zweiteilige Architektur, Geburt, Förderung und Abstandswahl hat ChatGPT vorgegeben. Die Population lernt die Matrixwerte, beim Generator nur einen gemeinsamen Skalierungsfaktor zusätzlich. Allgemeines Erzeugen fremder Architekturen, externer Import, selbstständige Geburt und spontan entstandene Rollen bleiben offen. Wiederholte Sprachmuster und wechselnde Messpunkte sind keine unabhängigen Autoren. Keine Aktivierung im Dialog.

## Nachbau

```bash
PYTHONPATH=src:scripts OPENBLAS_NUM_THREADS=1 python -B -m unittest discover -s tests -p test_social11bh.py -v
PYTHONPATH=src:scripts OPENBLAS_NUM_THREADS=1 python -B scripts/study11bh.py
```

Linux-CPU, Python 3.12.16, NumPy 2.3.5. Acht Tests in 0,42 s bestanden. Vollständiger Lauf in 12,29 s. Keine Abbrüche oder übersprungenen Tests.
