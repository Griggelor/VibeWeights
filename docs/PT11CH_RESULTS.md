# PT11CH und CI · Was lässt sich aus einer Cale-Antwort übernehmen?

> Diese Seite beschreibt den damaligen Stand. Der [direkte Gewichtsimport](PT11CR_RESULTS.md) und die [Übernahme in eigene Köpfe](PT11CT_RESULTS.md) laufen inzwischen ohne fremde Modelllaufzeit. Der frühere Aufnehmer für vollständige Antworten bleibt ein optionaler Vergleich.

**Ein beobachteter Rückwärtsschluss ist nutzbar. Er reicht für eine von vier Situationen.** Es gibt hier weder einen importierten Qwen-Gewichtsblock noch einen belegten Lauf des größeren R2-Modells. Für den direkten Transfer eines bereits gelernten Rechenschritts siehe [CG](PT11CG_RESULTS.md). Für den realen Hardwareversuch liegt der [lokale Aufnehmer](CALE11CI.md) bereit.

[Vorabplan](PT11CH_PLAN.md) · [Daten](evidence/pt11/bridge11ci/bridge.json) · [Schlusskopf](../src/vibeweights/implication11ch.py) · [Spurformat](../src/vibeweights/bridge11ci.py) · [Auswertung](../scripts/bridge11ci.py) · [Gegenproben](../tests/test_bridge11ci.py)

## Welche Information tatsächlich vom Spender stammt

