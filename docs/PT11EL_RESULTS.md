# PT11EL · Welche Spezialisierung trägt zur Antwort bei?

**Entscheidung.** Der optionale Verbund trennt die Bedeutungen im kontrollierten Versuch und lässt sich gezielt korrigieren. Auf den ungelösten Fällen aus [EH3](PT11EH_RESULTS.md) bringt er mit dem bisherigen Router keinen Treffer. Er übernimmt dessen vier Fehlentscheidungen bei offenen Szenen. Der Einbau in die aktive Population bleibt offen.

## Versuch und Zuständigkeit

Der Projektauftrag verlangt getrennte lernende Köpfe, Eingriffe in die Zuständigkeit und einen Vergleich auf ungelösten Aufgaben. ChatGPT hat den [Verbund](../src/vibeweights/experts11el.py), die synthetischen Kontrollen und den [Versuch](../scripts/council11el.py) erstellt. Die Regel zur Auswahl eines Kopfes stammt aus EH. Der Router zählt Wörter in Unterrichtsbeispielen. Eine Welt braucht ein exklusives Wort mit mindestens zwei Belegen. Mehrere gestützte Welten sperren die Auswahl. Jede aktivierte Welt erhält eine eigene Matrix aus ihren revidierbaren Lektionen. Widerspruch sperrt die betreffende Zeile. Die Zuordnungen sind unterrichtet, die Spezialisierungen entstehen hier nicht selbständig.

Der gemeinsame Aufruf liefert die gewählte Welt, den aufgerufenen Kopf, den Ergebnispfad und gegebenenfalls das Ereignis. Ein [separater Test](../tests/test_experts11el.py) beobachtet den Zugriff auf die konkrete Matrix beim selben Bericht vor und nach Vertauschung. Direkte Rollen und bekannte Verweise bleiben beim bisherigen Leser. Ein fehlender Kopf lässt die Aliasfrage offen. Der absichtliche Fehlanschluss ist eine Negativkontrolle und lässt sich nicht als regulärer Verbund speichern.

## Kontrollierter Durchlauf

Hafen, Klinik und Werk haben je drei voneinander abweichende Zuordnungen derselben drei Codewörter. Sechs neue eindeutige und vier offene Szenen durchlaufen je drei Hinweise, sechs geordnete Rollenpaare und zwei Satzrichtungen. Der numerische Leser verwendet den festen kleinen Referenzkopf aus dem EH-Test. Von 360 Abfragen haben 144 eine eindeutige Zielperson. Bei 72 fehlt die passende Rolle im Paar, weitere 144 betreffen offene Szenen. Die Varianten pro Szene sind voneinander abhängig.

| Zustand | Richtig | Falsch | Fehlend | Unbelegt von 216 | Kopfaufrufe | Matrixbytes |
|---|---:|---:|---:|---:|---:|---:|
| Vollständig | 144 | 0 | 0 | 0 | 216 | 27 |
| Alle entfernt | 0 | 0 | 144 | 0 | 0 | 0 |
| Klinik entfernt | 96 | 0 | 48 | 0 | 144 | 18 |
| Klinik erneut aktiviert | 144 | 0 | 0 | 0 | 216 | 27 |
| Hafen und Klinik vertauscht | 48 | 48 | 48 | 48 | 216 | 27 |
| Zwei Fehler und zwei Konflikte | 80 | 16 | 48 | 16 | 216 | 27 |
| Korrigiert nach Neustart | 144 | 0 | 0 | 0 | 216 | 27 |

Jeder Arm ruft den Router 360-mal auf. Bei vollem Bestand erhält jeder Kopf 72 Anfragen. Nach dem Tausch erreichen 72 Hafenanfragen den Klinikkopf und umgekehrt. Bei der Entfernung bleiben die Lektionen erhalten. Die Speicherwerte der Tabelle zählen nur die aktiven int8-Matrizen. Der kanonische Schnappschuss einschließlich Schule, Unterrichtshistorie und aktiver Namen belegt vollständig 711 Byte, ohne Klinik 702, beschädigt 868 und korrigiert 989. Python-Objekte, gemeinsamer Leser und Arbeitsspeicher beim Neuaufbau sind darin nicht enthalten. Jede Änderung baut die aktiven Matrizen aus der Historie neu auf. Daraus folgt keine Skalierungszusage.

