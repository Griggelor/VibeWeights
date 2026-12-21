# PT11N · Was nach 1.000 Unterrichtseinheiten übertragbar ist

22. Dezember 2026 · [Roadmap](ACTIVE_ROADMAP.md) · [Entwicklungsjournal](DEVELOPMENT_LOG.md) · [Ausgangspunkt PT11M](PT11M_RESULTS.md)

**Der Lehrblock trennt Wortwissen, Anwendung und Übertragung deutlich.** Alle zwölf Wortwirkungen waren an jedem Prüfpunkt abrufbar. In der neuen Verkettung traf Active das Endurteil nur in 1.040 von 2.048 Fällen. Erst eine zusätzliche, von uns strukturierte Methode konnte eine gelernte Änderung über Ereignisse hinweg einsetzen. Sie löste 722 von 1.024 Ursachenpaaren vollständig. Bei unterbrochener Weitergabe gelangen 153. Ob die Population den nötigen Zwischenschritt selbst findet, bleibt offen.

Die drei Versuche haben eigene Vorabpläne und neue Kursstarts. Die 16 Ausgangsstände sind dieselben. Vergleiche gelten innerhalb einer Messreihe. Für einen vorab festgelegten Erfolg brauchten wir mehr gemeinsame Treffer und Siege in mindestens neun von 16 Starts. Das ist eine Arbeitsregel. Die vielen wiederholten Aufgaben sind keine unabhängigen Replikationen. Es gibt keine Versetzung und keine Übernahme in den Weltbildkern.

## 1 · Zusammenhängender Unterricht

[Vorabplan](PT11N_PLAN.md) · [Kursdaten, Klassenfehler und Quittungen](evidence/pt11/curriculum11n.json) · [Lernumgebung](../src/vibeweights/curriculum11n.py) · [Ablauf](../scripts/trial_curriculum11n.py)

Die Starts 1701–1716 führen in sieben Varianten je einen der [PT11M-Stände](evidence/pt11/depth11m.json) 1641–1656 fort. Wir kopieren beide wachsenden neuronalen Köpfe mit ihrer Lerngeschichte. Für die neuen Eingaben beginnen eigene Wortbelege und eine neue Programmsuche. Die alten Wortbelege und Programme verbleiben beim früheren Stand. Der Versuch misst somit eine teilweise Fortsetzung.

Jeder der 112 Kurse enthält vier Phasen mit je 250 Aufgaben und 25 Zusatzgelegenheiten. Die 112.000 regulären Darbietungen enthalten gezielte Wiederverwendung desselben Materials zwischen den Varianten. Die deutschen Satzmuster verbinden Bestand, räumliche Markierungen, Stunden mit Tageswechsel und bedingte Anlagensteuerung. Zu jeder Familie gibt es 250 reguläre Aufgaben. Die ersten drei teilen Zahlen und Tätigkeitswörter. Zwölf erfundene Verben erhalten ihre Bedeutung aus je einer beobachteten Änderung. Der Leser liefert Zahlen in Textreihenfolge, die Richtung des Vergleichsworts und die gelernten Wortwirkungen. Die Köpfe erhalten auch die eingefrorene Projektion und eine Vorhersage des anderen Kopfes.

**Beispiel für die neue Anforderung.** Ein Sensor meldet 10 Grad. Ab 8 Grad erhöht eine Heizung die Anzeige um 4 Grad. Erst ab 12 Grad erhöht die Anlage ihren Bestand von 6 um 3. Sie erreicht damit 9. Kehrt man nur die Wirkung der Heizung um, bleibt der Bestand bei 6. In den Prüftexten stehen anstelle der vertrauten Tätigkeitswörter die erlernten Verben. Die Lernenden sehen vorher nur einzelne Bedingungen. Der Zwischenwert 14 wird ihnen dabei nie als Lösung dieser Kette genannt.

Für jede Familie prüfen wir das Endurteil A und einen binären Teilgrund B. Dieser gibt an, ob die Schwelle bereits vor der Änderung erreicht war oder die erste Bedingung zutraf. Das misst einen prüfbaren Teilschritt. Freie Begründungen wurden nicht geprüft. Je Start gibt es 64 neue Aufgaben je bekanntem Fach und 128 zur Verkettung. Die vier Kombinationen von A und B kommen je gleich oft vor. Zahlentupel der Prüfung sind von Unterricht und Zusatzfragen getrennt. Erst nach Abschluss des Unterrichts werden alle vier gespeicherten Stände an derselben Prüfung ausgewertet.

