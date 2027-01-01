# PT11LV bis LX · Lernen, wann eine Quelle nützt

[Plan LV](PT11LV_PLAN.md) · [Verfahren](evidence/pt11/guard11lm/policy.py) · [Gegenrechnung](evidence/pt11/guard11lm/check_policy.py) · [Ergebnisse](evidence/pt11/guard11lm/lv.json) · [Auswertung](evidence/pt11/guard11lm/report.py)

## LV · Vorauswahl für die dritte Gruppe

Aus den Reparaturen und Schäden der 36 früheren Angebote in [LT](PT11LT_RESULTS.md) lernt der Schüler, welches Aufnahmeverfahren er anwenden soll. Die beobachteten Merkmale sind vier Anzahlen akzeptierter Richtungen. Die Wahl ist vor der ersten Unterrichtsantwort abgeschlossen. Für jeden gewählten Weg wird ein eigener Schüler ohne die übrigen Impulse aufgebaut. Seine Köpfe müssen bei jedem Schritt mit dem gleich behandelten Kontrollweg übereinstimmen. Das Labor berechnet auch alle Alternativen. Dieser Versuch belegt keinen Rechenzeitgewinn.

Zwölf Schulen, 1.440 laufende und 576 feste Fragen, je mit drei Angeboten. Jede Zelle zeigt Unterricht und Schluss. Die Summe zählt 4.320 und 1.728 Anwendungen. Innerhalb einer Schule sind die Varianten gepaart.

| Weg | Voll | Halb | Fremd | Summe |
|---|---:|---:|---:|---:|
| Lokal | 992 / 440 | 992 / 440 | 992 / 440 | 2.976 / 1.320 |
| Gegenseitig | 1.042 / 440 | 1.021 / 439 | 975 / 435 | 3.038 / 1.314 |
| Beide Hälften | 1.026 / 441 | 1.013 / 441 | 987 / 440 | 3.026 / 1.322 |
| Kalibriert | 1.043 / 440 | 1.018 / 441 | 983 / 438 | 3.044 / 1.319 |
| Eigene Erfolgsprüfung | 1.028 / 440 | 1.008 / 440 | 989 / 440 | 3.025 / 1.320 |
| Vertauscht | 972 / 437 | 976 / 436 | 990 / 440 | 2.938 / 1.313 |
| Mehrheitsregel | 1.036 / 440 | 1.008 / 440 | 989 / 440 | 3.033 / 1.320 |
| Gelernt | 1.043 / 440 | 1.019 / 441 | 983 / 437 | 3.045 / 1.318 |
| Gelernt mit Preis vier | 1.034 / 438 | 1.002 / 444 | 990 / 441 | 3.026 / 1.323 |

**Der Nutzen während des Lernens überträgt sich nicht zuverlässig auf die Schlussprüfung.** Bei voller Passung erfüllt der Schüler das Mindestziel gegen die gegenseitige Wahl. Bei fremden Quellen verliert er gegen lokal neun bzw. drei Treffer. Er wählt dort zweimal lokal, viermal die eigene Erfolgsprüfung und je dreimal gegenseitig und kalibriert. Die im Mittel günstige Kalibrierung kann fremde Richtungen nicht zuverlässig erkennen.

Über alle Angebote 125 Reparaturen und 56 Schäden gegen lokal im Unterricht, elf Schulgewinne, eine Niederlage, Rest +47 ohne die besten zwei Schulen. Gegen Kalibrierung nur +1 mit vier Siegen, drei Niederlagen, Rest −2. Am Ende 13 Reparaturen, 15 Schäden gegenüber lokal, fünf Siege, fünf Niederlagen, Rest −5. Gegen die gegenseitige Wahl jeweils +7 und +4 mit positivem Rest, gegen die Kalibrierung am Ende −1. Damit ist das strenge Gesamtziel verfehlt.

Mit vierfachem Schadenspreis 78 Reparaturen und 28 Schäden im Unterricht, zehn und sieben am Ende. Trotz 1.323 Schlusstreffern beträgt der gewichtete Saldo gegenüber lokal −34 bzw. −18. Die feste Erfolgsprüfung erreicht −26 und −24. Ein nachträglicher Wechsel des Preises würde das Ziel verändern.

### Zuteilung und Wiederholung

