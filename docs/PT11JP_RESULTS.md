# PT11JP · Welche englische Anfrage zuerst klären?

[Vorabplan](PT11JP_PLAN.md) · [Festlegung 3cc4540](https://github.com/Griggelor/VibeWeights/commit/3cc4540) · [Lernregel](../src/vibeweights/active11jp.py) · [Lauf](../scripts/active11jp.py) · [Tests](../tests/test_active11jp.py) · [Messdaten](evidence/pt11/transfer11ji/jp.json)

**Die gewichtete Abdeckung entdeckt neue Anliegen früher als die Wahl nach kleinstem Abstand. Nach 45 Fragen hat die einfache Abstandsregel mehr Treffer.** Der vorab geforderte Vorteil gegenüber allen Kontrollen ist damit verfehlt. Gegen Zufall gewinnt die gewichtete Abdeckung 391 richtige Antworten, davon 234 auf neu hinzugelernten Anliegen. Kein Übergang in die aktive Population.

## JP.1–4 · Was der Empfänger weiß

Für jedes der zehn Themen von CLINC150 werden acht Schulen ausgelost. Gleiche Prüfungen in mehreren Schulen sind abhängig. Umfang und [gemeinsame Aufbereitung](PT11JO_PLAN.md) sind vorgegeben. Der Versuchsaufbau kennt die 15 Anliegen eines Themas und lässt zunächst fünf davon aus. Die Auslosung zieht innerhalb der ersten 93 bereinigten Trainingsanfragen pro Anliegen. Pro bekannter Klasse kosten drei Anfangsanfragen zusammen 30 Einheiten je Schule. Im gemischten Vorrat liegen anschließend je acht weitere Anfragen aller 15 Klassen. Die Lernregel sieht deren Vektoren und erhält nur für eine tatsächlich gewählte Anfrage die richtige Kennung. Sie kennt die Kennungen und Klassenhäufigkeiten des Vorrats vorab nicht.

Der Empfänger addiert die eigenen Merkmalsvektoren je beobachtetem Anliegen. Die auf Länge 1.024 gerundeten Richtungen bilden seinen Klassifikator. Leere Richtungen dürfen nicht gewinnen. Es zählt das größte Skalarprodukt, bei Gleichstand die kleinste bekannte Kennung. Vor jedem Empfang hält der Empfänger seine bisherige Vorhersage fest. Die Antwort aktualisiert eine Richtung. Ein neues Anliegen ist entdeckt, sobald eine bezahlte Anfrage dieser Klasse beantwortet wurde. Die Prüfung umfasst davon getrennt acht weitere Anfragen je Klasse an den bereinigten Testpositionen 8 bis vor 16. Kein Lernen aus der Prüfung.

## JP.5–8 · Entdeckung und richtige Zuordnung

Jede offene Anfrage hat eine bisher beste Ähnlichkeit zu einem gelehrten Beispiel. Für eine mögliche neue Frage berechnet der Empfänger, wie stark sich diese Ähnlichkeit für alle offenen Anfragen einschließlich der Frage selbst verbessern würde. Der Hauptkandidat gewichtet jeden positiven Zuwachs mit der Unsicherheit der betroffenen Anfrage. Sie entspricht eins minus dem auf 0 bis 1 begrenzten Abstand der beiden höchsten Klassensignale in Einheiten von 1.024². Die Auswahlformel ist vorgegeben. Die Richtungen, die Abstände und die bisherigen Fehler entstehen im eigenen Unterricht.

80 Schulen mit je 120 Prüfungen, zusammen 3.200 Anwendungen auf neuen und 6.400 auf anfangs bekannten Anliegen. Anfangs 4.342 richtige Antworten, alle in den bekannten Klassen. Die ersten drei Zahlenspalten zeigen die Gesamtzahl richtiger Antworten nach weiteren bezahlten Fragen. Die übrigen Spalten beziehen sich auf den letzten Stand. Verlust zählt Antworten, die anfangs richtig und zuletzt falsch waren.

| Auswahl | 15 Fragen | 30 Fragen | 45 Fragen | Neu | Bekannt | Verlust | Entdeckt von 400 | Alle fünf von 80 Schulen |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Gewichtete Abdeckung | 5.923 | 6.515 | 6.826 | 2.037 | 4.789 | 375 | 400 | 80 |
| Zufall | 5.313 | 6.007 | 6.435 | 1.803 | 4.632 | 403 | 390 | 70 |
| Kleinster Abstand | 5.723 | 6.459 | 6.910 | 2.113 | 4.797 | 373 | 397 | 77 |
| Geringste Ähnlichkeit zu Beispielen | 5.578 | 6.338 | 6.754 | 1.958 | 4.796 | 348 | 400 | 80 |
| Einfache Abdeckung | 5.947 | 6.445 | 6.783 | 2.018 | 4.765 | 372 | 400 | 80 |
| Schwächstes Klassensignal | 5.611 | 6.433 | 6.805 | 2.011 | 4.794 | 344 | 392 | 73 |
| Höchste eigene Fehlerquote | 5.357 | 6.093 | 6.582 | 1.871 | 4.711 | 388 | 390 | 70 |

Nach 15 Fragen sind bei gewichteter Abdeckung 375 von 400 neuen Anliegen mindestens einmal unterrichtet, gegenüber 337 bei kleinstem Abstand und 264 bei Zufall. Unter den bis zum Ende entdeckten Anliegen liegt der Median der ersten Klärung bei Frage vier, sechs und zehn. Die Auswahl nach kleinstem Abstand löst vor der Rückmeldung nur 1.160 der 3.600 gekauften Fragen richtig, die gewichtete Abdeckung 1.515 und Zufall 2.157. Die Güte auf selbst ausgewählten Fragen ist damit ein anderer Maßstab als die spätere Prüfung.

Gegen Zufall gewinnt die gewichtete Abdeckung neun Themen und verliert eines, sowohl insgesamt als auch bei neuen Anliegen. Ohne die zwei besten Themen bleiben +251 und +141 Treffer. Gegen die einfache Abdeckung bleiben von +43 insgesamt und +19 bei neuen Anliegen noch +11 und +3. Gegen den kleinsten Abstand fehlen 84 und 76, sieben beziehungsweise sechs Themen gehen verloren. Gegen das schwächste Klassensignal verschwindet der kleine Vorsprung ohne die zwei besten Themen ebenfalls.

**Aufwand.** Jeder Weg kostet 2.400 Anfangsantworten und 3.600 Folgeantworten. Zusammen 42.000 Antworten einschließlich der je Vergleich zugerechneten gleichen Anfangsbeispiele. 38.400 Prüfanwendungen pro Weg über alle vier Stände. Das Verfahren setzt verfügbare Merkmale unbeantworteter Anfragen und korrekte bezahlte Auskünfte voraus. Der Vergleich hält die Zahl der Antworten konstant. Rechenarbeit und Speicherbedarf für die gemeinsame Abdeckung sind höher als bei einfacher Rangwahl.

## JP.9–10 · Gegenproben und Grenzen

**Vektordubletten.** Trotz getrennter Tokenfolgen können die Wort- und Zeichenmerkmale nach einer Umordnung gleich sein. Von 1.200 Prüffragen haben neun ein Vektorgegenstück irgendwo im gesamten Trainingsbestand, eine im Entwicklungsbestand und vier eine zweite Entsprechung im Testbestand. Für die strengere Zusatzprüfung alle solchen Fragen entfernen, keine Antworten oder Gewichte ändern. Die nachträgliche Diagnose nutzt die bereits festgehaltenen Prognosen.

| Auswahl | Alle 9.600 | Ohne Trainingsdubletten, 9.528 | Eindeutig, 9.488 | Davon neu, 3.168 |
|---|---:|---:|---:|---:|
| Gewichtet | 6.826 | 6.758 | 6.723 | 2.009 |
| Zufall | 6.435 | 6.374 | 6.342 | 1.781 |
| Kleinster Abstand | 6.910 | 6.843 | 6.814 | 2.086 |
| Geringste Beispielähnlichkeit | 6.754 | 6.688 | 6.652 | 1.928 |
| Einfache Abdeckung | 6.783 | 6.716 | 6.680 | 1.990 |
| Schwächstes Signal | 6.805 | 6.737 | 6.704 | 1.982 |
| Höchste Fehlerquote | 6.582 | 6.517 | 6.486 | 1.844 |

1.186 eindeutige Vektoren bleiben, ohne weitere identische Trainings-, Entwicklungs- oder Prüfvektoren. Ähnliche Bedeutung und gemeinsame Formulierungen sind weiter möglich. Der Befund bleibt bestehen. CLINC150 stellt vorgegebene englische Benutzeranliegen dar. Die thematische Vorzuordnung, die Zahl der Klassen und das Angebot korrekter Auskünfte stehen fest. Der Versuch belegt keine freie Sprachgenerierung, offene Erkennung beliebiger Klassen oder Verarbeitung realer Kundendialoge.

**Nachbau.** Python 3.12.16 und NumPy 2.3.5. Im Ordner `$CLINC` liegen die in JO festgelegten `data_full.json` und `domains.json`. [Nachrechner](evidence/pt11/transfer11ji/verify_jp.py) und [Zusatzdiagnose](evidence/pt11/transfer11ji/report_jp.py) verwenden den unabhängigen JO-Leser. Die Tests kommen ohne diesen Datenbestand aus.

```bash
export PYTHONPATH=src:scripts:tests OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=docs/evidence/pt11/transfer11ji
python -B -W error -m unittest test_active11jp
python -B -O -W error -m unittest test_active11jp
PYTHONHASHSEED=21 python -B -W error scripts/active11jp.py "$CLINC" | cmp - "$d/jp.json"
PYTHONHASHSEED=91 python -B -O -W error scripts/active11jp.py "$CLINC" | cmp - "$d/jp.json"
python -B -I -W error "$d/verify_jp.py" "$d/jp.json" "$CLINC"
python -B -I -W error "$d/report_jp.py" "$d/jp.json" "$CLINC"
```

Zehn Tests in 0,627 s und optimiert in 0,451 s, keine Auslassung oder Warnung. Sieben manipulierte Belege im synthetischen Schulversuch erkannt. Veränderung sämtlicher ungezahlter Kennungen ließ alle gewählten Antworten und Gewichte unverändert. Die erste Aufzeichnung verwendete ein Byte je Prognose vor der Hexdarstellung und brauchte 1.128.012 Bytes. Bei 15 Kennungen genügt eine Hexziffer. Nach Umstellung 859.212 identische Bytes in 19,436 und 22,156 s. Die unabhängige Rekonstruktion bestätigte alle 25.200 Folgeantworten und alle vier Kopfstände in 15,607 s. Zusatzdiagnose 3,632 s. Wandzeiten lokaler Läufe, kein Leistungsbenchmark.

**Folgeversuch.** Auf bisher ungenutzten Anfragen vorab einen Wechsel von früher Abdeckung zu später Auswahl nach kleinstem Abstand festlegen. Gegen beide Einzelverfahren und feste Wechselpunkte prüfen. Der hier beobachtete Wechsel der Rangfolge allein belegt noch keinen Nutzen einer Kombination.