| Variante | Prinzip | Bekannt, beide / 4.096 | Kette A / 2.048 | Kette B / 2.048 | Kette beide / 2.048 |
|---|---|---:|---:|---:|---:|
| Active | Zusammenhängend, eigene Unsicherheitswahl | 1.904 | 1.040 | 1.533 | 788 |
| Linked | Zusammenhängend, feste Wiederholung | 1.933 | 1.049 | 1.564 | 822 |
| Subject | Fachblöcke, feste Wiederholung | 1.563 | 1.040 | 1.614 | 813 |
| Mixed | Gemischt, feste Wiederholung | 1.904 | 1.039 | 1.506 | 774 |
| Random | Zufällige Zusatzfrage | 1.999 | 1.024 | 1.594 | 794 |
| Flat | Wahl von Active, flache Ausdrücke | 1.698 | 1.027 | 1.459 | 732 |
| Blind | Wahl von Active, Wortwirkungen ausgeblendet | 1.495 | 1.038 | 1.766 | 901 |

Linked, Subject und Mixed verwenden dieselben Aufgaben und dieselben hundert wiederholten Beispiele. Linked ordnet verwandte Fälle über Wort und Zahlentupel. Active wählt nach jeweils zehn Aufgaben zwischen einer Wiederholung und vier unbeantworteten Texten anhand der Summe der beiden neuronalen Unsicherheiten p(1−p). Es nutzt 1.319 neue Antworten und 281 Wiederholungen. 5.081 der 6.400 angebotenen Texte bleiben unbeantwortet. Random nutzt alle 1.600 Gelegenheiten für neue Antworten. Der Zugang ist gleich, die tatsächlich abgerufene Lehrerhilfe verschieden.

| Vorabvergleich | Saldo gemeinsamer Treffer auf der Kette | Starts mit Gewinn / 16 | Ziel erreicht |
|---|---:|---:|---|
| Active gegenüber Linked | −34 | 7 | nein |
| Active gegenüber Random | −6 | 7 | nein |
| Active gegenüber Flat | +56 | 10 | ja |
| Active gegenüber Blind | −113 | 4 | nein |
| Linked gegenüber Subject | +9 | 8 | nein |
| Linked gegenüber Mixed | +48 | 10 | ja |

**Fakten und Korrekturen.** 5.376 von 5.376 Wortwirkungen im kontrollierten Lexikon waren nach der Klärung richtig. In 448 von 448 Proben mit unbekanntem Wort blieb die Antwort offen. Ein widersprechender Beleg nach 40 regulären Aufgaben jeder Phase sperrte betroffene Antworten bis zur Klärung nach 80 Aufgaben. Alle 2.313 zurückgestellten Darbietungen einschließlich Wiederholungen wurden nachgeholt, davon 336 bei Active. Diese Sperre ist programmiert.

**Verlauf und Fehler bei Active.** Je Zeile sind gemeinsame Treffer angegeben. Die letzten beiden Spalten zählen falsch positive und falsch negative Urteile am Ende. Die Rohdaten führen die vollständigen Matrizen in der Reihenfolge richtig negativ, falsch positiv, falsch negativ, richtig positiv.

| Fach | 250 | 500 | 750 | 1.000 | A falsch + / − | B falsch + / − |
|---|---:|---:|---:|---:|---:|---:|
| Bestand / 1.024 | 481 | 493 | 563 | 546 | 132 / 59 | 236 / 96 |
| Raum / 1.024 | 272 | 391 | 480 | 383 | 92 / 145 | 287 / 224 |
| Zeit / 1.024 | 380 | 397 | 438 | 464 | 217 / 120 | 145 / 168 |
| Bedingung / 1.024 | 423 | 468 | 516 | 511 | 169 / 161 | 137 / 125 |
| Verkettung / 2.048 | 634 | 681 | 802 | 788 | 528 / 480 | 254 / 261 |

