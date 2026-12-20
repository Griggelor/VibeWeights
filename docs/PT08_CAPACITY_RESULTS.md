# PT08A und PT08B · Von lokalen Korrekturen zu überprüfbaren Ableitungen

[Vorabplan A](PT08_CAPACITY_PLAN.md) · [Originalmessung](https://github.com/Griggelor/VibeWeights/actions/runs/50690291825) · [Messdaten A](evidence/pt08/capacity.json) · [Vorabplan B](PT07_09_PLAN.md) · [Messdaten B](evidence/pt08/revision08.json)

## Speicher und Kosten

Der frühere Einzelspeicher weist die 65. Adresse einer Beziehung zurück. Der erweiterte Zugriff wählt über ein Verzeichnis eine Seite aus und liest den Wert aus deren Gewichten. Der Test entfernt dazu gezielt die zuständigen Gewichte. Der Index allein kann die Frage nicht beantworten.

| PT08A Adressen | Seiten | Richtige Abfragen in zwei Formulierungen | Ereignisbytes |
|---:|---:|---:|---:|
| 64 | 1 | 128/128 | 19.436 |
| 65 | 2 | 130/130 | 19.628 |
| 128 | 2 | 256/256 | 37.964 |
| 256 | 4 | 512/512 | 75.020 |

Nach Rücknahme des ersten Eintrags, Verschiebungen und Wiederherstellung aus einer Kopie blieben 510/510 Abfragen korrekt. Die [alte Messdatei](evidence/pt08/capacity.json) wurde aus dem Actions-Archiv übernommen und mit dem erneuten Lauf bytegenau verglichen. Die lokale Erweiterung ist über [lesson06t.py](../scripts/lesson06t.py) mit `--seiten --neu kurs.sqlite` zugänglich.

| PT08B Adressen | Richtige Abfragen nach Neustart | Seiten | Logische Gewichte | Bytes im numerischen Nutzdatenfeld |
|---:|---:|---:|---:|---:|
| 64 | 64/64 | 1 | 4.096 | 114.570 |
| 256 | 256/256 | 4 | 16.384 | 459.384 |
| 1.024 | 1.024/1.024 | 16 | 65.536 | 1.838.472 |

Bei B wird je Adresse eine strukturierte Abfrage geprüft. Mit [diesem Linux-Lauf](https://github.com/Griggelor/VibeWeights/actions/runs/50694560302) kosteten die drei inkrementellen Schreibabschnitte 0,197 / 0,821 / 1,655 Sekunden. Neueröffnung, Aufbau und sämtliche Abfragen benötigten 0,103 / 0,124 / 0,544 Sekunden. Die Byteangaben betreffen verschiedene Felder und enthalten weder alle SQLite-Seiten noch den Arbeitsspeicher. Die byteweise numerische Darstellung der Belege ist teuer. Vor der nächsten Größenstufe getrennt normalisierte Belegtabellen und einen inkrementellen Neuaufbau prüfen. Es gibt keine allgemeine Kapazitätsgarantie.

## Welche Schlüsse eine Korrektur berührt

[RevisionBook](../src/vibeweights/revision08.py) benutzt die bestehende KnowledgeLedger-Verbindung und dessen Revisionen. Eine private Beobachtung erfordert übereinstimmende Aussagen zweier vom Host getrennter Quellen und Ursprungsgruppen. Diese Zuordnung ist eine Vertrauensannahme. Zwei angeblich unabhängige Quellen können denselben Fehler machen. Ein Konflikt stoppt die Eingabe. Über den deutschen Kurs kann eine wirksame Ausnahme gemeinsam mit einem weiteren Beleg übernommen werden. Die Bindung an Sitzungskennung, Ereignis, Prüfsumme und aktive Adresse verhindert, dass eine widerrufene oder überschriebene Unterrichtsaussage weiter für eine Antwort genügt.

Die Gültigkeit gilt ab dem Schreibzeitpunkt bis ausschließlich zur Ablaufgrenze. Der vertrauenswürdige Aufrufer setzt eine monoton fortschreitende logische Uhr. Eine neuere Version oder ein späterer Tick entwertet frühere Projektionen. Der generische Abruf erhält keine dauerhafte globale Freigabe. Die Fakten verbleiben im Zustand `OBSERVED`. Historische Einträge bleiben lesbar. Die Prüfung behandelt nur die gegenwärtige Revision und simuliert keine historischen Zeitreisen.

Eine Verknüpfung setzt dieselbe Welt und den gleichen Übergabewert voraus. Die Reihenfolge der Relationen bleibt Teil der Adresse. Die Ableitung ist eine explizite Pfadoperation. Eine passende sprachliche Bedeutung für beliebige Pfade ist dadurch nicht gelernt. Der Versuch ändert eine Quelle mit zwei Kindern und einem Enkel. Genau drei Ableitungen werden gesperrt. Nach gezieltem Wiederaufbau eines Pfades bleiben zwei zur Prüfung offen. Widerruf erhöht die Zahl wieder auf drei, Ablauf der unabhängigen Quelle auf vier. Der unveränderte Ausgangsfakt bleibt erhalten. Die Prüfliste wird aus aktuellen Revisionen neu gebildet und enthält die jeweils ungültigen direkten Eltern. Eine Änderung zurück auf denselben Inhalt reaktiviert alte Beweiswege nicht.

## Reproduktion und Grenzen

`python scripts/trial_capacity08.py` und `python scripts/trial_revision08.py` messen getrennte Pfade. `python scripts/trial_classroom07.py` prüft die Übergabe aus dem Unterricht. Sie sind opt-in und erteilen keine automatische Antwortfreigabe. Kein Ersatz für Quellenauthentifizierung oder die physische Zielprüfung. [Tests für Revision und Isolation](../tests/test_revision08.py).
