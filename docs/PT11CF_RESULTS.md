# PT11CF · Einzelfakt ändern und gezielt widerrufen

[Vorabplan 58929c0b](PT11CF_PLAN.md) · [Messdaten](evidence/pt11/revise11cf/revise.json) · [Versuch](../scripts/revise11cf.py) · [Eingriffe](../src/vibeweights/revise11cf.py) · [Tests](../tests/test_revise11cf.py)

**Ergebnis.** In den kleinen BZ-Netzen genügt der auf drei gelernte Richtungen projizierte Wechsel eines Objektbeitrags. Die einfache Zeilenkopie und die externe Umleitung erreichen dieselbe Qualität. Die Zeilenkopie braucht keine Hauptachsenanalyse und ist hier die einfachste gleich gute interne Kontrolle. Keine Überlegenheit der Projektion. Studio, aktive Population und Weltbildkern bleiben unverändert.

## CF1 · Geltungsbereich

Fünf Welten je Kodierung mit denselben Objektaufteilungen, getrennt trainiert. Die Basis trifft je Kodierung 7.360/7.360 Abrufe bekannter Objekte und 7.360/7.360 zurückgehaltene explizite Vorgaben. Die Korrektur betrifft nur A, dann zusätzlich B, dann C. Bei A allein treffen alle drei erfolgreichen Arme je Kodierung 60/60 bekannte und 20/20 zurückgehaltene Kombinationen. Bei AB sind es 120/120 und 40/40. Bei ABC ergibt sich folgendes Bild. Jede Zelle nennt zuerst die ursprüngliche und danach die dicht gemischte Kodierung.

| Verfahren | Bekannte Ziele von 180 | Neue Ziele von 60 | Verlorene Abrufe anderer Objekte von 7.120 | Verlorene explizite Gegenangaben auf Zielen von 240 |
|---|---:|---:|---:|---:|
| Unverändert | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| Ausnahmetabelle | 180 / 180 | 60 / 60 | 0 / 0 | 0 / 0 |
| Zeilenkopie | 180 / 180 | 60 / 60 | 0 / 0 | 0 / 0 |
| Drei Hauptachsen | 180 / 180 | 60 / 60 | 0 / 0 | 0 / 0 |
| Drei zufällige Achsen | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| Ein voller Lernschritt je Mitteilung | 8 / 11 | 0 / 0 | 259 / 253 | 3 / 3 |

Tabelle, Kopie und Hauptachsen bestehen in jedem Stand und jeder Welt ohne Bruttoverlust. Bei ABC bleiben auch alle 720 weiteren expliziten Antworten auf aktiven Objekten je Kodierung gleich. Diese zusätzliche Kontrolle umfasst die drei übrigen Vorgaben pro Objekt, einschließlich bisher zum Training zugelassener Bedingungen. Auch bei vier im Training vollständig ausgesparten Objekt-IDs wechselt keine Antwort. Ohne Vorgabe wird dort nur der Wechsel gewertet. Es gibt keinen gelernten Sollwert.

Der volle Schritt verliert bei ABC 236 bzw. 146 von 5.280 Antworten der alten Klassen, 126 bzw. 58 von 3.872 in Zielklassen und 11 bzw. 6 der 240 nächsten Nachbarn. Gruppen können sich überschneiden. Der nächste Nachbar minimiert den euklidischen Abstand der ursprünglichen Objektbeiträge unter allen bekannten, nicht aktiven Objekten. Der volle Schritt ist ein fester SGD-Schritt mit Lernrate 0,1. Ein allgemeines Urteil über Nachtraining lässt sich daraus nicht ableiten.

## CF2 · Widerruf

Nach jedem Wechsel lädt ein neuer Python-Prozess die gespeicherten Gewichte, Tabelle und Ereignisse. Eine getrennte Konstruktion aus derselben eingefrorenen Basis und der planmäßigen Folge dient als Referenz. 10 Modelle × 4 Stände × 6 Arme stimmen in Form, Datentyp und allen Nutzbytes überein. Dieser Vergleich prüft Persistenz und Ereignisauswahl. Er verwendet dieselbe mathematische Operation zum Aufbau. Separate Tests prüfen Zeilenwirkung, Gradienten durch numerische Differenzen, beschädigte Daten, Grenzwerte und das Veto gegen den Entzug bei späterer Änderung desselben Objekts.