[Erster Abbruch](https://github.com/Griggelor/VibeWeights/actions/runs/53123340757) während der Entnahme ohne Bericht, [zweiter Abbruch](https://github.com/Griggelor/VibeWeights/actions/runs/53123507726) vor jeder Vorhersage. Für I standen nach dem vollständigen Ausschluss von Mehrfachvorkommen nur 433 unterschiedliche Eingaben bereit. Die im [Plan](PT11LV_PLAN.md) protokollierte Zuteilung nach Restmenge verschiebt möglicherweise die Klassenhäufigkeit. Jetzt sind alle 36 Schulen vorab reserviert. 11.664 verschiedene Merkmalsvektoren, unveränderte Zuteilung der früheren 24 Schulen. Alle drei Gruppen stammen aus derselben Datensammlung. Keine unabhängige Bestätigung auf anderen Schriften oder für Sprachmodelle.

[Erste vollständige Auswertung](https://github.com/Griggelor/VibeWeights/actions/runs/53123637434) mit erfolgreicher Gegenrechnung, danach scheiterte das Hochladen am alten Dateinamen. [Korrigierter Lauf](https://github.com/Griggelor/VibeWeights/actions/runs/53123723687) und [Archivvergleich](https://github.com/Griggelor/VibeWeights/actions/runs/53124042169) bestanden. Die getrennte spektrale Rekonstruktion überprüft 2.376 Kopfstände und alle Messgrößen. Eine rationale Gegenrechnung prüft zusätzlich sämtliche 2.401 möglichen Eingaben aus vier Zählern von null bis sechs, auch Kombinationen, die empirisch nicht auftraten.

## LW · Abhängigkeit von früheren Schulen

[Diagnose](evidence/pt11/guard11lm/sensitivity.py) · [Alle Auslassungen](evidence/pt11/guard11lm/lw.json)

Nachträgliche Robustheitsprüfung auf unveränderten LV-Antworten. Jeweils eine oder zwei der zwölf früheren Schulen samt allen drei Angeboten weglassen. Erneut wählen und mit exakten Brüchen gegenprüfen. Bei einer Auslassung ändern sich 1 bis 10 der 36 Entscheidungen, aber nur 0 bis 8 tatsächliche Startköpfe. Gegen die Kalibrierung reicht der Unterschied von 0 bis +2 laufend und −2 bis 0 am Ende. Bei den 66 Paaren ändern sich 1 bis 15 Entscheidungen und 0 bis 11 Startköpfe. Der Abstand reicht von 0 bis +9 und −3 bis +2. Nur drei der 66 Varianten schlagen die Kalibrierung am Schluss.

Bei fremden Quellen bleibt der Unterricht in allen 78 Auslassungen unter lokal, bei einer fehlenden Schule um 5 bis 10, bei zweien um 3 bis 10 Treffer. Bei Preis vier bleibt auch der Gesamtnutzen in beiden Phasen stets unter lokal. Das sind abhängige Nachrechnungen, keine neuen Stichproben. Kein bevorzugtes Teiltraining ausgewählt.

## LX · Bei eigenen Fehlern zurückschalten

[Plan](PT11LX_PLAN.md) · [Ablauf](evidence/pt11/guard11lm/feedback.py) · [Gegenproben](evidence/pt11/guard11lm/test_feedback.py) · [Alle Salden](evidence/pt11/guard11lm/lx.json)

Pro Angebot kann der Schüler zwischen seinem Eigenkopf und der einmal gewählten Erweiterung wechseln. Sinkt die Bilanz unter null, antwortet der Eigenkopf. In Ruhe wird nur jede dritte Lektion erneut verglichen. Eine Erholung ist möglich. Der Unterricht selbst hängt nicht vom benutzten Antwortweg ab. Das erlaubt diese nachträgliche Prüfung auf LV. Die Rückmeldungen werden erst bei Fälligkeit gelesen. Eine unabhängige Berechnung aus den jeweils sichtbaren früheren Antworten prüft jeden Weg.

Tabelle in Nutzenpunkten gegen lokal, jeweils Unterricht und Schluss. Bei Preis eins entspricht der Nutzen der Trefferdifferenz. Zusatz bezeichnet die für die Sparvariante nötigen Gegenantworten gegenüber durchgehendem Mitprüfen der gewählten Erweiterung. Es handelt sich um berechneten Bedarf im simulierten Betrieb. Die Labordaten enthalten alle Wege.

| Preis | Dazwischenliegende Lektionen | Ohne Wechsel | Sparvariante | Ständig prüfen | Dauerhaft stoppen | Zusatz |
|---|---|---:|---:|---:|---:|---:|
| 1 | 0 | +69 / −2 | +71 / 0 | +70 / −1 | +72 / +1 | 3.768 von 4.080 |
| 1 | 2 | +69 / −2 | +71 / 0 | +71 / 0 | +72 / +1 | 3.888 von 4.080 |
| 1 | Ausfall | +69 / −2 | +69 / −2 | +69 / −2 | +69 / −2 | 4.080 von 4.080 |
| 4 | 0 | −34 / −18 | −19 / −5 | −17 / −9 | −19 / −3 | 1.524 von 2.040 |
| 4 | 2 | −34 / −18 | −20 / −5 | −20 / −5 | −20 / −3 | 1.752 von 2.040 |
| 4 | Ausfall | −34 / −18 | −34 / −18 | −34 / −18 | −34 / −18 | 2.040 von 2.040 |

Bei unmittelbarer Rückmeldung und Preis eins spart die periodische Prüfung 312 Gegenantworten. Gegen unveränderte Nutzung gewinnt sie laufend drei Schulen, verliert zwei und fällt nach Abzug der besten zwei auf −2. Bei fremden Angeboten verkleinert sie die Lücke von −9 auf −6, der dauerhafte Stopp auf −5. Der Stopp braucht nur 3.564 Gegenantworten. Am Schluss ist die feste Prüfung beider Hälften mit +2 besser. Beim vierfachen Schadenspreis erzielt Nutzung nur in der ersten Lektion +20 und danach lokal 0 am Schluss. Das ist der beste der elf nachträglich verglichenen festen Zeiträume im Unterricht. Die Sparvariante bleibt weit dahinter. **Keine Freigabe.** Die nächste Hypothese ist, den erwarteten Nutzen bereits vor einer weiteren Änderung des Kopfes zu messen.

Als zusätzliche Kostenrechnung nach [LK](PT11LK_RESULTS.md) mit 1/64 Punkt pro Gegenantwort verbleiben von +71 bei sofortigem Feedback +12,125, beim dauerhaften Stopp +16,3125 und beim ständigen Vergleich +6,25. Die ursprüngliche LV-Wahl benötigt im Einsatz nach der Aufnahme keine Gegenantwort und bleibt damit bei +69. Diese Verrechnung betrachtet allein die laufende Antwortwahl. Aufnahmekosten und die Kosten des historischen Trainings sind darin nicht enthalten.