Geprüfter [Cale-Stand a2c0a5f1](https://github.com/ParkingSoman/Cale_Experimentation/tree/a2c0a5f1e4fbc1ad5eaf836d8ae57fe6aa14ee4d). Die [zweite Zusatzfrage](https://github.com/ParkingSoman/Cale_Experimentation/blob/a2c0a5f1e4fbc1ad5eaf836d8ae57fe6aa14ee4d/labs/unified_smooth_lab/ultragen_corpus_and_ood.py#L121-L124) setzt voraus, dass Überhitzung den Ventilator einschaltet. Sie fragt nach dem Sensor bei aus- und eingeschaltetem Ventilator. In der [Messdatei](https://github.com/ParkingSoman/Cale_Experimentation/blob/a2c0a5f1e4fbc1ad5eaf836d8ae57fe6aa14ee4d/labs/local_mac_lab/pillar2_lab/out/m5_cold_u17d_1_raw32k_sub3b.json#L200) verneint der Spender die Überhitzung im ersten Fall. Den zweiten lässt er aus. Die [Erfassung](https://github.com/ParkingSoman/Cale_Experimentation/blob/a2c0a5f1e4fbc1ad5eaf836d8ae57fe6aa14ee4d/labs/local_mac_lab/pillar2_lab/eval_rcm_m5.py#L409-L425) übergibt die Frage und speichert die Antwort. Name des Versuchs und 2.961.235.520 Parameter passen zum kleinen Modell. Ein Gewichtehash fehlt. Die Beobachtung bezieht sich auf diesen Lauf.

Der Hauptlauf las die Originaldatei mit SHA-256 `4c285cc3df5de8a351605578fec07ee2d7230ac912eeef63d1d7752a501bf5cf`. Der Kontrolllauf mit dem kurzen eingebetteten Schlusssatz erzeugt dieselben Bewertungen. Das Feld `input_mode` unterscheidet beide Wege. Der Versuch wurde nach Sichtung der Antwort gewählt. Das ist eine Machbarkeitsprobe mit positiver Auswahlverzerrung. Für die breitere, überwiegend schwache Bilanz siehe [Archivprüfung](CALE_CORE_AUDIT.md).

**Unser Beitrag ist erheblich.** Wir ordnen den Satz einer binären, zeitgleichen Implikation zu, legen die Bindung der Variablen und die Verarbeitungsrichtung fest und isolieren den Schlusssatz. Die einzige aus dem Antworttext gelesene Entscheidung ist das Vorzeichen. Vertauschen der Aussage ändert die gelesene Polarität. Kein automatisches Verstehen der Aufgabe. Ein lineares Ausgabefeld mit vier möglichen Eingaben und drei Ausgängen übernimmt diese eine Beobachtung. Eine leere Zeile bedeutet fehlende Erfahrung, eine Stimme für Unentscheidbarkeit ist ein eigenes Signal. Der übertragbare Datensatz umfasst zwölf Bytes und 36 Bytes für Format und Prüfsumme. Eine Tabelle erreicht exakt dieselbe Wirkung.

## Was nach der Übernahme funktioniert

Bei 512 Aufgaben wurde eine vorgegebene Verkettung auf neue vorzeichenbehaftete Symbole angewendet. 32 Fälle je Länge 1, 2, 4 und 8 und Ausgangssituation. Die Reihenfolge ist gemischt, ein unabhängiger Zweig dient als Ablenkung. Der Prüfer zählt alle zulässigen Wahrheitsbelegungen auf. Die Inferenz kennt nur Kanten, Fakten und Frage. Bei erreichbarem Widerspruch blockiert sie. Das Verfahren ist kein vollständiger Erfüllbarkeitstest. Eine ausgebliebene Ableitung allein beweist keine Unentscheidbarkeit.

| Übernommene Information | Richtige von 256 zwingenden Antworten | Fehlende zwingende Antworten | Falsche Aussagen | Zurückhaltung bei 256 unentscheidbaren Fällen |
|---|---:|---:|---:|---:|
| Keine | 0 | 256 | 0 | 256 |
| Umgekehrte Polarität | 0 | 224 | 32 | 256 |
| Archiv, nur erste Teilfrage | 128 | 128 | 0 | 256 |
| Tabelle mit derselben Information | 128 | 128 | 0 | 256 |
| Vier lokal vorgegebene Situationen | 256 | 0 | 0 | 256 |

Alle 128 Rückwärtsschlüsse gelangen. Alle 128 Vorwärtsfälle blieben offen. Ein unzulässiger Umkehrschluss aus einem eingeschalteten Ventilator wurde nicht gezogen. Auch ein leerer Kopf schweigt dort. Die Spalte zur Zurückhaltung misst deshalb kein eigenständiges Verständnis von Ungewissheit. `missing_support` erfasst bei der Traversierung auch Nebenäste und Rückkanten. Diese Kennzahl kann trotz korrekter Antwort gesetzt sein.

## Größerer Spender und Aufnahmegrenze

Der [Adapter](../scripts/cale11ci.py) stellt 16 englische Fragen in unabhängigen Chats. Er übergibt pro Situation vier verschiedene Bezeichnerpaare. Das sind Varianten eines Musters. Für jede Situation müssen alle vier Ausgaben bei regulärem Ende nach Entfernung äußerer Leerzeichen exakt dasselbe zulässige Wort enthalten. Fehlende, mehrdeutige oder gekappte Antworten ergeben keine Stimme. Das Prüforakel bewertet vollständig dekodierte Kandidaten und ergänzt keine Lücke. Zusätzlich zur Kettenprüfung müssen auch die beiden ausdrücklichen Unentscheidbarkeitsantworten stimmen. Nur dann entsteht im neuen Ausgabeordner eine Kandidatendatei. Eine fremde Spur kann frei erstellt werden. Prüfsummen belegen Konsistenz und keine Urheberschaft.

Drei synthetische Protokolle prüfen die Auswertung. Vollständige lokale Antworten bestehen. Eine einzige abgeschnittene Antwort oder eine konsistent falsche Rückwärtsentscheidung verhindert den Export. [CLI-Tests](../tests/test_cale11ci.py) prüfen den Datentransport mit einem Testmodell. Das originale [Ladeprogramm](https://github.com/ParkingSoman/Cale_Experimentation/blob/a2c0a5f1e4fbc1ad5eaf836d8ae57fe6aa14ee4d/labs/decomposition/hyperlab/standalone_run.py) wurde statisch mit der Schnittstelle abgeglichen. Der echte 5,9B-Stand, MLX und Apple Silicon stehen hier nicht zur Verfügung. `supplied_trace` ist im Hauptbericht leer.

Die zusätzlich geprüfte [Kalibrierdatei aus dem frühen Archiv](https://github.com/ParkingSoman/Cale_Experimentation/blob/a2c0a5f1e4fbc1ad5eaf836d8ae57fe6aa14ee4d/archive/qwen4_early/purification_campaign/stream_m5.py) enthält Faktoren für eine Intervention an bereits berechneten Aktivierungen. Der zugehörige Code braucht das Grundmodell und die Expertenbanken. Wir haben diesen Fund als eigenständigen Logikspender verworfen. Ein Übertragen der Faktoren in beliebige Achsen des Empfängers wäre fachlich unbegründet.

**Entscheidung.** Nur die einzelne Beobachtung als kontrollierten Ausschlussversuch weiterführen. [CJ und CK](PT11CJ_RESULTS.md) prüfen ihren Nutzen und ihre Ersetzbarkeit. Keine Behauptung über autonome Regelentdeckung, Kostenersparnis des Sprachtrainings oder wissensfreies Denken.