Die 75-Prozent-Marke pro Start erreichten beim Bestand zwei Starts erstmals nach 500 bzw. 1.000 Einheiten, im Raum drei nach 500, 750 und 750. Einer bzw. zwei fielen wieder darunter. Für Zeit, Bedingung und Verkettung erreichte Active die Marke nie. Der geringe Rückgang der Kette im letzten Abschnitt verdeckt 266 verlorene und 252 neu gelöste Fälle. Blind liegt beim Teilgrund weit vorn, während das Endurteil bei allen Varianten nahe 50 Prozent bleibt. Deshalb prüfen wir die Abhängigkeit von einzelnen Eingaben gesondert.

### Wachstum und Aufwand

Die [Suche](../src/vibeweights/discovery11n.py) zieht je Kopf nach 32 Beobachtungen 48 Kandidaten und passt auf den letzten 32 Beispielen einen Schwellenwert an. Sie kann Summen, Differenzen, Produkte, Abstände und Beträge mit früheren Ausdrücken verschachteln. Der beste passende Vorschlag bleibt im Archiv. Nach mindestens 16 späteren Bewertungen kann er bei positivem mittlerem Vorteil im quadratischen Fehler die Vorhersage übernehmen. Auch erfolglose archivierte Vorschläge bleiben als Bausteine erreichbar. Es gibt weder ein festes Verfallsalter noch eine feste Obergrenze für die Verschachtelungstiefe. Rechenzeit, Speicher, die angebotenen Operationen und das Suchbudget begrenzen die praktische Reichweite.

Alle Varianten prüfen je Kurs 3.264 Kandidaten. Das gleicht die Zahl der Versuche an, die Gesamtkosten unterscheiden sich. Bei Active waren 36.672 von 52.224 gezogenen Ausdrücken verschachtelt. Von 1.088 archivierten Vorschlägen griffen 957 auf Vorgänger zurück, davon 834 auf mindestens einen mit bisher nichtpositivem Vorteil. Diese Zahl belegt Wiederverwendung. Den Nutzen jedes einzelnen Vorgängers haben wir nicht isoliert. Am Ende nutzten 20 von 32 Köpfen eine Regel. Einschließlich der übernommenen Neuronen zählten die Köpfe zusammen 2.692 Einheiten. Die neuronale Ausgabe allein traf 741 statt 788 Ketten gemeinsam.

[Messwerte](evidence/pt11/timing11n.json) für Active, Median über 16 Starts. Lernzeit je Abschnitt, Neustart aus dem aktuellen Stand und dessen Größe sind separat erfasst. Der höchste gemessene Prozesswert über alle Varianten betrug 24.540 KiB und umfasst weitere Arbeit im selben Prozess. Zeiten sind umgebungsabhängig. Eine Messung auf dem physischen Windows-Zielrechner steht aus.

| Einheiten | Lernen in s | Wiederherstellen in s | Gespeicherte Bytes |
|---:|---:|---:|---:|
| 250 | 0,079 | 0,017 | 91.390,5 |
| 500 | 0,147 | 0,021 | 151.537,5 |
| 750 | 0,217 | 0,025 | 209.427,5 |
| 1.000 | 0,305 | 0,031 | 268.917 |

## 2 · Was zwei längere Verläufe und geänderte Eingaben zeigen

[Zusatzplan](PT11N_TRANSFER.md) · [Messreihe](evidence/pt11/transfer11n.json) · [Eingabevarianten](../src/vibeweights/alignment11n.py) · [Laufzeiten](evidence/pt11/transfer_cost11n.json)

In den längeren Sätzen treten erstmals eine sechste und siebte Zahl sowie ein zweites Verb auf. Für deren Positionen gab es kein Unterrichtssignal. Die Starts 1721–1736 erhielten denselben zusammenhängenden Kurs je Variante mit festen Wiederholungen. Je 64 Paare pro Start verändern nur die letzte Schwelle oder die Wirkung des ersten Verbs, jeweils so, dass das Endurteil kippen muss. Ein Paar zählt nur bei zwei richtigen Endurteilen. Die Paarproben stammen aus demselben Aufgabengenerator und können sich mit der regulären Prüfung überschneiden.

