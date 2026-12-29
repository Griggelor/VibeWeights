# PT11GL · Wie viel Vergangenheit braucht die Quellenwahl?

[Vorabplan](PT11GL_PLAN.md) · [Lernregel](../src/vibeweights/adapt11gl.py) · [Versuch](../scripts/adapt11gl.py) · [Daten](evidence/pt11/social11gf/adapt11gl.json) · [Nachrechnung](evidence/pt11/social11gf/verify_gl.py)

**Das laufende Abwerten älterer Beobachtungen verliert bei verdecktem Wechsel 202 Punkte gegen die unveränderte Schätzung. Bei stabiler Qualität verliert es 3.974 Punkte.** Nach sechs Abschnitten seit dem Wechsel liegt die laufende Anpassung vorn. Die Gewinne kommen zu spät, um die anfänglichen Verluste und die schwächere stabile Phase zu decken. Kein Wechsel des Standards.

## Gepaartes Experiment

Der Projektinitiator verlangt autonomes Lernen aus späteren eigenen Folgen. ChatGPT hat die zwei Umgebungen und die Vergleichsregeln entworfen. Als Vorwissen dienen nur die 929 Unterrichtsfälle aus [GF](PT11GF_RESULTS.md). Die neuen Urteile und Häufigkeiten entstehen pro Arm aus dessen tatsächlich gewählten Handlungen. Der Simulator liefert je Abschnitt 24 Fälle und je Fall höchstens eine bezahlte Zusatzstimme. Die ursprüngliche Gültigkeit sowie die spätere Nachfrage werden nach zwei Abschnitten freigegeben. Die letzten zwei Rückmeldungsblöcke bleiben bis zum Ende ausstehend.

32 Starts von 1200 bis 1231 mit je 32 Abschnitten. Je Welt 24.576 Fälle und 153.570 Anwendungen. Die beiden Welten teilen Zufallsziehungen und Zeitfenster. Im Wechselverlauf tauschen die ersten beiden Stimmen verdeckt ihre Fehlerraten von 6 und 31 Prozent. Die dritte Quelle wechselt von 5,5 auf 34 Prozent Fehler und die eigene von 6 auf 2,5 Prozent. Die weiteren GF-Störungen gelten weiterhin. Nach neun bis dreizehn betroffenen Abschnitten kehren die ursprünglichen Werte zurück. Die Lernenden erhalten weder Zeitpunkt noch Kennung der Welt. Die Fälle hier sind simuliert. Die Prüfung umfasst keine neuen Ratskopien.

- **Abklingend** gewichtet die letzten elf geschlossenen Abschnitte vom neuesten zum ältesten mit 32, 24, 18, 14, 10, 8, 6, 4, 3, 2 und 1. Dazu kommen die GF-Beobachtungen mit einfachem Gewicht.
- **Kumuliert** erhält dieselbe Ausgangsbasis und jede weitere Beobachtung mit Gewicht vier. Das kurze Fenster gibt jedem der letzten vier Abschnitte Gewicht 32. Die eingefrorene Regel und die Kontrolle ohne Kauf bleiben auf dem Lernstand aus GF.
- **Einfache Schätzung** lernt aus vier zurückliegenden Blöcken direkt Verfügbarkeit, mittlere Nachfrage, Gültigkeitsanteil und Trefferquote je Quelle. Sie nimmt unabhängige symmetrische Fehler an. Sie verwendet denselben Budgetoptimierer. Die anderen Regeln berücksichtigen auch den Risikohinweis und die Art der Ersturteile.

## Ergebnisse

Je Fehler vier Punkte Abzug, dazu die tatsächlichen Ausgaben. Die berechneten Differenzen, die Werte nach Weglassen der zwei stärksten Startvorteile und die Startsiege beziehen sich auf die abklingende Regel im Wechselverlauf.