Nach Entzug von B aus ABC trifft AC bei Tabelle, Kopie und Hauptachsen je Kodierung 120/120 bekannte und 40/40 neue Ziele. Alle 80 ursprünglichen Antworten von B bleiben richtig. Beim vollen Schritt gehen in der gemischten Kodierung trotz korrektem Neubau 3/80 verloren. A und C verändern dort weiterhin gemeinsame Parameter. Der Neuaufbau garantiert die Wirkung des verbliebenen Lernverlaufs. Eine Wiederherstellung jeder ursprünglichen Antwort folgt daraus nicht. Gültigkeit ist hier eine geordnete Ereignisfolge mit Entzug. Abhängigkeiten über verschiedene Objekte und reale Zeitfenster sind offen.

## Kosten, Grenzen und nächste Prüfung

- Gemeinsame Basis aus 14.468 Float64-Werten mit 115.744 Byte je Modell. Der Versuch speichert volle Kontrollkopien pro Arm und Stand. Die reine Ereignisfolge benötigt drei Byte pro Revision, bei ABC neun, nach Entzug sechs. Die Tabelle benötigt zusätzlich zwei Nutzbytes pro aktivem Paar in der Datei. Das sind Rohdaten ohne Container, temporäre Matrizen oder Python-Verwaltung.
- Eine Zeilenänderung oder Projektion ändert bei A strukturiert 128, dicht 13.824 Gewichte pro Modell. Bei ABC sind es 384 bzw. 13.824. Die Projektion benötigt im Versuch zusätzlich eine Zerlegung von 89 × 128 Beiträgen und eine 128 × 3 Basis mit 3.072 Byte. Die Zufallskontrolle verwendet dieselbe Breite. Der volle Schritt verändert bei ABC 1.284 bzw. 14.468 Skalare. Für AC werden zwei verbliebene Operationen aus der Basis wiederholt. Prüfkopien werden zusätzlich neu aufgebaut. Keine Zeit- oder Speicheroptimierung belegt.
- Die Objektcodes bleiben auch bei dichter orthogonaler Mischung exakt trennbar. Der Eingriff kennt den jeweiligen Code und ein Referenzobjekt des neuen Werts. Die Ausnahmetabelle kennt zusätzlich zur Laufzeit Identität und Vorliegen der Vorgabe aus der strukturierten Eingabe. Die internen Varianten benötigen beim Abruf keine Tabelle. Der wichtige Unterschied zur Klassenänderung ist die explizite Adressierung des Einzelobjekts. Sie wurde vorgegeben.
- Die 16 Kombinationen bestehen aus zwei modularen Additionen. Die letzten vier je Zielobjekt waren in keiner Trainingsbedingung enthalten. Sie sind weder freie Sprache noch unbekannte Regeln. Weitere Probe bei Bedarf mit nichtorthogonalen, nur indirekt erschließbaren Identitäten. Keine Aussage über die Übernahme eines Logikkerns.

## Nachbau

Vom Repository-Stamm mit freiem Ausgabepfad ausführen.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH=src:scripts
python scripts/revise11cf.py --out /tmp/revise-cf.json
python -m unittest discover -s tests -p test_revise11cf.py
```

Python 3.12.16, NumPy 2.3.5. Hauptlauf 28,37 s, zweiter Lauf mit OPENBLAS_CORETYPE=Haswell 32,71 s. Beide Dateien bytegleich, 104.282 Byte, SHA-256 `dc8d45075befca77b84075e2398c130372a691a2e5b2d26de7fc5f8dc5356a16`. Sieben Tests je Konfiguration bestanden in 2,79 bzw. 2,33 s ohne Auslassungen oder Warnungen. Lokales pytest war in dieser Python-Umgebung nicht installiert, die Tests nutzen unittest.

Im JSON stehen unter jedem Stand die Einzelläufe und je Arm Summen. Paare geben Zähler und Nenner an. Für known und held sind es Treffer, auch mit numerischem Revisionspräfix. Die Schutzgruppen zählen Verluste, drift und switch zählen Wechsel. changed summiert abweichende Skalare über fünf Modelle. Die Zusatzdiagnosen seen_loss, seen_switch und conflict_switch beeinflussen die vorab festgelegten Grenzen nicht.