| Zugang | Beide / 2.048 | Reaktion auf Schwelle / 1.024 | Schwellenpaare richtig / 1.024 | Ursachenpaare richtig / 1.024 |
|---|---:|---:|---:|---:|
| Prefix, Position von vorne | 766 | 0 | 0 | 298 |
| Suffix, zusätzlich von hinten | 700 | 12 | 11 | 256 |
| Binding, zusätzlich grammatische Rollen | 805 | 18 | 18 | 215 |
| Masked, Rollen ohne Wortwirkungen | 850 | 19 | 18 | 0 |

Binding gewinnt gegen Prefix mit +39 in neun Starts und gegen Suffix mit +105 in 13 Starts. Gegen Masked verliert es 45 bei vier Siegen. Suffix verliert gegen Prefix 66 bei sechs Siegen. Der höchste Gesamtwert geht mit null gelösten Ursachenpaaren einher. Ohne die Paarprobe wäre dieser Ausfall leicht zu übersehen.

Die ersten beiden Binding-Kurse liefen bis 5.000 verschiedene reguläre Aufgaben plus 500 Wiederholungen weiter. Nach jeweils 1.000 Aufgaben ergaben sich gemeinsam **98, 97, 91, 107 und 95 von 256** auf den wiederholt ausgewerteten, verborgenen Fällen. Die kumulierte Lernzeit stieg von 0,71 und 0,95 auf 16,43 und 16,85 Sekunden, die Zustände auf 1.170.831 und 1.213.251 Bytes. Zwei Verläufe erlauben keine allgemeine Aussage über die Wirkung längeren Lernens. Sie liefern hier keinen stabilen Vorteil für eine Ausweitung auf 20.000 vollständige Einheiten.

Der [isolierte Suchlauf](evidence/pt11/search_cost11n.json) mit 15 synthetischen Eingaben erreichte 20.000 Beobachtungen, 30.000 Kandidaten und 625 archivierte Programme je Variante. Flache und verschachtelte Suche benötigten rund 6,80 und 6,58 Sekunden. Ein vollständiger Kurs dieser Länge wurde nicht durchgeführt.

## 3 · Weitergabe einer gelernten Änderung

[Zusatzplan](PT11N_SEQUENCE.md) · [Messreihe](evidence/pt11/sequence11n.json) · [Lernverfahren](../src/vibeweights/sequence11n.py) · [Gegenproben](../scripts/trial_sequence11n.py)

Die Starts 1741–1756 erhielten wieder nur einstufigen Unterricht. Der zusätzliche Lernweg bekommt die grammatische Zuordnung, die Abfolge und eine Schnittstelle zum Weiterreichen eines Zustands. Er prüft für Bedingung und Ziel je vier Vergleichsrichtungen. Für jeden Wert des beobachteten Teilgrunds stehen 243 Kombinationen aus altem Zustand, Menge, Wortvorzeichen, Produkt aus Menge und Vorzeichen und einer Konstanten zur Auswahl. Die Koeffizienten sind −1, 0 oder 1. Widersprechende Kandidaten scheiden anhand bestätigter Antworten aus. Der Unterricht liefert keine numerischen Zwischenwerte.

Über 4.400 einstufige Beobachtungen gab es 93.892 Prüfungen der Wirkungskandidaten und 1.988 eindeutige Prognosen vor dem jeweiligen Update. Nur bei mindestens 16 solchen Bewertungen, positivem Gesamtsaldo gegen Binding und Einigkeit über die benötigten Werte darf die Zusatzmethode antworten. Carry verwendete sie in 1.464 Fällen, in 584 blieb es bei Binding. Cut verwendet denselben gelernten Stand und unterbricht die Weitergabe des ersten Ergebnisses. Die zusätzliche Suche hat eigene Kosten.

| Variante | Urteil und Teilgrund / 2.048 | Schwellenpaare / 1.024 | Ursachenpaare / 1.024 |
|---|---:|---:|---:|
| Binding | 835 | 10 | 231 |
| Cut | 1.612 | 657 | 153 |
| Carry | **1.697** | **756** | **722** |

Carry gewinnt gegen Binding 862 gemeinsame Treffer in 16 Starts und gegen Cut 85 in zehn Starts. **Der Vergleich mit Cut isoliert die Weitergabe.** Die 862 zusätzlichen Treffer gegenüber Binding umfassen auch die übrige Strukturhilfe. Der deutlichste Unterschied zeigt sich bei gezielt geänderter erster Ursache. Das Ergebnis von 82,9 Prozent gehört dem kombinierten Verfahren. Eine eigenständig erfundene Ereignissprache oder allgemeines kausales Denken ist damit nicht belegt.