| Lernregel | Netto stabil | Netto Wechsel | Richtig | Falsch | Preis | Differenz | Ohne zwei | Siege / Niederlagen |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Abklingend | 92.078 | 82.986 | 113.917 | 5.978 | 7.019 | – | – | – |
| Kumuliert | 95.442 | 83.296 | 112.473 | 5.382 | 7.649 | −310 | −607 | 15 / 17 |
| Eingefroren | 96.052 | 83.188 | 109.957 | 5.159 | 6.133 | −202 | −658 | 13 / 19 |
| Einfache Schätzung | 90.688 | 82.237 | 107.133 | 5.374 | 3.400 | +749 | +250 | 17 / 15 |
| Vier Abschnitte | 89.459 | 81.561 | 113.915 | 6.464 | 6.498 | +1.425 | +1.064 | 20 / 12 |
| Ohne Kauf | 91.015 | 76.435 | 98.511 | 5.519 | 0 | +6.551 | +5.642 | 29 / 3 |

Im Wechselverlauf gegenüber eingefrorener Wahl 7.555 neu gewonnene und 3.595 verlorene Treffer, 819 zusätzliche Fehler und 886 zusätzliche Kostenpunkte. In der stabilen Welt 3.056 gewonnene und 2.502 verlorene Treffer sowie 1.221 zusätzliche Fehler bei 356 eingesparten Punkten. Die Gewichtung der Fehler entscheidet mit. Bei Fehlerpreis zwei gewinnt die abklingende Regel im Wechselverlauf 1.436 Punkte gegen die eingefrorene, bei Preis acht verliert sie 3.478.

| Abschnitt im Wechselverlauf | Abklingend | Eingefroren | Abstand |
|---|---:|---:|---:|
| Vor der ersten Änderung | 20.062 | 20.785 | −723 |
| Erste zwei nach Änderung oder Rückkehr | 8.416 | 10.250 | −1.834 |
| Danach vier weitere | 18.231 | 18.326 | −95 |
| Ab dem siebten | 36.277 | 33.827 | +2.450 |

Die Gruppen unterscheiden sich in der Dauer. Der Vergleich gilt innerhalb einer Zeile. Wechsel und Rückkehr werden anhand des verborgenen Zeitpunkts erst bei der Auswertung zusammengefasst. Die Dauer bis zur Verbesserung eines individuellen Falls ist damit nicht bestimmt. Als nächster Versuch bietet sich eine unsicherheitsabhängige Gewichtung an, die die stabilen Phasen schützt. Keine Aktivierung.

## Nachbau und Grenzen

Mit den [Umgebungsvariablen aus GF](PT11GF_RESULTS.md#gegenprüfung-und-nachbau) im Repository ausführen.

```sh
python -B -W error -m unittest test_adapt11gl
python -B -W error scripts/adapt11gl.py | cmp docs/evidence/pt11/social11gf/adapt11gl.json -
python -I -B -W error docs/evidence/pt11/social11gf/verify_gl.py
```

Die [Tests](../tests/test_adapt11gl.py) verfolgen die Übergabe an jeden Arm, überprüfen den Ablauf der elf historischen Gewichte und trennen Gewinne und Verluste bei gleich großen Treffermengen auf verschiedenen Anwendungen. Die Standardbibliotheksprüfung rekonstruiert aus den 929 GF-Lernfällen und den Startnummern alle 294.912 Entscheidungen, die jeweiligen Rückmeldungsfolgen und Anwendungsmengen. Sie rechnet die einfache Kontrolle mit exakten Brüchen nach. Beide Verfahren beruhen auf derselben simulierten Aufgabenfamilie. Keine Änderung der Population oder des Weltbildkerns.

Der zweite vollständige Lauf mit Hashstart 77 erzeugte in 13,180 s erneut alle 30.343 Byte der archivierten Messung. Die separate Nachrechnung benötigte regulär 21,167 s und mit `-O` 23,410 s. [Gemeinsamer Testnachweis](PT11GF_RESULTS.md#gegenprüfung-und-nachbau).
