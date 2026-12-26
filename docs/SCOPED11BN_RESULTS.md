# PT11BN · Gezielter Widerruf in der lokalen Fragewahl

[Vorabplan](SCOPED11BN_PLAN.md) · [Implementierung](../src/vibeweights/scoped11bn.py) · [Schutztests](../tests/test_scoped11bn.py) · [Messlauf](../scripts/scoped11bn.py)

**Ergebnis.** In zwölf neuen Prozessen entsprachen 240 von 240 Erstfragen bereits widerrufener Familien der leeren Referenz. Alle 120 Erstfragen noch gelernter Familien blieben erhalten. Direkt beim jeweiligen Widerruf änderten sich 56 von 120 Zielentscheidungen. Die übrigen 64 stimmten schon vor dem Widerruf mit der leeren Kontrolle überein.

| Widerruf | Geänderte Erstfragen im Ziel | Wie leer, einschließlich früherer Widerrufe | Unberührt wie zuvor | Verbleibende Lernschritte je Profil |
|---|---:|---:|---:|---:|
| Fahrt | 18/40 | 40/40 | 80/80 | 48 |
| Versand | 18/40 | 80/80 | 40/40 | 24 |
| Messnotiz | 20/40 | 120/120 | keine mehr | 0 |

**Aufbau.** Die vier Trainingsstarts 7100 bis 7103 erforderten 99, 101, 101 und 100 Auskünfte für je 72 korrekt abgeschlossene Aufgaben. Die drei Familien wechselten nach jeder Aufgabe. Trainiert wurde an ungeraden Zeiten, Freigrenzen und Fehlerprozenten von 1 bis 19. Pro Familie und Prüfung kamen die geraden Werte 2 bis 20 ohne Rückmeldung zum Einsatz. Die Probe startete die Zufallsfolge je Familie neu mit 9200 bis 9203. So hängt die Wahl eines Geschwisters im Vergleich nicht vom Zufallsverbrauch der vorherigen Familie ab. Jede Prüfung las das Profil in einem eigenen Python-Prozess. Die Datenbank blieb dabei bytegleich. Als leere Referenz diente der ursprüngliche PT11BM-Leser mit neuem Profil.

Beim ersten Versuch meldete die Kontrolle der Messaufgabe eine Abweichung. Für Plus und X mit x = 0,1 war im Prüfskript die symmetrische Fehlerrate falsch verrechnet. Die unabhängige Referenz verwendet nun 0,5 + 0,05 × (1 − 2p), also 0,549 für p = 1 %. Beide vollständigen Läufe mit der berichtigten Rechnung ergaben dieselbe JSON-Datei.

## Bedienung und Grenzen

Nur im adaptiven Modus gelten die Einzelbefehle `Widerruf Fahrt`, `Widerruf Versand` und `Widerruf Messnotiz`. Bei Erfolg benennt `cleared_scope` die Familie in Kleinbuchstaben. `cleared` bleibt für den vollständigen Reset durch `Widerruf` oder eine gültige Korrektur reserviert. Ein offener Fall der gewählten Familie wird verworfen. Ein anderer offener Fall bleibt in derselben Sitzung beantwortbar. Ein neuer Prozess beginnt wie bisher ohne Dialog.

Die Trennung beruht auf den eindeutigen Feldgruppen im PT11BM-Profil. Der Befehl entfernt alle zugehörigen Gruppen einschließlich ihrer letzten Werte, Teilungen und Zähler. Die gemeinsame Startverteilung bleibt erhalten. Der Zufallsstand einer unbeantworteten Frage wird bei einer Teillöschung nicht zusätzlich gespeichert. Bei letzter Gruppe und normaler Startverteilung bleibt nur die Revision. Auch bei leerem Ziel steigt sie, damit alte Sitzungen keine verworfene Frage nachträglich als Lernschritt schreiben können. Das betrifft wegen der gemeinsamen Profilrevision auch andere parallele Sitzungen. Sie müssen neu laden. Die Profilstruktur bleibt unverändert.

Der Nachweis gilt für die lokale Wahl von Rückfragen im kontrollierten Wortschatz. Er zeigt weder einen Nutzen für freie Gespräche noch die Rücknahme einer einzelnen Fachregel. Die Zufallsfolge einer gesamten früheren Lerngeschichte wird nicht rekonstruiert. Geprüft wurde die reguläre lokale SQLite-Datei einschließlich nicht mehr zugeordneter Seiten anhand bekannter Zielmerkmale. Externe Kopien, Backups, Dateisystemreste und fremder Prozessspeicher sind nicht erfasst.

## Nachbau

Ab Projektwurzel unter Linux x86-64 mit Python 3.12.16, NumPy 2.3.5 und SQLite 3.55.0.

```bash
export PYTHONPATH=src:scripts OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B -m unittest discover -s tests -p test_scoped11bn.py
python -B -m unittest discover -s tests -p test_guard11bm.py
python -B -m unittest discover -s tests -p test_studio11bm.py
PYTHONHASHSEED=41 python -B scripts/scoped11bn.py
```

Die drei Testsuiten bestanden mit 8/8, 10/10 und 4/4 Fällen in 0,24, 0,28 und 3,06 Sekunden ohne Auslassungen oder Warnungen. Der wiederholte Messlauf dauerte 11,17 Sekunden und schrieb `tmp/bn/scoped.json`. Zwei im Testprozess simulierte falsche Implementierungen mit korrekter Erfolgsmeldung scheiterten wie erwartet. Der globale Reset verlor den offenen Fremdfall, die vorgetäuschte Löschung hinterließ das Zielmerkmal in der Datei. Weitere Schutzproben prüften zwei gleichzeitige Schreiber, verspätete Antworten, Dateiaustausch bei gleicher Revision, beschädigte Daten, einen SQLite-Abbruch nach dem Einfügen und neues Lernen nach Widerruf. Ein separater Kurzlauf über `scripts/studio11ay.py --adaptive` bestätigte die Antworten für Versand, Fahrt und den Gesamtwiderruf.