Bei drei strukturierten Schritten traf Carry 1.340 von 2.048 Aufgaben und enthielt sich 708 Mal, bei sechs 1.181 von 2.048 mit 867 Enthaltungen. Cut erreichte 1.293 bzw. 1.162 Treffer. Hier gab es keine Ersatzantwort. Die Ereignisschnittstelle erlaubt beliebig viele Schritte, der deutsche Textleser deckt nur die geprüften Satzmuster mit bis zu zwei Schritten ab.

## Weltbildkern, Widerruf und Reproduktion

Die [Herkunftsprüfung](../scripts/lineage11n.py) rekonstruiert alle 16 Eltern und vergleicht Basis und Quittung mit PT11M. Die [private Fortsetzung](../src/vibeweights/continuation11n.py) bindet den Lernstand an Elternquittung, Kurs, Variante und Projektion. Die verlässliche Referenzquittung muss der Host separat aufbewahren. Der Kurs ist aus dem Startwert rekonstruierbar. Der gespeicherte Verlauf allein ersetzt die Unterrichtsquelle nicht.

- Nach jeder Phase werden 256 alte Entscheidungen je ursprünglichem Fach über den geschützten Pfad verglichen. Alle 16.384 Ausgangsentscheidungen blieben erhalten, im Hauptversuch 458.752 wiederholte Vergleiche. Auch beide Zusatzreihen prüfen die Basis und Altantworten. Das belegt den Erhalt im getrennten Altpfad. Vergessen in den veränderten privaten Köpfen bleibt möglich.
- Bei Active wurde pro Phase die zweite reguläre Antwort entfernt. Alle 64 Wiederholungen aus dem letzten Stand entsprachen dem vollständigen Neuunterricht ohne diese Antwort. In der dritten Reihe kamen 16 Entzüge eines bedingten Ereignisses hinzu. Alle 80 Prüfungen stimmten exakt überein.
- Die [zweite Auswertung](../tests/replay11n.py) prüfte die Quittungen von 448 regulären und 64 geänderten Ständen. Sie rechnete die 344.064 Einzelentscheidungen auf 172.032 Aufgaben der regulären Stände aus den Gewichten und Ausdrücken nach. Generator und Satzmuster sind gemeinsam. [Hauptaudit](../tests/audit11n.py) und [Zusatzaudit](../tests/audit_transfer11n.py) prüfen die Berichte. [GitHub Actions](https://github.com/Griggelor/VibeWeights/actions/runs/50928115219) bestand 410 Tests und reproduzierte alle drei Ergebnisdateien bytegleich.

### Nachrechnen mit Python 3.12 im Projektverzeichnis

```bash
set -eu
export PYTHONPATH=src
work=$(mktemp -d)
data=docs/evidence/pt11
python -m unittest discover -s tests -p 'test_*11*.py'
python scripts/lineage11n.py "$work/parents" --workers 2
python scripts/trial_curriculum11n.py --parents "$work/parents" --archive "$work/records" --workers 2 --timing "$work/timing.json" > "$work/curriculum11n.json"
python tests/replay11n.py "$work/curriculum11n.json" "$work/records"
python tests/audit11n.py "$work/curriculum11n.json"
python scripts/trial_transfer11n.py --parents "$work/parents" --workers 2 --timing "$work/cost.json" > "$work/transfer11n.json"
python scripts/trial_sequence11n.py --parents "$work/parents" --workers 2 > "$work/sequence11n.json"
for trial in curriculum transfer sequence
do
  cmp "$work/${trial}11n.json" "$data/${trial}11n.json"
done
python tests/audit_transfer11n.py "$data"
python scripts/cost11n.py > "$work/search_cost.json"
```

Zeitmessungen sind vom Bytevergleich ausgenommen. [PT11O](ACTIVE_ROADMAP.md) soll die angebotene Struktur schrittweise entfernen und messen, ob selbst gewählte Zwischenwerte auch bei andersartigen Abläufen helfen.
