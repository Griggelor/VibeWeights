# PT10A–E · Was kann die Schule nach einer Korrektur noch verantworten?

21. Dezember 2026 · [Vorabplan](PT10_PLAN.md) · [Vorversuch](PT09_10_RESULTS.md) · [GitHub-Messlauf](https://github.com/Griggelor/VibeWeights/actions/runs/50765913871)

**Entscheidung.** Die Schule kann einen korrigierten Lernstand in diesem Versuch exakt rekonstruieren. Dafür genügt eine Wiederholung ab dem ersten betroffenen Unterrichtsschritt. Bei unbekannten Regeln genügt dagegen selbst völlige Einigkeit der zugelassenen Erklärungen nicht als Beleg. Für den nächsten Unterricht bleibt der einfache Fachwechsel die sparsame Referenz. Vor PT11 braucht der schwächere der beiden Kurse eine bessere Grundlage.

## A · Wenn sich zwei Welten in nur einem Fall unterscheiden

[Auswahl und Schutzprüfung](../src/vibeweights/guard10.py) · [Versuch](../scripts/trial_guard10.py) · [Tests](../tests/test_guard10.py) · [Messdaten](evidence/pt10/guard10.json)

Wir prüfen alle 64 Wahrheitstabellen mit drei Merkmalen und den festen Randwerten 000→0 und 111→1. Jede der sechs übrigen Eingaben ist einmal das verdeckte Ziel. Die Fragewahl darf aus den fünf anderen Eingaben wählen. Jede Antwort ist eine einstimmige Prognose der noch passenden Regeln. Die nachgeschaltete Prüfung für einen offenen Regelraum entscheidet getrennt über die Zulässigkeit.

| Regeln und Fragen | Treffer bei den ursprünglichen 5 Regeln, von 30 | Parität richtig, von 6 | Antworten bei 53 unbekannten Regeln, von 318 | Davon falsch | Fehleranteil unter Antworten | Anfragen für die 318 Fälle |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 5 Regeln, bis zu 1 | 8 | 0 | 112 | 59 | 52,68 % | 318 |
| 5 Regeln, bis zu 3 | 30 | 0 | 318 | 168 | 52,83 % | 705 |
| 11 Regeln, bis zu 3 | 17 | 6 | 234 | 136 | 58,12 % | 954 |
| 11 Regeln, dritte Frage als Gegenprobe | 9 | 6 | 134 | 80 | 59,70 % | 954 |

Der erweiterte Raum enthält alle paarweisen Konjunktionen und Disjunktionen sowie Mehrheit und Parität. Die bekannte Parität ist damit gezielt repariert. Für die anderen fünf ergänzten Regeln erreicht die erweiterte Auswahl 15/30, mit Gegenfrage 11/30. Alle im jeweils unterstützten Raum abgegebenen Antworten stimmen. Die übrigen Fälle bleiben offen. Die Gegenprobe wählt nach zwei trennenden Fragen bevorzugt eine Situation, für die sich alle noch möglichen Regeln einig sind. Sie findet 80 Widersprüche bei den unbekannten Mechanismen. Zugleich sinkt die Zahl richtiger Antworten dort von 98 auf 54. Der Fehleranteil unter den verbleibenden Antworten steigt.

### Warum das Freigabekriterium hier unerreichbar ist

Die beiden Tabellen `00000001` und `01000001` sind in lexikografischer Reihenfolge geschrieben. Nur ihre Antwort auf 001 unterscheidet sich. Keine Frage zu einer anderen Situation kann diesen Unterschied auflösen. Beide Regeln liegen außerhalb aller elf Modelle.

Die nachträgliche Paaranalyse überträgt das Beispiel auf alle 318 unbekannten Fälle. Für jeden Zielwert drehen wir nur das verdeckte Bit um. 66 Fälle haben einen Partner im bekannten Raum und verbleiben einzeln. Die übrigen 252 bilden 126 ununterscheidbare Paare. Eine feste Strategie mit identischen Eingaben muss in beiden Mitgliedern eines Paars gleich entscheiden. Antwortet sie, ist genau eine Antwort falsch. Selbst wenn alle 66 Einzelfälle richtig wären, erfordern mindestens 159 Antworten noch mindestens 47 beantwortete Paare. Schon bei 160 Antworten sind das mindestens 47 Fehler, also 29,375 %. Mit mehr beantworteten Paaren steigt diese Untergrenze. Die geforderten höchstens 5 % Fehler bei mindestens 50 % Abdeckung sind damit in dieser gleichgewichteten Konstruktion unmöglich. Die Aussage gilt für die hier untersuchten deterministischen Strategien ohne weitere Information über die Welt.

`open_world_decision` lässt einen Schluss nur zu, wenn er über alle mit den Beobachtungen verträglichen Tabellen eindeutig ist. Ohne direkte Evidenz zum verdeckten Fall lässt diese Prüfung hier **keine einzige** Übernahme zu. Das verhindert falsche Einträge zum Preis völliger Enthaltung. Die fehlenden Informationen müssen etwa aus einer unabhängig begründeten Einschränkung des Mechanismus oder aus einer neuen Art der Beobachtung stammen. Die Prüfung bleibt eine separate Schutzfunktion im Versuch. Es gibt keinen Schreibweg in bestätigtes Weltwissen.

## B · Wie viel Auswahl lohnt sich?

[Schule](../src/vibeweights/school10.py) · [Versuch](../scripts/trial_budget10.py) · [Tests](../tests/test_budget10.py) · [Messdaten](evidence/pt10/budget10.json)

Die 4.096 Entscheidungen je Verfahren verteilen sich auf acht gepaarte Starts, vier Fächer und 128 Prüfbeispiele. Unterricht und Vortraining entsprechen dem ersten PT10-Versuch, die Abschlussfälle sind neu. Das ausgesparte Fach erscheint nach dem Vortraining in keiner Wahl. Die Unsicherheitsregel sucht die kleinste mittlere Distanz der Vorhersagen zu 0,5. Die Fehlerregel nutzt die größte mittlere absolute Abweichung vom bekannten Übungsetikett. Beide sparsamen Varianten sehen je zwei der acht gemischten Beispiele pro Fach an und übernehmen dann den ganzen gewählten Block.

| Verfahren | Arbeit pro Start | Richtige Entscheidungen | Genauigkeit | Ausgespart, von 1.024 |
| --- | ---: | ---: | ---: | ---: |
| Fachwechsel | 384 | 3.917 | 95,63 % | 980 |
| Direkt, 11 Schritte je Runde | 528 | 3.892 | 95,02 % | 977 |
| Unsicherheit mit 6 Vorhersagen | 528 | 3.910 | 95,46 % | 978 |
| Fehler mit 6 Vorhersagen | 528 | 3.915 | 95,58 % | 978 |
| Unsicherheit mit 24 Vorhersagen | 960 | 3.907 | 95,39 % | 977 |
| Probeupdates | 2.880 | 3.911 | 95,48 % | 976 |
| Direkt, 60 Schritte je Runde | 2.880 | 3.936 | 96,09 % | 977 |

Beide günstigen Regeln erfüllen das vorregistrierte Kriterium für eine weitere Untersuchung. Gegen elf direkte Schritte gewinnen beide fünf Starts bei je einem Gleichstand. Die Unsicherheitsregel gewinnt netto 18 Treffer, die Fehlerregel 23. Beim ausgelassenen Fach gewinnen beide einen Treffer. Die preiswertere Rotation liegt allerdings zwei Treffer vor der Fehlerregel. Für einen Wechsel des Standardverfahrens fehlt damit ein überzeugender Vorteil. Die früheren Rangfolgen ändern sich schon mit neuen Prüfbeispielen. Die acht Startwerte sind dieselben wie zuvor, also keine unabhängige Bestätigung.

Pro Start stehen 24 Runden mit je 24 Übungs- und 24 Kontrollbeispielen bereit. Jede Vorhersage zählt eins, jeder Lernschritt einschließlich Vorhersage zwei. 144 zusätzliche Vorhersagen und 192 übernommene Schritte kosten so viel wie 264 direkte Schritte. Die direkte Kontrolle rotiert das zuerst geübte Fach und verteilt 88 Schritte auf jedes aktive Fach. Materialerzeugung, Verifikation, gemeinsame Vorbildung und Speicherkosten bleiben außerhalb des Modellbudgets. Probeupdates brauchen 72 Modellkopien pro Start, alle übrigen Verfahren je 24. Zeitangaben unten sind einzelne Beobachtungen ohne Leistungszusage.

Im [Linux-Lauf](https://github.com/Griggelor/VibeWeights/actions/runs/50765913871/job/156656457994) summierten sich die Unterrichtszeiten über acht Starts in Tabellenreihenfolge auf 0,296 / 0,300 / 0,308 / 0,306 / 0,312 / 0,383 / 0,372 Sekunden. Erfasst sind Material, Journal und Steuerung, ohne Vortraining und Abschlussprüfung. Der große Unterschied bei der Modellarbeit ergibt hier nur einen kleinen Unterschied bei der Gesamtdauer des Unterrichts.

## C · Einen Fehler aus einer bereits gelernten Folge entfernen

[Reparatur](../src/vibeweights/repair10.py) · [Versuch](../scripts/trial_repair10.py) · [Tests](../tests/test_repair10.py) · [Messdaten](evidence/pt10/repair10.json)

Im ersten Verlauf bestätigt ein fehlerhafter Lehrer acht verkehrte Übungsetiketten im neuen Fach in Runde 6 sowie acht verkehrte Probeetiketten in old_a in Runde 13. Die Zählung beginnt bei null. Die Probe kann die Auswahl ändern, obwohl sie selbst nie als Trainingsbeispiel verwendet wird. Deshalb umfasst die Korrektur zugelassene Kandidaten und Entwicklungsproben.

1. Das ursprüngliche SQLite-Journal schreibgeschützt öffnen und Kursursprung, Verkettung, Belege, Kosten und letzte Position prüfen. Die ursprünglichen Vorschläge müssen zur jeweiligen Runde und ihrem tatsächlichen Vorgänger passen.
2. Beide vollständigen Materiallisten prüfen. Jede Änderung braucht eine Zuordnung zu Runde, alter Quelle und altem Vorschlag. Die neue Liste entsteht unabhängig vom sauberen Kontrolllauf. Die korrigierten Belege müssen aktuell sein.
3. Den unbelasteten Anfang mit sechs abgeschlossenen Runden in eine eigene Datei übernehmen. Die folgenden 18 Runden auf den neu entstehenden Zuständen erneut entscheiden. Jede Lektion bekommt ihren neuen Vorgänger. Am Ende alle Quellen erneut prüfen.
4. Eine neue Datei ohne Überschreiben des Ziels veröffentlichen. Das Verfahren braucht einen einzelnen vertrauenswürdigen Host und ein Dateisystem mit harten Links. Die Originaldaten bleiben erhalten. Es gibt keine über zwei Datenbanken verteilte Transaktion.

Bei **8/8 Starts** sind sämtliche gespeicherten Modellstände, Entscheidungen und Quittungen einschließlich der letzten Position identisch mit dem vollständigen korrekten Neutraining. Die Originaldateien bleiben bytegleich. Die Reparatur spart in dieser Konstruktion pro Start sechs von 24 Runden, 144 Kandidatenschritte und 720 von 2.880 Einheiten Modellarbeit. Quellenprüfung, Kopieren und Speicherbedarf fallen zusätzlich an. Die Einsparung hängt von der ersten betroffenen Runde ab.

17 von 192 Wahlen ändern sich. Zwei Starts ändern ihre Wahl auch in Runde 13. Weil beide Korrekturen gemeinsam erfolgen, lässt sich ihr jeweiliger Anteil daran nicht isolieren. Insgesamt steigen die Treffer von 3.944 auf 3.955 von 4.096. Start 106 verliert netto zwei Treffer. Ein korrekter Verlauf garantiert keine Verbesserung jeder einzelnen Stichprobe. Welche Belege falsch sind, teilt der Host mit. Der Versuch zeigt die Reparatur bekannter Fehler, keine selbstständige Wahrheitsfindung oder physische Löschung des alten Bestands.

Der zusätzliche Integrationstest widerruft während einer laufenden Reparatur ein Zeugnis im Revisionsbuch. Die Zieldatei bleibt aus. Auch beschädigte Vorgänger, ein unvollständiges Änderungsverzeichnis, falsche Kursbindung und ein bereits bestehendes Ziel werden abgewiesen.

## D und E · Zwei Unterrichtsfolgen in veränderten Welten

[Stufen und Kalibrierung](../src/vibeweights/curriculum10.py) · [Versuch](../scripts/trial_curriculum10.py) · [Tests](../tests/test_curriculum10.py) · [Messdaten](evidence/pt10/curriculum10.json)

Die kleinen PT07-Köpfe liefern drei binäre Einzelentscheidungen. Die Trainingskontrolle mit elf Schritten pro Runde steht vor der Auswertung von B fest. Pro Kurs folgen zwei Stufen mit je vier Demonstrationen. Aus diesen Beispielen speichert die Schule die vollständige Wertetabelle einer zweistelligen Operation. Die Reihenfolge und der Abhängigkeitsgraph sind vorgegeben. Die 128 neuen Dreieraufgaben pro Start werden niemals als Ganzes unterrichtet.

- **Folge** (`sequence)) prüft, ob die zwei alten Fächer verschiedene Entscheidungen liefern. Das Ergebnis wird auf Unterschied zum neuen Fach geprüft.
- **Verknüpfung** (`joint)) verlangt zunächst eine positive Entscheidung im neuen und im zweiten alten Fach. Dann prüft sie auf Unterschied zum ersten alten Fach.

| Je 1.024 Aufgaben | Folge | Verknüpfung |
| --- | ---: | ---: |
| Endantwort mit vortrainierten Köpfen | 527 | 754 |
| Einzelentscheidungen richtig, in Kursreihenfolge | 1.006 / 991 / 903 | 909 / 996 / 1.005 |
| Alle drei Einzelentscheidungen gleichzeitig richtig | 857 | 867 |
| Zwischenergebnis richtig | 973 | 962 |
| Endantwort nach Unterricht richtig | 862 (84,18 %) | 943 (92,09 %) |
| Davon richtig trotz mindestens eines Einzelfehlers | 5 | 76 |
| Positive Zielwerte | 518 | 516 |

Die 85-%-Hürde gilt für **beide** Kurse. Der Folge fehlen neun richtige Antworten bis zu den erforderlichen 871. In der Verknüpfung kann ein negatives Teilergebnis einen anderen Fehler verdecken. Eine richtige Endantwort allein bestätigt daher die Grundlagen nicht. Über beide Kurse sperrt jeder der insgesamt 6.144 einzelnen Entzüge einer Voraussetzung die Endantwort. Ein Austausch der ersten Verknüpfung entfernt außerdem die nachgelagerte Freigabe. Die Sperre ist als Unterrichtsregel eingebaut.

### Transfer und tatsächlicher Regelwechsel

Die fremden Sensoren liefern statt (a, b, c) im Westen (−b, c, a) und im Osten (c, −a, −b). Es gibt 48 mögliche Zuordnungen mit Vorzeichen. Drei beschriftete Einheitsvektoren ohne Aufgabenlösungen bestimmen die Zuordnung eindeutig. Mit nur einer beschrifteten Achse bleiben acht mögliche Abbildungen. Dann wird jede Antwort zurückgehalten. Ein widersprüchliches Beispiel führt zum Abbruch. Eine vollständig konsistente, aber falsche externe Beschriftung bleibt ein mögliches Risiko.

| Richtige Endantworten, je 1.024 | Folge | Verknüpfung |
| --- | ---: | ---: |
| Westen ohne Anpassung | 524 | 416 |
| Osten ohne Anpassung | 520 | 470 |
| Je Welt nach Kalibrierung | 862 | 943 |
| Je Welt mit umgekehrter letzter Regel und alter Lektion | 162 | 81 |
| Je Welt nach vier neuen Schlussbeispielen | 862 | 943 |

Bei reiner Umkodierung stimmen alle 4.096 vollständigen Vorhersagefolgen mit den ursprünglichen überein, einschließlich ihrer Fehler. Die fremden Welten verwenden dieselben Fälle, darum sind diese Messungen abhängig. Beim Regelwechsel ersetzt der Lehrer die letzte Tabelle durch neue Demonstrationen. Die Kalibrierung selbst kann diese Änderung nicht erkennen. Das prüft zwei Formen der Anpassung und lässt selbstständiges Entdecken neuer Ursachen offen.

## Reproduktion und nächste Entscheidung

Im eingerichteten CPU-Projekt führt der [Workflow](../.github/workflows/school10.yml) auch die vier früheren Versuche aus. Die JSON-Dateien enthalten je nach Versuch Zähler, gepaarte Startwerte, geänderte Runden und Prüfresultate. Neue Abschlussbeispiele werden auf direkte Überschneidungen mit Vortraining, Unterricht, Proben und den übrigen neuen Prüfungen geprüft. Die Abhängigkeiten durch gemeinsame Aufgabengeneratoren bleiben bestehen.

```bash
python -m pytest -q tests/test_guard10.py tests/test_budget10.py tests/test_repair10.py tests/test_curriculum10.py
python scripts/trial_guard10.py
python scripts/trial_budget10.py
python scripts/trial_repair10.py
python scripts/trial_curriculum10.py
```

Als Nächstes das schwächste Teilfach mit gleicher Modellarbeit und gleich vielen verfügbaren Aufgaben gezielt nachunterrichten. Treffer aller Voraussetzungen gemeinsam und Endantwort getrennt festlegen. Dazu einen zweiten Fehlerfall einbauen, in dem eine unabhängig überprüfbare Zusatzbeobachtung zwischen bisher ununterscheidbaren Mechanismen trennt. Neue Starts und Beispiele verwenden. Der Übergang zu PT11 bleibt offen.
