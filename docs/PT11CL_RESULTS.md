# PT11CL und CM · Wann passt der übernommene Kern?

**Drei gezielte Antworten genügen, um einen bekannt passenden Kern anzuschließen. Vier bis sechs Antworten genügen in diesem Versuch, um zusätzlich jede andere deterministische Übergangsfunktion derselben Schnittstelle auszuschließen.** Inferenz und Korrekturen laufen danach im Empfänger ohne Spender. Die Kosten der Sicherheit sind erheblich. Wir können alle Alternativen nur in einem sehr kleinen Raum aufzählen.

[CL-Plan](PT11CL_PLAN.md) · [CL-Daten](evidence/pt11/align11cl/align.json) · [CM-Plan](PT11CM_PLAN.md) · [CM-Daten](evidence/pt11/audit11cm/audit.json) · [Gemeinsamer Lauf](evidence/pt11/transfer11cm/transfer.json) · [Nachbau](COURSE11CF.md)

## CL · Anschluss ohne bekannte Zuordnung

Der Empfänger kennt vier Zustände und zwei Befehle. Er kennt die jeweiligen Bedeutungen im Spendernetz nicht. [CG](PT11CG_RESULTS.md) setzte diese Zuordnung voraus. Jetzt schätzt der Empfänger sie über beobachtbare Folgewirkungen. Beide Seiten nutzen weiterhin dieselben Typen von Eingängen und Ausgängen. In dieser Versuchsreihe variieren nur die Bezeichner und die Empfängerfakten.

1. Im [Suchverfahren](../src/vibeweights/align11cl.py) wird der geladene Kern auf den acht Eingaben ausgewertet. Daraus ergeben sich für alle 24 Zustands- und zwei Befehlszuordnungen 48 Hypothesen. Die dazugehörigen 112 Fragen enthalten einen Anfangswert und jeweils zwei, drei oder vier Befehle.
2. Die nächste Frage trennt die noch möglichen Kandidaten im Erwartungswert möglichst gleichmäßig. Die Umgebung liefert jeweils nur die Endposition. Sie gibt keine inneren Übergänge und keine Symbolzuordnung preis. Jeder Kandidat hat dieselbe anfängliche Gewichtung.
3. Der Empfänger ordnet die Eingangszeilen des übernommenen Kerns und die Ausgänge einschließlich Bias gemäß der ermittelten Zuordnung um. Eigene Fakten und verborgene Gewichte bleiben erhalten. Es gibt keine Gradienten für die Übergänge. Hier ist ein neuer Parameterstand entstanden. Die Hilfstabelle wird bei der späteren Inferenz nicht gebraucht.
4. Eine vom Suchverfahren getrennte [Prüfung](../scripts/align11cl.py) wertet alle acht einzelnen Übergänge aus. Nach Neustart werden je Orientierung 128 Fahrten mit je 57 Schritten vollständig verglichen. Diese zusätzlichen Prüfkosten werden bei der Fragezahl der Suche nicht mitgezählt. Alle 48 Varianten verwenden denselben gespeicherten Kern.

| Vergleich | Ergebnis |
|---|---|
| Aktive Wahl | 48/48 korrekte Zuordnungen mit je drei Antworten. Mit zwei Antworten ließen sich höchstens 16 Möglichkeiten unterscheiden. |
| Zufällige Fragen, maximal vier je Fall | 32/48 korrekte Zuordnungen mit insgesamt 176 Antworten. Ein Zufallsverlauf je Variante. |
| Unveränderte Verdrahtung | 96/384 richtige Übergänge und 128/6.144 vollständige Fahrten. |
| Neu verdrahtetes Netz | 384/384 und 6.144/6.144. Ein aus demselben Spender ausgelesener Tisch erreicht exakt dieselbe Leistung. |
| Lokaler Empfänger ohne Spender mit denselben drei Antworten | Je Fall bleiben 376 bis 3.536 von 65.536 möglichen Übergangstabellen übrig. Kein einzelner Übergang ist dadurch eindeutig. |
| Zusätzliche Annahme der Umkehrbarkeit | Je Fall bleiben 2 bis 22 von 576 Tabellen übrig. Diese Unsicherheit sagt nichts über die Güte einer geratenen Lösung. |

Die eigene Wissenslücke betrifft hier die Zuordnung eines bereits gelernten endlichen Verfahrens. Die erfolgreiche Anpassung beruht auf einer starken Vorannahme über dessen Form. Sie misst keinen Vorteil des neuronalen Speichers gegenüber der Tabelle.

