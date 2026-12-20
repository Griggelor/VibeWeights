# PT06V · Sprachmuster bei wechselnder Form

20. Dezember 2026 · [Vorabplan](PT06V_PLAN.md) · [Mechanismen und soziale Laufzeit](PT06M_MECHANISMS.md) · [Ausgangsstand PT06L/G](HANDOFF_PT06L.md)

**Im dritten neuen Bestand wurden 24 von 32 Eingaben nach unterschiedlich formulierten Beobachtungen exakt verarbeitet.** Die vorab verlangten 75 % pro Kategorie sind verfehlt. Bei der separaten Prüfung neuer Fragekombinationen ist die vorab festgelegte Bedingung erfüllt. Keine Freigabe für allgemeines Sprachverständnis.

## Lernverfahren

Der [Entwicklungsdialog](../src/vibeweights/variants06v.py) vergleicht neue Äußerungen mit tatsächlich bestätigten Adressen und Werten der acht Basisrelationen. Er bindet die Namen an alle belegbaren Rollen. Nur wenn beide Beobachtungen genau eine gemeinsame kompatible Interpretation haben, wird eine Vorschau angeboten. Die erste Beobachtung der Prüfung ist durch einen zweiten passenden Fakt absichtlich mehrdeutig. Die zweite Situation schränkt die Alternativen ein. Bei Fragen wird pro Demonstration die bekannte Antwort mitgeteilt. Keine Übersetzung oder Rollenmarkierung wird an das Lernverfahren weitergegeben.

Die Prüfung bezieht unter anderem Artikel, trennende Satzzeichen, eine begrenzte Menge von Wortendungen und Genitivgruppen ein. Diese Vergleichsregeln sind vorgegeben. Die Instanzen der Satzformen werden anhand des Wissens gelernt. Vor der Bestätigung werden beide Formen gezeigt. Die Anwendung verlangt anschließend den gelernten Wortlaut mit austauschbaren Namen oder eine belegte Kombination. Die Vergleiche bei der Vorführung sind keine automatische allgemeine Erkennung deutscher Flexion. Das Profil erhält ein eigenes Format. PT06L-Dateien behalten ihren bisherigen Decoder.

## Drei getrennte Versuche

| Neuer Bestand | Wortstellung | Satzzeichen | Artikel | Flexion | Gesamt | Falsche Deutungen |
|---|---:|---:|---:|---:|---:|---:|
| [A](evidence/pt06v/first.json) | 8/8 | 0/8 | 8/8 | 0/8 | 16/32 | 0 |
| [B](evidence/pt06v/second.json) | 6/8 | 8/8 | 8/8 | 0/8 | 22/32 | 0 |
| [C](evidence/pt06v/third.json) | 4/8 | 8/8 | 4/8 | 8/8 | 24/32 | 0 |

Jede Reihe hat andere Aufgaben. Die drei Werte sind keine Lernkurve am selben Test. Die ältere Beobachtungsmethode PT06G löst in jeder dieser Prüfungen 0/32. In C waren alle 16 Fragen und 8 von 16 Aussagen richtig. Bei acht Aussagen erfolgte keine Deutung. Der Stellungswechsel ging in zwei Familien mit einem Wechsel von „Für … gilt“ zu „In …“ einher. Zwei weitere Familien ergänzten neben dem Artikelwechsel „namens“. Diese zusätzlichen Änderungen liegen außerhalb der belegten Kombinationen. C prüft daher auch zusammengesetzte Veränderungen. Die Fälle wurden nicht nachträglich entfernt.

Im dritten Versuch folgen 24/32 Deutungen auch einer Vertauschung der Rollen ausschließlich im Vorwissen. Dies sind dieselben Texte. Die übrigen acht bleiben offen. Die Kontrollen für leeres, fehlendes oder konkurrierendes Wissen, Ablehnung, Bestätigung und Reihenfolge sind jeweils für 32/32 Konstellationen erfüllt. Darin sind Enthaltungen enthalten. Bei jedem Fall wird nach dem Laden die Bedeutung und die tatsächliche Wirkung überprüft. Bei neuen Aussagen wird der vollständige Faktenstand verglichen, bei Fragen die Antwort auf den zuvor separat gesetzten Testfakt.

### Nicht gezeigte Fragekombinationen