**Spätere Folgen.** Nach zwei falschen Revisionen und zwei widersprechenden Quellen änderte sich zusätzlich eine gültige Bedeutung im Werk. In einem neuen Prozess wurden die Fehler berichtigt und die widersprechenden Aussagen zurückgenommen. Ein weiterer Prozess las die korrigierte Fassung ein. Beide lieferten dieselben Antwortspuren wie die saubere Kontrolle mit der gewollten Änderung. Die Korrekturhistorie blieb erhalten. Der externe Prüfwert muss aus einer vertrauenswürdigen Quelle kommen.

Bei 180 zurückgestellten Wortfragen mit 108 erneuten Kopfaufrufen hätten 16 gespeicherte Antworten nach der Korrektur nicht mehr gestimmt. 24 vorher offene Fragen erhielten nun eine Antwort. Erneutes Auswerten der Eingaben ergab in allen Fällen die saubere Kontrollantwort. Die Warteliste ist eine lokale Simulation. Bereits ausgeführte externe Aktionen wurden nicht rückgängig gemacht.

## Frühere ungelöste Szenen

Der zweite Versuch nutzt den unveränderten EH-Unterricht mit acht Hinweisen und vier Rollen. Pro Szene entstehen 96 Abfragen in einer Satzrichtung einschließlich aller geordneten Rollenpaare. Daher unterscheiden sich die absoluten Zahlen vom ursprünglichen EH-Lauf. Die Diagnose mit bekannter Welt ersetzt den Kontext durch ein bekanntes Signal oder lässt ihn bei offenen Szenen weg. Dieser Arm nutzt Sollwissen über die Welt und misst nur die anschließende Verarbeitung.

| Gruppe und Auswahl | Richtig | Falsch | Fehlend | Unbelegt | Kopfaufrufe |
|---|---:|---:|---:|---:|---:|
| EH2 vollständig | 144 | 0 | 816 | 96 | 480 |
| EH2 ohne Theater | 48 | 0 | 912 | 48 | 192 |
| EH2 vertauscht | 0 | 48 | 912 | 192 | 480 |
| EH2 Welt bekannt | 960 | 0 | 0 | 0 | 1.920 |
| EH3 vollständig | 0 | 0 | 1.152 | 192 | 384 |
| EH3 ohne Theater | 0 | 0 | 1.152 | 96 | 192 |
| EH3 vertauscht | 0 | 0 | 1.152 | 192 | 384 |
| EH3 Welt bekannt | 1.152 | 0 | 0 | 0 | 2.304 |

Je Arm erfolgen 2.880 Routeraufrufe in EH2 und 3.840 in EH3. Ohne Köpfe bleiben alle Fragen offen. Rücknahme, erneuter Unterricht und Wiedereinbau des Theaterkopfs reproduzieren beide ursprünglichen Antwortspuren. Bei bekannter Welt halbiert das Entfernen des Theaterkopfs die Treffer in beiden Gruppen. Ein Tausch lässt dort jeweils null Treffer übrig. Damit ist der Beitrag der Spezialisierungen unter kontrollierter Auswahl sichtbar. Die automatische Auswahl versagt gerade dort, wo die Fachwörter fehlen. Mehr selbständig erworbenes Wissen, ein Ressourcenvorteil und eine Verbesserung gegenüber EH auf neuen Szenen bleiben unbelegt.

## Nachbau

Im Projektverzeichnis mit Python 3.12.16 und NumPy 2.3.5 geprüft.

```bash
export PYTHONPATH=src:scripts
python scripts/council11el.py
python -m unittest discover -s tests -p 'test_experts11el.py'
python -m unittest discover -s tests -p 'test_world*11eh.py'
```

Sechs EL-Tests und zwölf EH-Tests bestanden. Zwei getrennte Läufe mit PYTHONHASHSEED 77 und 7919 lieferten dieselbe JSON-Ausgabe einschließlich Zeilenende mit SHA-256 `2796268cf1dcc38b6fab8cdc890618aba3485866d7d05e34c458a905b1eb1c6c`. Der Versuchsablauf benötigt keine Spendergewichte. Er veröffentlicht keine Fakten.
