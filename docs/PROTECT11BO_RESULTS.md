# PT11BO · Eigene Erfahrungen des Empfängers schützen

[Plan](PROTECT11BO_PLAN.md) · [Daten](evidence/pt11/inquiry11bo/protect.json) · [Kalibrierung](../src/vibeweights/protect11bo.py) · [Nachbau](COURSE11BO.md)

**Ergebnis.** Ein Empfänger kann eine importierte Zuständigkeit nachträglich begrenzen. Auf den beiden früher erworbenen Stimmen sinken die Bruttoverluste von 52 auf 12 bzw. 29 auf 11. Die erste Reihe besteht den relativen Vergleich. Die zweite verfehlt das Viertelziel. Beide verfehlen den vollständigen Erhalt.

### Verfahren

Die [getrennt lernenden Geschwister](SIBLINGS11BO_RESULTS.md) übergeben nur einen neuen Kopf. Der Empfänger führt ihn auf 250 alten Reservetönen und je 100 früheren Kontrolltönen aus. Wo sich die Ziffer ändern würde, berechnet er, um wie viel das Zuständigkeitsneuron hinter dem bisherigen Gewinner liegen müsste. Die strengste dieser Grenzen bestimmt einen neuen, nach unten gerundeten Bias. Danach müssen alle 450 bisherigen Vorschläge erhalten sein. Eine falsche frühere Antwort kann so ebenfalls geschützt werden. Das Verfahren ändert ausschließlich den importierten Kopf und prüft das fertige Ergebnis. Wenn sich keine Antwort ändert, übernimmt es die Kennung unverändert.

Die Kontrollbeispiele stammen aus dem eigenen Lernen des Empfängers, ohne Angaben zur richtigen Ziffer bei der Kalibrierung. Ihre gemeinsame Matrix umfasst 450 × 480 × 8 = 1.728.000 Byte in FP64. Davon entfallen 768.000 Byte auf die zusätzlichen 200 Aufnahmen. Das ist lokaler Bedarf bei der Übernahme. Die 5.232 Übertragungsbytes schließen kein solches Gedächtnis ein. Nach der Kalibrierung braucht der Laufzeitpfad die Matrix nicht. Für längerfristiges Lernen wäre ihre Aufbewahrung eine eigene Entscheidung über Speicher und Privatsphäre.

| Versatz und Verfahren | Alte Treffer / verloren | Frühere neue Treffer / verloren | Dritte Stimme gewonnen / verloren | Netto dritte | Erhalt des direkten Nettogewinns |
|---|---:|---:|---:|---:|---:|
| 600 direkt | 5.860 / 1 | 6.761 / 52 | 425 / 24 | +401 | 100 % |
| 600 geschützt | 5.860 / 1 | 6.794 / 12 | 378 / 19 | +359 | 89,5 % |
| 700 direkt | 5.858 / 1 | 6.769 / 29 | 284 / 17 | +267 | 100 % |
| 700 geschützt | 5.857 / 1 | 6.785 / 11 | 264 / 17 | +247 | 92,5 % |

Alle Angaben relativ zum jeweiligen Empfänger vor Import. Je Reihe 6.000 alte, 8.000 früher erworbene und 4.000 dritte Entscheidungen. Bei 600 waren alle direkten Ergebnisse einschließlich Modellprüfsummen identisch zum vorigen Versuch. Bei 700 wechselten die Auslosungen. Die sechs Stimmen blieben dieselben. Die Endprüfung fließt in keine Aufnahmeentscheidung ein.

In 20 Linien bei Versatz 600 entstanden 14 übertragbare Köpfe. Fünf Schwellen änderten sich wegen 26 abweichender Reserveantworten. Bei 700 waren es 15 Köpfe, sieben Schwellen und 17 Abweichungen. Die Lernenden benötigten 538 bzw. 585 simulierte Auskünfte. Weder Import noch Kalibrierung benötigten weitere. Bei 700 wären maximal sieben frühere Verluste erlaubt gewesen. Elf sind vier zu viel. Zusätzliche spätere Stimmen sind kein Teil dieses Versuchs.

### Prüfung

Der Lauf mit zwei Arbeitern dauerte 18,092 Sekunden, mit verändertem Python-Hashstart 16,984 Sekunden mit identischer Datei. Jeder neue Stand wurde ohne Lehrmaterial im isolierten Prozess geprüft. Die Rücknahme stellte die Empfängerbytes wieder her. Ein direkter CLI-Import der zweiten Linie bei 600 beseitigte die eine abweichende Reserveentscheidung durch eine Bias-Verschiebung von rund 0,049. Grenztests prüfen konkurrierende Gewinner, Identität ohne Konflikt, ungültige Daten und angehängte Dateiinhalte. Die Grenze schützt nur die gesehenen Reservetöne. Ein Vorschlag für die nächste Prüfung ist die gezielte Auswahl früherer Konfliktfälle mit begrenztem Speicher, verglichen mit zufälliger Reserve gleicher Größe.
