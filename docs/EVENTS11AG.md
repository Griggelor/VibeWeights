# PT11AG · Zeitliche Ereignisse in künstlichen Videos

Dieser isolierte Versuch prüft, ob ein gelernter Ausgang zwei aufeinanderfolgende Bewegungen aus RGB-Bildfolgen für eine Vorhersage nutzt. Er verwendet ausschließlich selbst erzeugte Bilder und keine externen Medien. Es erfolgt keine Übernahme in den Weltbildkern.

## Aufbau und Eingabegrenze

Eine rote Marke bewegt sich zweimal horizontal nach links oder rechts und kehrt nach jedem Ausschlag zurück. Alle vier Vorzeichenfolgen einer Szene haben dasselbe erste und letzte Bild, denselben Hintergrund und dieselbe grüne Bezugsmarke. Die beiden Ausschläge belegen je die Hälfte des beobachteten Zeitfensters. Nach dem Präfix soll der Ausgang die Bewegung im nächsten Bild vorhersagen. Die beiden Vorzeichen bestimmen in dieser künstlichen Welt die horizontalen und vertikalen Komponenten der Fortsetzung. Die Fortsetzung wird erst nach der Prognose gezeichnet und ausgewertet.

Der Bildencoder misst rote und grüne Farbschwerpunkte und gibt deren relative Lage zurück. Das entfernt die im Versuch sichtbare Kameraverschiebung. Ein austauschbarer Encoder kann stattdessen pro Bild andere reellwertige Merkmale liefern. Der Zeitencoder interpoliert die Merkmale auf 17 normalisierte Stützstellen und zieht den ersten Zustand ab. Ein Ridge-Ausgang lernt aus 96 Trainingsszenen mit jeweils vier Folgen den zweidimensionalen Fortsetzungsvektor. Die Klasse ist das Vorzeichenpaar der beiden vorhergesagten Komponenten. Weder Szenenkennung noch Lehrerziel oder das nächste Bild werden der Vorhersage übergeben.

Ein Zeitpunkt im RGB-Video entspricht hier einem Bild mit Zeitstempel. Bei den Kontrollen wird nur der Bildinhalt verändert, während die Eingabezeitpunkte aufsteigend bleiben. Die Umkehr vertauscht die beiden Ausschläge. Die Mischung permutiert die Bilder einer Szene. Für das Einzelbild dient nur das letzte Bild. Die Fehlergröße ist der euklidische Abstand des vorhergesagten und des tatsächlich gerenderten nächsten relativen Orts in Bildbreiten.

## Vorab festgelegte Prüfung

Trainings-, Entwicklungs- und Abschlusszufallsströme sind getrennt. Das Abschlussfeld enthält je Panel 64 neue Szenen mit vier ausgeglichenen Gegenwelten. Dieselben Szenen bilden die Vergleichspanels. Vor der Abschlussauswertung wurden mindestens 85 Prozent richtige Klassen und höchstens 0,15 Bildbreiten mittlerer Ortsfehler für das normale Panel festgelegt. Jedes Störungspanel sollte mindestens 75 Prozent und höchstens 0,20 Bildbreiten erreichen. Das Einzelbild sollte höchstens 35 Prozent erreichen. Umkehr und Mischung sollten mindestens 30 beziehungsweise 20 Prozentpunkte hinter der normalen Folge liegen. Die Gegenwelten müssen gleiche Start- und Endbilder haben.

| Panel | Richtige Vorhersagen | Mittlerer Ortsfehler in Bildbreiten |
|---|---:|---:|
| Normal | 256/256 | 0,01254 |
| Einzelbild | 64/256 | 0,10607 |
| Umgekehrt | 128/256 | 0,11001 |
| Gemischt | 62/256 | 0,14408 |
| Tempo | 256/256 | 0,01254 |
| Verdeckung | 256/256 | 0,01363 |
| Kamerabewegung | 256/256 | 0,01254 |

Die vorab festgelegten Kriterien sind in diesem Feld erfüllt. Alle Gegenwelten hatten identische Start- und Endbilder. Die Umkehr erhält bei gleichen beiden Vorzeichen die Klasse und vertauscht sie bei unterschiedlichen Vorzeichen. Ihre 50 Prozent sind daher für dieses ausgeglichene Design zu erwarten.

## Grenzen und Wiederholung

Die Ergebnisse gelten nur für diese kontrollierte Welt. Die Ereignisfenster, Farbschwellen und die stets sichtbare grüne Kamerareferenz sind vorgegeben. Die Verdeckung entfernt nur einen Teil der roten Pixel. Die Kamera verschiebt das ganze Bild und die Marke gemeinsam. Das Tempo verändert lediglich die gleichmäßige Streckung der Zeitstempel, nicht die Abtastung oder innerhalb eines Ereignisses die Geschwindigkeit. Die spätere Bewegung ist eine vom Generator festgelegte Beziehung und kein aus Reihenfolge allein ableitbarer Kausalnachweis. Ein Einzelbild ist bei den ausgeglichenen Gegenwelten prinzipiell nicht ausreichend. Externe Videos, unbekannte Objekte, vollständige Verdeckung, andere Kameramodelle und echte Ereignisfolgen sind nicht geprüft.

Die Ausgabe ist bei gleicher NumPy-Umgebung deterministisch und enthält keine Dateien oder externen Zugriffe.

```bash
PYTHONPATH=src:scripts OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_CORETYPE=Haswell NPY_DISABLE_CPU_FEATURES=AVX512F python scripts/events11ag.py
PYTHONPATH=src:scripts OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_CORETYPE=Haswell NPY_DISABLE_CPU_FEATURES=AVX512F python -m unittest discover -s tests -p test_events11ag.py
```
