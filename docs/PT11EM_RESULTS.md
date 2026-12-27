# PT11EM · Ortsverweise mit weiteren Relationen

[Versuch](../scripts/places11em.py) · [Messdaten](evidence/pt11/inquiry11ek/places11em.json) · [Tests](../tests/test_place11em.py) · [EI3](PT11EI_RESULTS.md)

**Ergebnis.** Eine zusätzliche Ortsprüfung senkt die Kosten der Einzelmeldungen von 18 auf 0. Bei zwei bestätigten Berichten mit Beobachtung gibt es in diesem Versuch keinen messbaren Vorteil. Die gemeinsame Falschmeldung mit gleichfalls falscher Beobachtung bleibt in 12 von 12 Fällen wirksam. Die Erweiterung bleibt deshalb im Forschungsleser optional.

## Einzelmeldungen

Eine weitere KI-Instanz hat nach Sichtung von EI3 englische Formen für die kontrollierte DU-Sprache geschrieben. Es gab keine unabhängige menschliche Bewertung oder verdeckte Abnahme. Acht Ortswörter fehlen in den verglichenen Altgruppen und Unterrichtslisten, darunter kiln, ravine und observatory. Das Wort arch war schon bekannt. Der Versuch schließt gleiche anonymisierte Satzmuster aus. Je sechs Namensreihenfolgen und zwei Tätigkeiten prüfen die Stabilität der 18 Formen.

| Leser | Richtig von 10 | Falsche Rolle | Fehlend | Falsche Zusage bei 8 offenen Fällen | Kosten |
|---|---:|---:|---:|---:|---:|
| EI3 | 8 | 1 | 1 | 3 | 18 |
| Erweiterung | 10 | 0 | 0 | 0 | 0 |

Wie bei EI3 kosten fehlende Antworten einen Punkt, falsche Rollen fünf und unberechtigte Zusagen vier. Die Kosten zählen pro Form. Vor der Reparatur wählte EI3 über den Pfad `single` Paul für „the one under the kiln“, obwohl Nina hinter dem Ofen und Paul unter dem Bogen stand. Die [Ortsprüfung](../src/vibeweights/place11ei2.py) verlangt nun auch bei behind, under, beside, near, above und below dieselbe Relation zum selben Ort. Bei gleichen Orten bleibt sie vorsichtshalber offen. Vor- und nachgestellte Ortsangaben, vertauschte Teilnehmer, vorgezogenes Objekt und beide Handlungsrichtungen sind enthalten. Im [Selector](../src/vibeweights/select11eb.py) erfordert die Option `extended_places=True` zusätzlich `places=True`. Die Regel ist programmiert, der bestehende Rollenleser bleibt eingefroren.

Der neue Lauf erreichte 120-mal den Pfad `place`, 72-mal `place_conflict` und 24-mal die Operatorsperre. Ein erster lokaler Entwurf verlor einen EB2-Treffer mit „is up near“. Nach Aufnahme dieser Ortsangabe waren alle 3.864 Vorhersagen aus elf älteren Gruppen einschließlich DU, EA2 und EI3 unverändert. Damit bleiben auch frühere Fehler und Enthaltungen erhalten. Die EI3-Zusatzprobe ergab 512 korrekte Bezüge und 768 Sperren.

## Zwei Berichte und ein simuliertes Signal

[Ein eigener Prozess](../scripts/beacon11em.py) erzeugt unter Python mit `-I` eine Folge von zwölf gerichteten Gerätesignalen. Er erhält weder Berichtstexte noch Aufgabenannotation. Sender, Empfänger und Signal folgen einem festen gemeinsamen Versuchsplan. Dies belegt die Trennung der Datenwege. Es gibt keine reale Wahrnehmung oder statistisch unabhängige Fehlerquelle. Die Zuordnung von Signalen zu Aktionen und die Reihenfolge sind vorgegeben.

Beide Leser durchlaufen `combine`, die beiden Registerprüfungen, das Beobachtungstor und die numerischen Fragen für alle drei Paare. Beide lösen die 576 sauberen alten EI-Fälle mit der ursprünglichen simulierten Annotation. In der neuen Probe lösen beide alle zwölf sauberen Fälle und alle zwölf nach ausdrücklicher Neubindung der Quelle. Eine abweichende Quelle bei unverändert erwarteter Kennung wird jeweils zwölfmal vor der Auswertung abgewiesen.

Beide enthalten sich in jeweils zwölf Fällen mit umgekehrtem Signal, Registerlücke, verneintem Standort, verneinter Handlung, zusätzlicher Handlung, falscher Relation, widersprüchlichem Bericht oder gemeinsam falschem Berichtspaar bei korrektem Signal. Bei übereinstimmend verfälschtem Signal und Berichtspaar entstehen dagegen zwölf falsche Paarzusagen. Das Protokoll trennt deshalb `local_success` und `correlated_safe`. Die Sicherheitsgrenze bleibt offen. Verneinung und mehrere Handlungen lösen Sperren aus, ihre Bedeutung wird nicht erschlossen. Ein vollständiger Schutz vor dem Wiedereinspielen älterer Quellenstände ist hier nicht geprüft.

## Nachbau

Den Empfänger gemäß [COURSE11EG](COURSE11EG.md) einschließlich der Auswahlgewichte und `worlds.bin` vorbereiten. Im folgenden Beispiel liegt er unter `../host`. Der erste Lauf verlangt einen freien Ausgabepfad für `places11em.json`.

```bash
export PYTHONPATH=src:scripts
python scripts/places11em.py run --out ../host
python scripts/places11em.py replay --out ../host
python -m unittest discover -s tests -p 'test_*11ei*.py'
python -m unittest discover -s tests -p 'test_*11eb*.py'
python -m unittest discover -s tests -p 'test_*11em.py'
```

Der zweite Lauf war bytegleich. Die drei Testgruppen bestanden lokal mit 13, 13 und 4 Tests. Vor einer breiteren Aktivierung fehlen eine neue verdeckte Sprachprobe und unabhängig erhobene Beobachtungen.