**Gezielte Widerlegung.** Ändert man in jeder Variante genau einen der acht Übergänge auf einen der drei anderen Endwerte, gibt es 1.152 Fälle. In 144 blieb die Zuordnung offen. In **1.008** war sie eindeutig und falsch. Alle wären bei einer separaten Prüfung sämtlicher acht Schritte aufgefallen. Beispiel und unabhängig konstruierter zweiter Kern stehen in den [CL-Tests](../tests/test_align11cl.py). Eine bloß passende Zuordnung reicht für eine verlässliche Übernahme nicht aus.

## CM · Gegenfragen vor der Übernahme

Der [Prüfer](../src/vibeweights/audit11cm.py) legt die erste Hypothese neben sämtliche Tabellen, die mit den bereits beobachteten Antworten vereinbar sind. Er wählt die Frage, bei der möglichst wenige Alternativen denselben Endwert vorhersagen wie der Kandidat. Eine widersprechende Antwort stoppt die Übernahme. Bleiben nach acht Antworten Alternativen übrig, verweigert er die Übernahme ebenfalls. Ein schreibgeschützter Katalog mit 7.340.032 Endwerten in ebenso vielen Bytes dient nur der Prüfung. Temporäre Arrays, Modell und Python-Speicher kommen hinzu.

| Prüfung | Ergebnis |
|---|---:|
| Passende Umkodierungen | 48 von 48 angenommen |
| Davon mit vier, fünf und sechs Antworten | 3, 39 und 6 |
| Widerspruch bei den zuvor unbemerkt falschen Übernahmen | 1.008 von 1.008 erkannt |
| Andere Funktionen der vollen Schnittstelle | 65.488 von 65.488 abgewiesen |
| Davon ohne eindeutigen Vorschlag bzw. durch Gegenbeispiel | 15.360 bzw. 50.128 |

Die [Auswertung](../scripts/audit11cm.py) durchläuft alle Antwortpfade. Maschinen mit identischen Antworten werden bis zur nächsten Unterscheidung zusammengefasst. Ein [unabhängiger Test](../tests/test_audit11cm.py) kontrolliert alle Katalogwerte, genau einen Besuch je Maschine, die angenommenen Gewichte und sämtliche Ablehnungen. Die 1.152 gezielten Fälle sind in der Gesamtheit der anderen Funktionen enthalten. Ihre Anzahl nicht hinzuaddieren.

Für alle 48 Übernahmen zusammen stehen **243 Antworten und 645 ausgeführte Befehle** dem vollständigen lokalen Aufbau aus 384 Einzelantworten und 384 Befehlen gegenüber. Das sind 36,7 % weniger Antworten und 68,0 % mehr Befehle. Die Gegenprüfung benötigt dazu den Katalog. Sobald die Antworten nur eine einzige Tabelle zulassen, könnte auch ein lokaler Lerner aus genau diesen Antworten die Funktion rekonstruieren. Der Spender beeinflusst hier, welche Fragen gewählt werden. Eine allgemein überlegene Lernökonomie ist offen.

## Gemeinsamer Lauf ohne Spender

Das [Beispiel](../scripts/transfer11cm.py) verbindet den abgeglichenen Kern und eigene Fakten, stellt dann sieben veränderte Annahmen mit den [Paarproben aus CK](PT11CJ_RESULTS.md) fest und korrigiert nur die zugehörigen Eingangszeilen. Die Auswertung wiederholt dieselbe Auslosung der Fakten, Änderungen und 128 Fahrten in allen 48 Orientierungen. Die Phase nach der Übernahme braucht 32 weitere Endwerte. Vor der Korrektur war kein Verlauf vollständig richtig. Nach Neustart mit ausschließlich der neuen Gewichtsdatei gelangen 6.144 von 6.144 vollständigen Verläufen der Länge 27. Alle Rücknahmen stellten die Ausgangsdatei wieder her. [Integrationstest](../tests/test_transfer11cm.py)

Die Trennung von 65.536 Funktionen gilt nur für eine ehrliche, stationäre Umgebung mit vollständig beobachtbaren vier Zuständen, zwei Operationen und keinem verborgenen Gedächtnis. Ein Sprachmodell verletzt diese Voraussetzungen. Der nächste übertragbare Baustein ist die Wahl einer besonders aussagekräftigen Gegenfrage. Für offene Sprache bleibt ein unvollständiges Prüfverfahren mit messbarem Restrisiko. Ein unabhängiger Quellenvergleich und ein sicherer Verzicht auf die Übernahme sind dort unverzichtbar.