- [Bestand B](evidence/pt06v/questions_b06v.json) prüft eine Umstellung und einen Wortwechsel an anderer Stelle. 8/8 beim bisherigen und beim neuen Lerner. Kein belegter Zugewinn.
- [Bestand C](evidence/pt06v/questions_c06v.json) verändert ein Wort **innerhalb** der verschobenen Gruppe, wobei sich auch die Zeichensetzung ändert. 8/8 beim neuen Lerner, 0/8 bei PT06L und 0/8 bei ausschließlich direkt gespeicherten Mustern. Die neue Regel verfolgt den eindeutig zuzuordnenden Austausch bis in die gezeigte neue Stellung. Die dortige Zeichensetzung bleibt erhalten.
- In beiden Beständen wurden 8/8 Namensübertragungen korrekt verarbeitet, 8/8 unzulässige Eingaben blieben ohne Wirkung und 0/4 völlig neue Konstruktionen wurden erschlossen. Ein Zugriff auf beliebige freie Sprache lässt sich daraus nicht ableiten.
- Bei einer Wiederholung der früheren PT06L-Prüfungen gelingen 42/42 bekannte Kombinationen einschließlich der zwei früher verfehlten Fragen. Alle 48 Transferfälle gelingen. 76/76 unzulässige Eingaben bleiben wirkungslos und 18/18 neue Formen unbeantwortet. Beim abschließenden Stand werden in den nun bekannten Varianten A und B 32/32 und 30/32 erreicht. Diese Wiederholungen sind keine neue Blindprüfung.

[Fehleranalyse A und verworfener Fragensatz](PT06V_SECOND.md) · [Fehleranalyse B und Entscheidungen für C](PT06V_THIRD.md) · [Eingaben A](evidence/pt06v/variants06v.json) · [Eingaben B](evidence/pt06v/variants_b06v.json) · [Eingaben C](evidence/pt06v/variants_c06v.json) · [eingefrorener Stand C](https://github.com/Griggelor/VibeWeights/commit/255e168cb69e6c17a39a0b2471a86171a6623c64)

Die Materialerstellung und die Entwicklung lagen bei getrennten Agenten im selben Arbeitsbereich. Der Lerner war jeweils vor der Einsicht der Entwicklungsseite in die neuen Inhalte festgeschrieben. Es handelt sich um kleine künstliche Serien mit verwandten Strukturen. Die Grenzen der Kategorien sind nicht immer trennscharf. Es gibt keine unabhängige externe Begutachtung.

## Entwicklungseinstieg

Im installierten Projekt oder mit `src` im Python-Suchpfad ausführen. Für den lokalen Unterricht genügt Python ohne weitere Bibliotheken. Das folgende Beispiel demonstriert den Variantenunterricht in einem einzigen Profil. Der separate Netzwerkversuch verwendet zwei Profile.

```sh
python -m vibeweights.variants06v --save sitzung-v.json
```

```text
In Nord trägt Paket Mira das Zeichen Stern.
Ja
In Süd trägt Paket Jona das Zeichen Mond.
Ja
Beobachtung mit Antwort Stern: Welche Marke trägt die Sendung Mira im Gebiet Nord?
Beobachtung mit Antwort Mond: Im Gebiet Süd, welche Marke trägt die Sendung Jona?
Ja
In Tal trägt Paket Mara das Zeichen Kreis.
Ja
Welche Marke trägt die Sendung Mara im Gebiet Tal?
Ende
```

Die letzte Frage ergibt **Kreis**. `--model sitzung-v.json` öffnet nur lesend. `--resume sitzung-v.json --save weitere.json` setzt den Unterricht in einer neuen Datei fort. Die [Speichergrenzen und Datenschutzangaben](HANDOFF_PT06L.md) gelten weiter. Ein Bestätigungsentwurf wird nicht gespeichert. Das Profil ist unverschlüsselt. Keine Nutzerstände einchecken.

```sh
python scripts/trial_variants06v.py
python -m unittest discover -s tests -p "*06[lv].py"
```

Der [Auswerter](../scripts/trial_variants06v.py) liefert bei der dokumentierten verfehlten Gesamtschwelle Exitcode 1. Der [Regressionstest](../tests/test_variants06v.py) prüft das vollständige strukturierte Ergebnis, den negativen Variantenbefund und den positiven Befund der kombinierten Fragen. Frühere Versuche sind am jeweiligen Commit mit den archivierten Eingaben nachvollziehbar. Nächste Lernfrage ist eine gezielte Rückfrage bei unzureichender struktureller Übereinstimmung. Eine zweite, kontrastierende Vorführung derselben unbekannten Form soll ihre Rollen bestätigen oder widerlegen. Die soziale Auswahl braucht zusätzlich wechselnde Themen und konkurrierende Partner.
