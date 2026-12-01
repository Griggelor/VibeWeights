# VibeWeights – fortlaufendes Entwicklungs- und Experimentjournal

Verbindliche Arbeitsweise ab v0.8.0.dev13 (Nutzeranforderung): Jede Implementierungsrunde dokumentiert Ausgangscommit, Hypothese, Versuchsaufbau, wesentliche Entscheidungen, Zwischenresultate einschließlich Fehlversuchen, Korrekturen, finale Test- und Messnachweise, Einschränkungen und nächste Arbeitspakete. Frühere Einträge und Evidenzdateien bleiben erhalten; neue Einträge ergänzen sie. Keine ausgedachten rückwirkenden Messwerte oder Testläufe. Dieses Journal ist eine Ergänzung zu `status.md`, den technischen Verträgen und den Rohdaten unter `evidence/`, nicht deren Ersatz. Neue Hypothesen und Ziele werden von nachgewiesenen Fähigkeiten getrennt.

## v0.8.0.dev13 — 28.11.2026: Kooperation → Gewichte

- **Basis:** `c075ebdb0b91419feb975ffa643c02c7949bd399` (dev12, 212 dokumentierte bestandene Tests). [Gruppenarbeit](GROUP_WORK_v08.md) und [Fragmentassimilation](FRAGMENT_ASSIMILATION.md) bleiben Grundlage.
- **Hypothese:** Eine tatsächlich erfolgreich zusammenarbeitende, durch lokale trainierte Köpfe gebildete Gruppe kann eine neue unabhängige Rechenkompetenz in Gewichten erhalten. Erste Testklasse: eindeutige zweistufige affine Komposition; additive Aufnahme statt Austausch der Eltern.
- **Implementierungsentscheidung:** Vorhandene Environment-, Catalog- und Population-Funktionen wiederverwenden. Persistenter GroupLearning-Job mit Run-Hashes, aktuellen Kopf-/Kernbindungen, Replay und unabhängigem holdout-Report. DIRECT-Konstruktion als erste überprüfbare Referenz, nicht als trainierte Destillation bezeichnen. Konservative Quarantäne-Lineage bleibt bestehen.
- **Zwischentest 1:** `pytest -q tests/test_group_learning_v08.py`: 4 bestanden, 1 fehlgeschlagen (9,16 s). Ursache: Im isolierten Testsubprozess wurde `AffineExpert` ohne obligatorische ID erzeugt (`KeyError: 'id'`); kein belegter Fehler der Gewichtskomposition. Testprogramm korrigiert, keine Abnahme abgeschwächt. Rohlog: `evidence/v08-group-learning-intermediate-1.log`.
- **Versuchsverschärfung:** Die dev12-Fixture enthielt absichtlich einen bereits vorhandenen Shortcut mit derselben mathematischen Funktion. Für dev13 wird er nicht angelegt, damit ein neues Artefakt nachweisbar ist. Bisherige Ablationstests behalten den Shortcut unverändert.
- **Zwischentest 2:** 5/5 gezielte Tests, 8,30 s. Erfolgreicher Neustart, keine unautorisierte Admission, 21/21 isolierte Berechnungen, Ablehnung überlappender Holdouts und falscher Abnahme, veraltetes Event blockiert, transitive Quarantäne, Wiederanlauf nach injizierter Build-Ausnahme. Rohlog: `evidence/v08-group-learning-intermediate-2.log`.
- **Separates Demo:** zwei freiwillige neuronale Mitglieder; 4 → 9 → 29 und 7 → 15 → 47. 2/2 Replay + 3/3 unabhängige Holdouts. 4 → 2 Parameter im Rechenpfad, neue Gesamtpopulation 76 → 84 Byte reiner FP32-Kerngewichte, keine Elternänderung. Build 14,064964 ms, Abnahme 18,830434 ms. Je 100/100 korrekte Abfragen, Median Eltern 494,7925 µs, Summe 380,763 µs. Gleicher äußerer Source-Guard; Einzelmessung auf CPU während Regression, nicht End-to-End- oder GPU-Benchmark. Vollständige Receipts und Rohdaten: [Demo](../evidence/v08-group-learning-demo.json).
- **Noch offen:** nur analytische DIRECT-Komposition, keine generische TRAINED-Destillation, kein autonomes Lernziel oder automatische Kopfaufnahme, kein gemeinsamer Job-ID- und Memory-/Learning-Transaktionsvertrag, keine indexierte transitive Quellenprüfung, kein reales Lehrmodell, keine fragmentbasierte Assimilation, Windows/GPU/Remote-CI ungetestet. Nächste Schritte: indexierter Abhängigkeitsgraph, sichere Transaktionen, trainierte Kompetenzübertragung, rekursive Rekrutierung und latente ABI/Fragmentexperimente.

- **Abschluss dev13:** 217/217 Gesamttests, 212 bisherige + 5 neue, 81,25 s. Vollständiger [Testnachweis](../evidence/v08-group-learning-summary.json) sowie [Rohlog](../evidence/v08-group-learning-tests.log) und JUnit-XML. Technischer Vertrag: [GROUP_LEARNING_v08.md](GROUP_LEARNING_v08.md).

## v0.8.0.dev14 — 28.11.2026: Indexierte Abhängigkeiten und inkrementelle Quellenprüfung

- **Basis:** `f5403c624ee37424adecc257fa7bf238153586dc` (dev13, 217 Tests). Lokale SHA-Prüfung der geänderten Ausgangsdateien gegen GitHub. Priorisiert den seit mehreren Runden offenen Quellenindex vor TRAINED-Gruppenkompetenzen und Rekrutierung.
- **Hypothese:** Deklarierte transitive Quellen und Elternkanten reichen aus, um bei unverändertem Bestand erneute Job-Snapshot-Prüfungen einzusparen und bei Revisionen gezielt die betroffenen Kompetenzen zu finden. Falsche oder überholte Quellen dürfen dabei nicht unbemerkt aktiv bleiben.
- **Entscheidung:** SQLite-Rückwärtsindizes aus unveränderlichen Jobs/Manifesten, lokal atomare Änderungsjournale per Trigger, Prozess-Checkpoint mit Sequenz/Token, vollständige Prüfung bei Start bzw. nicht nachvollziehbarem Journalanker. Keine vorgetäuschte Cross-DB-Atomarität. `record_conflict` nutzt den gleichen Index. `_check_sources` bleibt unverändert; identitätsfremde Manifeste werden zusätzlich gesperrt.
- **Zwischentest 1:** 37 bestanden, 5 fehlgeschlagen (23,88 s). Fehler ausschließlich `ModuleNotFoundError` in isolierten Subprozessen durch relativen `PYTHONPATH=src`. Absoluten Pfad gesetzt, keine Testabschwächung. [Rohlog](../evidence/v08-dependency-intermediate-1.log).
- **Zwischentest 2:** 5/5 gezielte Tests, 2,76 s; Index, Quellenrevision, Restart/Backfill, Rollback, neuer Nachfolger quarantänisierter Eltern, externe SQLite-Verbindung und Retry nach fehlgeschlagenem Audit. [Rohlog](../evidence/v08-dependency-intermediate-2.log). Anschließend zusätzlicher Test für reservierte Jobidentität und ungebundenes Manifest.
- **Zwischentest 3:** 48/48 in 24,29 s; sechs neue Tests plus relevante bestehende Lern-/Relations-/Konflikt-/Global-Relearning-/Gruppenkonsolidierungstests. [Rohlog](../evidence/v08-dependency-intermediate-3.log).
- **Demo:** 100 Lernexperten + 3 Folgeexperten. Je 100 alternierende Guard-Messungen: inkrementell ohne Änderung Median 53,3935 µs, vollständiger Pfad 10.780,7655 µs (0 vs 100 erneut geprüfte Lernjobs). Eine Korrektur: 1 Job geprüft, 4 Experten quarantänisiert, 99 weiterhin resident; 2.445,846 µs einschließlich Quarantäne. Alle Gewichts-Hashes unverändert. Vollaudit danach ohne weitere Sperren. Kein End-to-End-/GPU-Benchmark, kein Nachweis für Tausende Experten. [Rohdaten](../evidence/v08-dependency-demo.json).
- **Zwischentest 4:** Erster Gesamtlauf durch Ausführungszeitlimit unterbrochen; kein finales Ergebnis, [Teilprotokoll](../evidence/v08-dependency-intermediate-4.log). Gesamtlauf separat wiederholt.
- **Abschluss dev14:** 223/223 Tests, 217 bisherige + 6 neue, 76,77 s, Linux CPU, Python 3.13.5, SQLite 3.46.1, PyTorch 2.10.0. [Testnachweis](../evidence/v08-dependency-summary.json), [Rohlog](../evidence/v08-dependency-tests.log), JUnit-XML. [Technischer Vertrag](DEPENDENCY_INDEX_v08.md).
- **Grenzen/nächste Schritte:** Nur deklarierte Abhängigkeiten, vertrauenswürdiger Einzelowner, Startprüfung linear, Journale wachsen, sonstige Katalogscans verbleiben. Keine physische GPU-Residency, Windows, reale LLM-/Fragmentassimilation oder Remote-CI geprüft. Gemeinsamer Source-/REMEMBER-/Learning-Transaktionsvertrag und Recovery über DB-/Dateigrenzen bleiben P0; anschließend TRAINED-Gruppenkompetenzen und rekursive Rekrutierung. Keine automatische Löschung, keine Änderung der drei regulären Residency-Klassen.

## v0.8.0.dev15 — 28.11.2026: Gemeinsamer Source-/REMEMBER-Schreibpfad

- **Basis:** `bd305958e849b6d9bd6d94bb0c1a679dd193d0f7` (dev14, 223 bestandene Tests). Der gemeinsame Source-/REMEMBER-Vertrag war P0; die Indexarchitektur und alle additiven Lebenszyklusregeln bleiben bestehen.
- **Befund/Hypothese:** Population verweigerte REMEMBER auf gebundener Source-DB; öffentliches verschachteltes `store` konnte einen vorhandenen Lock durch fehlgeschlagenes BEGIN zurückrollen. Ein Guard-gebundener, atomarer Schreibpfad mit Receipt soll Speicherergebnisse sicher mit ihrer Quellenbasis verbinden.
- **Entscheidung:** Bestehendes Environment weiterverwenden. `MemoryRunTransaction` nutzt den äußeren Source-Guard und dieselbe SQLite-Verbindung; neuer Record, Head, Indexereignisse und Run-Receipt werden gemeinsam committed. Keine externe EventLedger-Doppelschreibung. Stabile optionale Run-ID, historische Receipts, keine doppelte Ausführung. Öffentliche verschachtelte Writes verweigern, bevor eine eigene Transaktion beginnt. Konservative Provenienz aller vorgeschlagenen Ausgaben, geladenen Memory-Records und deklarierter Kern-/Quelleneltern; 64 Record-/512 Experten-Budget. Fehlerhafte Läufe bleiben ohne freigegebene Antwort/Erkenntnis; Scope-Ausweitung wird abgelehnt.
- **Zwischentest 1:** `pytest -q tests/test_memory_transaction_v08.py tests/test_knowledge_v07.py tests/test_dependency_index_v08.py` mit absolutem PYTHONPATH und CPU-Threadlimits: 30/30 in 10,21 s (7 neue + 23 Regressionen). [Rohlog](../evidence/v08-memory-transaction-intermediate-1.log). Keine gezielten Testfehler. Der interaktive Toolaufruf für den Gesamtlauf war nicht unterstützt; der Gesamtlauf wurde danach im lokalen Prozess mit expliziter Exit-Datei gestartet und bis zum Abschluss geprüft. Kein Software-Testfehler aus diesem Toolproblem abgeleitet.
- **Zwischenergebnisse:** Zwei echte `os._exit(73)`-Prozessabbrüche direkt vor/nach Source-Commit. Vor Commit: Record, Head und Receipt nicht vorhanden, gleiche ID erneut ausführbar. Nach Commit: Record und Receipt nach Neustart vorhanden, gleiche ID blockiert. Fehler nach Receipt-Insert rollt auch Indexevent zurück. Spätere Ursprungsrevision entwertet den gespeicherten Wert im Live-Read und quarantänisiert beide abhängigen Experten. Historisches Receipt bleibt unverändert. Konkurrierende Verbindung und öffentliche verschachtelte Writes getestet; äußerer Lock bleibt erhalten. Separater EventLedger und verschachtelter Guard abgelehnt.
- **Abschluss dev15:** 230/230 CPU-Tests, 223 bisherige + 7 neue, 78,18 s. [Technischer Vertrag](MEMORY_TRANSACTION_v08.md), [Testnachweis](../evidence/v08-memory-transaction-summary.json), [Rohlog](../evidence/v08-memory-transaction-tests.log), JUnit-XML. Keine neue Geschwindigkeitsmessung, keine behauptete vollständige Cross-DB-Atomarität.
- **Grenzen/nächste Schritte:** Vertrauenswürdiger Einzelowner, test-only Python-REMEMBER-Adapter über reale affine Gewichte, kein neuronaler Memory-Kopf. Nur deklarierte Provenienz, keine automatische semantische Faktenzuordnung oder automatische Aufnahme des Run-Records in Learning-Jobs. Manuelle Expertenquarantäne ohne Quellenrevision entwertet nicht automatisch einen unabhängig verifizierten Memory-Record. Source-/REMEMBER-Pfad integriert; vollständige Katalog-/Datei-Recovery, gemeinsame Jobidentitäten und Journal-Kompaktierung offen. TRAINED-Kompetenztransfer, rekursive Rekrutierung, latentes Interface und Fragmentversuche folgen. Keine echte LLM-/Fragment-/GPU-/Windows-/Remote-CI-Abnahme. Keine Änderung der drei regulären Residency-Klassen oder der additiven Konsolidierung.

## v0.8.0.dev16 — 28.11.2026: TRAINED-Kompetenztransfer aus Kooperation

- **Basis:** `07fae5c21e6c531d669ce7a70944fa1feff746f5` (dev15, 230 Tests). Geänderte Code-/Journal-Ausgangsdateien gegen die bekannten Git-Blob-SHAs geprüft. Priorisiert neuronales Einlernen statt weiterer Infrastruktur-Slices.
- **Hypothese:** Verifizierte Gruppenergebnisse reichen für einen eigenständigen neuen affinen Experten ohne analytische Übernahme von Elterngewichten. Eigene Methode `TRAINED` ergänzt unverändert `DIRECT`. Zwei Replay-geprüfte Run-Receipts liefern Input/Output; keine Elternmatrix oder Holdout-Sollwerte an den Optimierer. Nullinitialisierung, standardisierte Eingaben, CPU-Float64-SGD, FP32-Export, voller affiner Rang und begrenzte Sample-/Parameter-/Schrittzahl. Neue Gewichte und Eltern-Hashbindung, getrennte Freigabe und unabhängige Holdout-ID. Keine automatische Löschung.
- **Zwischentest 1:** 11/11 Tests in 12,78 s (6 neue + 5 bestehende GroupLearning-Tests), [Rohlog](../evidence/v08-trained-group-intermediate-1.log). Keine unbeabsichtigten Testfehler; gezielte Untertrainings-, Rangdefizit-, Holdout- und Recovery-Negativtests erwartungsgemäß erfolgreich. Simulierter Abbruch nach Stats-Commit vor Artefakt, Wiederaufnahme mit identischer Policy/Stats; kein neuer echter Prozessabbruchtest. Analytische Komposition im TRAINED-End-to-End-Test absichtlich gesperrt.
- **Lernkurve:** Samples (4,29), (7,47). Initial 762,5; 1 Schritt 428,90625; 4 Schritte 76,33609771728516; 16 Schritte 0,07659497461198289; 64 Schritte 7,763928838667247e-14; 256 Schritte 7,888609052210118e-29. Separat neu initialisierte Läufe mit gleicher Policy; kein nachträglicher Gewichts-Overwrite. FP32-Export 6x+5. Ein Schritt wird in unabhängiger Abnahme abgelehnt. Rangdefizit ebenfalls verweigert. Multivariat 2 Ein-/2 Ausgänge, vier Trainingsfälle und drei neue Testpunkte beim Trainer allein.
- **Demo:** 2/2 Replay und 3/3 Holdouts, 96/96 weitere neue Eingaben (keine Trainings-/Holdout-Inputs), Nullgewichtskontrolle 0/96. Frischer Subprozess 41/41 Punkte (inkl. einiger Trainings-/Holdoutwerte) nur mit neuer SafeTensors-Kopie. Elternartefakte unverändert, 4 → 2 Parameter für gemeinsame Berechnung, tatsächlicher Kernbestand 76 → 84 Byte. Einzelmessung Build 50,071 ms / Admission 8,695 ms während Regression; keine belastbare Laufzeitaussage oder GPU-Messung. [Rohdaten](../evidence/v08-trained-group-demo.json).
- **Abschluss dev16:** 236/236 lokale CPU-Tests, 230 bisherige + 6 neue, 89,21 s. [Technischer Vertrag](TRAINED_GROUP_v08.md), [Testnachweis](../evidence/v08-trained-group-summary.json), [Rohlog](../evidence/v08-trained-group-tests.log), JUnit-XML. Keine unbeabsichtigten Testfehler in dieser Runde.
- **Grenzen/nächste Schritte:** Affine Modellklasse vorgegeben; kein Nachweis von Transfer außerhalb dieser Familie, semantischer oder nichtlinearer Kompetenzentdeckung. Nullgewichtskontrolle nicht budgetgleiche trainierte Baseline; eigenständige Orakel-ID ist nur Host-Vertrag, keine garantierte Unabhängigkeit. Host startet Jobs, Source-Lock bleibt während Training gehalten; keine neuen Wahrnehmungsköpfe, keine autonome Rekrutierung, kein allgemeines Cross-DB-Commit. Invalides Dataset kann Job-ID reservieren. Rekursive Rekrutierung, neue Köpfe, nichtlineare Transferexperimente, latente ABI und praktischer Fragmenttest folgen. Keine reale LLM-/Fragment-/GPU-/Windows-/Remote-CI-Abnahme.

## v0.8.0.dev17 — 28.11.2026: Wiederbeteiligung gelernter Experten

- **Basis:** `8f55674e8e4492d182b06185638c3f6565aa6775` (dev16, 236 Tests). Vier geänderte Ausgangsdateien gegen bekannte Git-Blob-SHAs geprüft. Priorisiert Wiederbeteiligung und erneuten Kompetenztransfer statt erneuter Infrastruktur-Slices.
- **Hypothese/Entscheidung:** Ein freigegebener Summenexperte kann über einen separat trainierten Wahrnehmungskopf erneut kooperieren und zu einer weiteren Kompetenzgeneration beitragen. Bestehende Event-, Kopf-, GroupWork- und GroupLearning-Verträge wiederverwenden. `publish_group_knowledge` ergänzt KNOWLEDGE um hashgebundene GroupLearning-Freigaben; Status, deklarierte Eltern, Report und Job prüfen. Keine implizite Kopf-, Lern- oder Freigabeberechtigung durch Veröffentlichung. Keine neue Modellklasse oder Runtime.
- **Zwischentest 1:** 11/11 Tests in 6,99 s (4 neue + 7 bisherige Eventtests). [Rohlog](../evidence/v08-recursive-group-intermediate-1.log). Keine unbeabsichtigten Fehler. Negativtests: STAGED/abgelehnter Kern nicht ankündigbar, Kopf nicht an STAGED-Kern bindbar, Quarantäne eines Vorfahren sperrt Folgeimpuls und Ausführung, abweichender Freigabehash sperrt Event. Wiederholte Veröffentlichung ist idempotent.
- **Experiment:** `student` (6x+5) und `tail` (4z-1) schlagen über separat trainierte Köpfe dieselbe Gruppe `next` vor, ursprüngliche Gruppe `research` bleibt sichtbar. Die neuen zwei Gruppenergebnisse (2,67), (5,139) führen per 256 SGD-Schritten zu `grandstudent` (24x+19); Initialverlust 5952,5, final 5,048709793414476e-29 vor FP32-Export. 3/3 Holdouts, 36/36 zusätzliche disjunkte Recheninputs nach Neustart. Zwei neue Köpfe je 32/32 disjunkte Abnahmefälle; Kopfverlust 0,6931471825 → 0,0204040818 (512 SGD-Schritte). Sechs Eventzustellungen im ersten Tick; zweite Generation schlägt Gruppe `third` nach Neustart vor. Dritte Gruppe noch ohne ausgeführten Lernauftrag. Alle zuvor vorhandenen Gewichtsartefakte unverändert. [Rohdaten inklusive Run-Receipts](../evidence/v08-recursive-group-demo.json), [technischer Vertrag](RECURSIVE_GROUP_v08.md).
- **Abschluss dev17:** 240/240 lokale CPU-Tests, 236 bisherige + 4 neue, 89,12 s. [Testnachweis](../evidence/v08-recursive-group-summary.json), [Rohlog](../evidence/v08-recursive-group-tests.log), JUnit-XML. Keine unbeabsichtigten Testfehler in dieser Runde.
- **Grenzen/nächste Schritte:** Host autorisiert weiterhin Kopftraining, Gruppenlabels, Tasks, Jobs und globale Veröffentlichung. Die neue Event-Art nutzt KNOWLEDGE mit GroupLearning-Payload, keine automatische rekursive Einladung aus laufender Gruppe. Künstliche binäre Features, affine Kerne, keine neue physische Residency-Messung, kein Vergleich gegen budgetgleiche trainierte Baselines. Nächste Schritte: rekursive gezielte Rekrutierung, nichtlineare transferierbare Kompetenzen, latente ABI und erster praktischer Fragmenttest; vollständige Cross-DB-Recovery bleibt offen. Kein LLM-/Fragment-/GPU-/Windows-/Remote-CI-Nachweis. Unveränderte additive Lernregeln und unabhängige Selektion.

## v0.8.0.dev18 — 28.11.2026: Kandidat für gezielte Rekrutierung (nicht abgenommen)

- **Basis:** `668fd486c0990f3ebaba4caba438a74b791f68fa` (dev17, 240 dokumentierte CPU-Tests).
- **Entscheidung:** Kleinster integrierter Slice für rekursive Rekrutierung: fehlender deklarierter Eingang aus fehlerfrei stagnierendem GroupWork-Receipt, hashgebundener RECRUIT-Impuls auf vorhandenem Bus, Tiefe maximal vier, v2-Perception-Köpfe mit drei weiteren binären Merkmalen. Kein zentraler Router, keine automatische Head-/Kernfreigabe. Host publiziert und startet Folgeläufe; alte v1-Köpfe bleiben unverändert.
- **Blocker:** Git-Klon lokal fehlgeschlagen (DNS für github.com). Branch-Änderungen über GitHub-Schnittstelle. Keine lokale Suite ausgeführt. Isolierter CPU-PyTorch-Regeltest: zwei affine Klassifikatoren mit je 256 Trainingseingaben und 256 disjunkten Holdouts, 512 SGD-Schritte, je 256/256 richtige Holdouts; kein Integrationsnachweis. Zwei neue Integrationstests geschrieben, Ergebnis noch unbekannt. Keine Versionserhöhung oder Änderung früherer Evidenz.
- **Nächste Schritte:** CI/gezielte Suite abnehmen, ggf. korrigieren, vollständigen Nachweis erstellen und erst dann dev18 finalisieren. Lokale autonome Request-Generierung, Wiederaufnahme und gemeinsame Budgets weiterhin offen. [Technischer Vertrag und Testplan](TARGETED_RECRUITMENT_v08.md).

### dev18 – erste tatsächliche Remote-CI und Installationskorrektur

- **CI-Zwischentest 1:** [Run 46139264831](https://github.com/Griggelor/VibeWeights/actions/runs/46139264831), Kandidat `301ed10e06d2c10204e724b3fe5b39d526cc906a`: je 116 bestanden / 126 fehlgeschlagen unter Ubuntu und Windows mit Python 3.12/3.13. 123 Fehler pro Job melden fehlendes NumPy, drei Prozessabbruchtests melden vorzeitigen Exitcode 1 statt 73. SafeTensors 0.7.0 importiert NumPy bei der Tensorserialisierung; die Abhängigkeit war im Paket und der CI-Installation nicht deklariert. Kein funktionales Urteil über neue oder alte Gewichtslogik daraus abgeleitet.
- **Korrektur:** NumPy als Laufzeitabhängigkeit (`>=1.26,<3`) deklariert, CI installiert Projektabhängigkeiten statt `--no-deps`, zusätzlich `pip check`. Keine Änderung oder Abschwächung der fachlichen Tests. Commits `5bf8f9422a4a95cee18d4509581823749c944019` und `f169442e11596b45b88ee65ff307ae147003fa62`. Wiederholung [Run 46140991996](https://github.com/Griggelor/VibeWeights/actions/runs/46140991996), zum Dokumentationszeitpunkt nicht abgeschlossen.
- **Isolierte Wiederholungsmessung:** PyTorch 2.10.0+cpu, NumPy 2.3.5, SafeTensors 0.7.0. Je 256 Trainingsfälle, 256 disjunkte Holdouts, 512 SGD-Schritte mit lr=0,5 und Nullinitialisierung, SafeTensors-Roundtrip. Consumer-Regel 0,6931471825 → 0,0366663486; Provider-Regel 0,6931471825 → 0,1180525348, je 256/256 Holdouts. Kein Produktionspfadnachweis. [Maschinenlesbare Zwischenevidenz](../evidence/v08-targeted-recruitment-ci-initial.json).
- **Offen:** korrigierten CI-Lauf auswerten, mögliche Folgefehler korrigieren, erst bei bestätigter Gesamtevidenz dev18 finalisieren. Lokaler Git-Klon weiterhin durch DNS blockiert. Main unverändert.

### dev18 – zweite CI-Runde und Katalog-/Knowledge-Boundary

- **CI-Zwischentest 2:** [Run 46140991996](https://github.com/Griggelor/VibeWeights/actions/runs/46140991996) auf `f169442e11596b45b88ee65ff307ae147003fa62`. Installation mit NumPy erfolgreich. Ubuntu/Python 3.13: 240 bestanden, 2 fehlgeschlagen, 64,59 s; Ubuntu/Python 3.12: 240 bestanden, 2 fehlgeschlagen, 68,34 s. Beide neuen Rekrutierungstests scheitern in `_recruitment_payload` mit `ContractError: group work required`. Windows-Läufe zum Zeitpunkt der Auswertung noch in Arbeit. Kein weiterer NumPy-Fehler in den abgeschlossenen Linux-Läufen.
- **Root Cause:** `LearningEvents.db` ist die Knowledge-/Source-DB; `GroupWork.db` und `PerceptionHeads.db` sind die Katalog-DB (`KnowledgeLearning.db`). Die neue Methode las die Run-Receipts sowie Kopfbindungen fälschlich über `LearningEvents.db`. Die Eventmitgliedschaft gehört dagegen weiterhin in die Source-DB.
- **Korrektur:** [Commit 0711502](https://github.com/Griggelor/VibeWeights/commit/0711502f47df2caa66daa6c40486462dc99f7c15) verwendet `self.learning.db` für Receipt-/Kopf-Abfragen und unverändert `self.db` für Mitgliedschaften. Kein Schemawechsel, keine Datenmigration, keine Testabschwächung. Neuer [CI-Lauf 46141227674](https://github.com/Griggelor/VibeWeights/actions/runs/46141227674) gestartet, Ergebnis noch offen.
- **Isolierte Gegenprobe:** sieben lokale unittest-Fälle gegen eine manuell übernommene Kopie der korrigierten Methode, zwei getrennte echte SQLite-In-Memory-Datenbanken und Test-Doubles für Manifest, Population, Parent-Liveness und Hash-Hilfsfunktion. 7/7 in 0,013 s: korrekte DB-Trennung, fehlendes Receipt, fehlende Mitgliedschaft, fehlender Kopf, beschädigtes Receipt, bereits vorhandener Eingang und Tiefenlimit. Kein Import des Produktionsmoduls und kein Ersatz für CI; der Git-Klon scheitert weiterhin an DNS.
- **Nächster Schritt:** korrigierten Integrations-/Regressionslauf abnehmen, erst dann dev18 finalisieren. Danach opt-in lokale Initiierung eines Request-Impulses aus einer stagnierenden Kooperation, ohne den Host einen konkreten Requester wählen zu lassen; separate Freigaben, Herkunftsbindung und Budgets bleiben verpflichtend. Keine Behauptung bereits autonomer Rekrutierung.

### dev18 – Windows-Zielplattform und kanonische Artefakte

- **CI 46141227674**, Codebasis `0711502f47df2caa66daa6c40486462dc99f7c15`: Linux/Python 3.13 242/242 (53,92 s), Linux/Python 3.12 242/242 (63,55 s), beide inklusive Artefakt-Rebuild und aller Smoke-Tests erfolgreich. Windows/Python 3.13 241/242 (203,84 s), Windows/Python 3.12 241/242 (191,47 s). Einziger Fehler: `test_head_reproduction`, neu erzeugtes JSON nutzt CRLF statt kanonischem LF. Beide neuen Rekrutierungstests bestanden auch auf Windows. Keine Gewichtsänderung.
- **Korrektur:** explizites `newline='\\n'` in Coalition-Manifestgenerator, bestehender strenger Bytes-Vergleich bleibt unverändert. Commit `2a8d1753c555f5602233eea72097f914c434a15c`, [CI 46141672717](https://github.com/Griggelor/VibeWeights/actions/runs/46141672717) gestartet, Ergebnis offen.
- **Zielsystem:** Windows 11 / AMD Strix Halo (Nutzervorgabe). CPU-CI ist Basisprüfung, keine GPU-/UMA-Abnahme. Lokaler Container: Git, cURL und Python-Namensauflösung unabhängig erneut geprüft, DNS-Fehler auch für andere öffentliche Domains. GitHub-Connector funktioniert; kein Fehler des Zielrechners.

### dev19 – Geräte-Abnahme zusätzlich zur lokalen Rekrutierung

- Basis `a352250fa350a2196af8e79a1ff313c6df7184ae`; lokale Request-Initiierung und Batch-Recovery gemäß `docs/LOCAL_RECRUITMENT_v08.md`. Windows-LF-Fix übernommen (`7dc16f8f34ac93657cffa9ae365246420ea4e49e`).
- Neu: `scripts/probe_population_device.py` (`0e3f3dce4f5953f29b47e1eb44aeec5e791258e5`), explizites CPU-/torch.cuda-Gerät, tatsächliche Tensorresidenz, Inferenz, Archivierung und Wiederaktivierung nach Neustart, keine CPU-Fallbacks. CI-CPU-Probe und JSON-Evidenz (`bfa19d895cd073246e36d8108d190e0686070478`). `docs/TARGET_WINDOWS_STRIX_HALO.md` definiert Abnahmestufen. Keine tatsächliche GPU-Ausführung oder Performancebehauptung. Dev19 noch nicht abgenommen.

### dev20 – trainierbare lokale Anfrageentscheidung

- **Basis:** dev19-Kandidat `a3e2d5b3d31d0075003d7532c08760c5a9051c59`. Hypothese: separat trainierte Experten können in derselben fehlenden Eingabesituation unterschiedlich entscheiden (Request vs. Abstention). Keine zentrale Auswahl.
- **Methode:** eigener CPU-SGD-Request-Head, vier lokale binäre Merkmale, unabhängige Holdouts, unveränderliche Core-/Head-/Report-Bindung, keine symbolische Ersatzentscheidung. Integriert als opt-in learned policy; vollständiger Batch, erneute Gewichtsentscheidung bei Dispatch und Liveness. Vier neue Tests inklusive Neustart, Korruption und Ablehnung.
- **Messung:** isoliertes PyTorch-Experiment 2.10.0+cpu, 512 SGD-Schritte, je 8 Trainings- und 8 disjunkte Holdout-Fälle, finale Verluste 0,06857049465179443 und 0,10157248377799988, jeweils 8/8 korrekt. Produktionspfad noch nicht ausgeführt. Details: [NEURAL_REQUEST_HEADS_v08.md](NEURAL_REQUEST_HEADS_v08.md).
- **Grenzen:** künstliche Host-Labels, CPU-Referenz, keine allgemeine semantische oder autonome Aufgabenfortsetzung. Windows-CI und GPU-Abnahme bleiben Pflicht. Lokaler Git-Klon und DNS unabhängig erneut geprüft und blockiert.

### dev21 – gebundene automatische Aufgabenfortsetzung

- **Basis:** dev20-Kandidat `14bc45df97f5c273fe8cd36eea8e2f7ba83a5965`. Hypothese: Ein typisierter Auftrag kann über lokal initiierte Folgeevents ohne Host-Auswahl des Child-Events weiterbearbeitet werden.
- **Methode:** `RecruitmentContinuation` mit unveränderlicher Task-/Oracle-/Budget-Bindung, deterministischem Event-Sweep ohne fachliche Auswahl, ursprünglicher Gruppenkey als Datengrenze, vollständige Zustellung vor Gruppenlauf, persistente Budgetreservierungen und Wiederaufnahme vorhandener Receipts. Historische Resultate niemals als neue verifizierte Antwort. Vier neue Tests inklusive fremder Gruppe und Fault Injection. [Vertrag und Versuchsplan](TASK_CONTINUATION_v08.md).
- **CI:** Nur Main-Push und Pull-Request plus manueller Dispatch; überholte Revisionen desselben PR werden abgebrochen, keine Matrix-/Testreduktion. Dev18: 242/242 auf allen vier Plattformkonfigurationen in Lauf 46141672717; Windows-Rebuild und Smokes zum Schreibzeitpunkt noch offen. Dev19: beide Linux-Jobs 245/245 auf vorherigem Stand. Dev20/21 Integration noch offen. Kein neuer behaupteter Messwert für dev21.
- **Grenzen:** Keine allgemeine Planung, kein GPU-Nachweis, Validatorcode bleibt Host-Attestation. Nächster Schritt sequenzielle Abnahme, danach nichtlinearer Kompetenztransfer.

### dev18 – vollständige CPU-CI-Abnahme

- Getesteter Codecommit `2a8d1753c555f5602233eea72097f914c434a15c`, [Run 46141672717](https://github.com/Griggelor/VibeWeights/actions/runs/46141672717): vier erfolgreiche Jobs. Windows 3.12 242/242 in 221,09 s, Windows 3.13 242/242 in 228,33 s, Ubuntu 3.12 242/242 in 65,21 s, Ubuntu 3.13 242/242 in 38,78 s. Alle Artefakt-Rebuilds, Language-, Application-, Exploration-, Environment- und Memory-Smoke-Tests erfolgreich. [Maschinenlesbarer Nachweis](../evidence/v08-targeted-recruitment-ci-final.json).
- Versions-/Statusmetadaten danach auf dev18 aktualisiert. Der Codecommit nach der LF-Korrektur ist funktional vollständig geprüft; Metadatencommit erhält eigene CI. Kein GPU-/UMA-Echtlauf. Nachfolgende Kandidaten dev19/20/21 separat, keine implizite Abnahme.

### dev21 – vollständige CPU-CI-Abnahme und Release-Metadaten

- Getesteter Commit `bce96a02ff120610ea770160a607ec0f8fb6c33c`, [Run 46142418702](https://github.com/Griggelor/VibeWeights/actions/runs/46142418702): Windows 3.12 253/253 (229,81 s), Windows 3.13 253/253 (254,43 s), Ubuntu 3.12 253/253 (49,18 s), Ubuntu 3.13 253/253 (61,04 s). Alle vier Geräteproben, Artefakt-Rebuilds und Smoke-Tests erfolgreich. [JSON-Evidenz](../evidence/v08-task-continuation-ci.json). Enthält die vollständige dev19/20-Funktionalität. dev20 eigenständiger Run 46142403133 ebenfalls vier grüne Jobs; dev19 eigenständiger Run 46142395098 zum Erfassungszeitpunkt teilweise offen.
- dev18 exakter Release-Head CI 46142329650 vollständig erfolgreich; PR #1 in main übernommen (74094396d80d07db914f3f6a20b1dcd8cb324). Dev21 Versionsmetadaten jetzt auf dev21 aktualisiert; erneute Exact-Head-CI erforderlich. Keine GPU-/UMA-Echtlaufabnahme.

### dev22 – quadratischer nichtlinearer Kompetenztransfer

- Basis dev21 `bce96a02ff120610ea770160a607ec0f8fb6c33c`, Implementierung `ca1bf36057cfdf136b4dce5ef27a702a0999cfdc`. Hypothese: aus validierten nichtlinearen Gruppenbeobachtungen ohne Elterngewichte ein unabhängiges quadratisches Artefakt trainieren. Feste Feature-Basis, CPU-SGD, disjunkte Abnahme, tatsächliches Parameterbudget, bestehende Quellenbindung und Quarantäne.
- Lokale isolierte Messungen (Torch 2.10.0+cpu, ein Thread): univariat 512 Schritte, Verlust 654,5 → 2,6145104287324965e-29, fünf disjunkte Holdouts exakt. Multivariat 1024 Schritte, voller Rang sechs, Verlust 38,611111111111114 → 6,89157651922245e-30, Kreuzterm gelernt, ein zusätzlicher disjunkter Test exakt. [Messwerte](../evidence/v08-quadratic-transfer-isolated.json). Standalone mathematische Gegenprobe, nicht Produktionsimport.
- Vier neue Integrationstests (`701355d35255ff472eca4d345b53c427b5112fd7`), technische Dokumentation (`7b0e274d28cafe05194396aedce1f60184842fee`). Ein erster atomarer GitHub-Schreibversuch wurde durch RemoteProtocolError unterbrochen; Dateiabfrage bestätigte keine Veröffentlichung, anschließend getrennte erfolgreiche Commits. CI noch nicht abgenommen. [Vertrag und Grenzen](QUADRATIC_TRANSFER_v08.md). Kein allgemeiner Deep-Learning-/Fragment-/GPU-Nachweis. Weiter: vollständige Abnahme, größere nichtlineare Modellklasse, danach strukturelle Assimilation.

- **dev22 additional integrity gate:** during static inspection, identical raw coefficient tensors could otherwise identify both an affine and a quadratic operation. Nonlinear artifacts now bind the fixed feature contract and logical input width inside the hashed SafeTensors bytes; loader checks the metadata, legacy affine serialization remains unchanged. Added a fifth test for hash distinction and manifest operation substitution; CI result open.

### dev22 – vollständige CPU-CI-Abnahme

- Getesteter Commit `aac7a2aa02c6980d0a4454cc4a30dd151e32da3d`, [Run 46143869357](https://github.com/Griggelor/VibeWeights/actions/runs/46143869357): vier erfolgreiche Jobs je 258/258 Tests. Windows 3.12 227,17 s, 3.13 348,14 s, Linux 3.12 60,82 s, 3.13 59,49 s. Geräteprobe, Artefaktreproduktion und alle Smoke-Tests erfolgreich. [JSON-Evidenz](../evidence/v08-quadratic-transfer-ci.json).
- dev21 exakter Release-Head CI 46143757749 vollständig erfolgreich, PR #4 in main übernommen (719a9bc15c2af52e83bd0a75deb977ffb3388061). dev22 Versionsmetadaten jetzt auf dev22 aktualisiert, erneute Exact-Head-CI erforderlich. Keine Strix-Halo-GPU-Abnahme.

### dev23 – trainierbare verdeckte ReLU-Schicht

- Basis dev22 `aac7a2aa02c6980d0a4454cc4a30dd151e32da3d`; Implementierung `0d9debece0e7c9cd53f828639af80f383dc782a0`, vier Integrationstests `4f26719732b4d79d9b9eb881ee8d4e7fd2ea705f`. Host wählt Hidden-Width, Trainer optimiert alle vier Tensoren ausschließlich aus beobachteten Paaren, operationgebundener Artifact-Hash, tatsächliche Tensorbytes, bestehender Quellen-/Abnahmevertrag.
- Zwischenfehler: neun Varianten des ersten Integer-Gitters verfehlen die Holdout-Toleranz, auch bei nahezu Null Trainingsverlust. Revidiertes Halbpunktgitter, seed 7, 256 LBFGS-Schritte: Width 1 und 2 je 17/17 Training + 6/6 Holdouts; Width 4 nur 4/6 Holdouts trotz 17/17 Training. Keine Lockerung der Toleranz. Width 2 zusätzlich 65/65 Viertelgitter (überlappt teilweise). Isolierte lokale mathematische Versuche, keine Produktionsintegration; Holdouts in der Entwicklungsphase eingesehen, kein unberührter Post-Selection-Benchmark. [Rohdaten](../evidence/v08-mlp-transfer-isolated.json), [Vertrag](MLP_TRANSFER_v08.md).
- CI-Abnahme noch offen. Keine autonome Architekturwahl, allgemeine Deep-Learning-Kompetenz, Fragmentassimilation oder GPU-/UMA-Abnahme.

### dev23 – vollständige CPU-CI-Abnahme

- Getesteter Commit `972a8d3413a6d15236b8d357d4763d0b77ab4407`, [Run 46145571563](https://github.com/Griggelor/VibeWeights/actions/runs/46145571563): 262/262 je vier Jobs. Windows 3.12 237,90 s, 3.13 295,01 s, Ubuntu 3.12 82,36 s, 3.13 79,65 s. Alle Geräteproben, Artefaktreproduktion und Smoke-Tests erfolgreich. [JSON-Evidenz](../evidence/v08-mlp-transfer-ci.json).
- dev22 exakter Release-Head CI 46145498894 vollständig erfolgreich; PR #5 in main übernommen (3c99e38065a051fbd9e77270a0b3f54e0203cdfc). dev23 Metadaten auf dev23 aktualisiert; erneute Exact-Head-CI erforderlich. GPU-/UMA-Abnahme offen. Nächster Schritt: A0 strukturorientierte Blindfragmentierung gemäß FRAGMENT_ASSIMILATION.md, keine vorweggenommene Assimilationsbehauptung.

### dev24 – A0 Qwen3-Fragmentimport

- **Basis:** dev23 Release-Metadaten `0d790de241a0ed769defa57c168f0be356068614`; dev23 Code-CI 262/262 je vier Jobs. Hypothese gemäß FRAGMENT_ASSIMILATION.md: strukturorientierte Blind-Schnitte in vollständige Decoderblöcke erhalten Ausführbarkeit und Originalparität; reine Rohbyteschnitte nicht als Experten deklarieren. Modell Qwen3-0.6B-Base, fixierte Revision da87bfb608c14b7cf20ba1ce41287e8de496c0cd, Apache-2.0; upstream Konfiguration und Transformers 4.57.1 Schnittstellen eingesehen.
- **Methode:** `qwen3_fragments.py` (9b6e029972ff9547f69d673cc409508cff389abe, 82733e93ec70f64b0a7f11a1d4ff55ebacb8692f), unveränderte SafeTensors-Parameter, hashgebundene Lizenz-/Config-/Quellprovenienz, 6/8/16 Blockpartitionen mit Resten, gemeinsame unveränderliche Blockdateien statt physischer Duplikation, separate Embedding-/Normgrenze und gebundener LM-Head. Expliziter lokaler Span-Executor, FP32 B×T×H, eager attention, kein Cache oder Padding. Probe 9f77991181e28babf89c961682f5a95d18cbef0a, vier Tiny-Qwen3-Tests 36662195859205f03a61ed94648578ff963a5f68. Getrennte CI mit Windows/Linux-Tiny und realer modellrevisionsgebundener Ubuntu-Probe. [Vertrag](QWEN3_FRAGMENT_A0.md).
- **Blocker:** Lokaler DNS erneut geprüft: GitHub und Hugging Face nicht auflösbar; Transformers nicht installiert, kein Modellcache. Kein lokaler Produktionsimport oder Pretrained-Messwert behauptet. Remote CI noch offen. Quellen: https://huggingface.co/Qwen/Qwen3-0.6B-Base/tree/main und https://github.com/huggingface/transformers/blob/v4.57.1/src/transformers/models/qwen3/modeling_qwen3.py. Keine Aufnahme regulärer PRETRAINED-Experten, keine semantische/selbstorganisierte Assimilation, keine GPU-Abnahme.

### dev24 – A0 echte Pretrained-Reproduktionsparität

- Code b9d051921343914dc2f153e75268b0f4c7453c16, [CI 46148469004](https://github.com/Griggelor/VibeWeights/actions/runs/46148469004), real-reference Job 140989577938: tatsächlicher pinned Hub-Download, Quellenhash cd2a512003e2f9f3cd3c32a9c3573f820bb28c940f73c57b1ddaa983d9223eba, 596.049.920 Parameter, 1.192.099.840 Byte einzigartige Payload, 1.192.129.352 Byte Artefakte. Alle 15 Vergleiche exakt (max/mean abs error 0, alle Argmax gleich), Sequenzlängen 1/4/11/12/13; 27,436 s Gesamtexperiment remote CPU, kein Benchmark. [Rohdaten](../evidence/v08-qwen3-fragment-a0.json).
- Tiny Windows 4/4 in 4,99 s, Linux 4/4 in 2,74 s, Basis-CI 46148468885 vollständig grün. dev23 Exact-Head 46148276701 erfolgreich, PR #6 in main übernommen (6c8653208b5456e559cf1b3b11a8455f5cb64549). dev24 Metadaten aktualisiert, erneute Exact-Head-CI erforderlich. Keine GPU-Abnahme. A0 bestanden, A1 getrennt; keine Gleichsetzung Originalreproduktion mit Assimilation.

### dev25 – erster A1-Fragmentadapter mit lokalem Kopf

- **Basis:** dev24 Release-Metadaten `abad0b78a124cd901e8d1e174afffda3bfddf2c2`, echter A0-Nachweis 15/15 exakt. Hypothese: eingefrorener importierter Qwen3-Prefix kann mittels trainierbarem latentem Ausgabekopf eine kleine separat geprüfte Kompetenz liefern; gegenüber gleich dimensioniertem zufälligem Decoder und Embedding-only muss der marginale Nutzen gemessen, nicht angenommen werden.
- **Methode:** `fragment_adapters.py` 540d260dcb13ba809cc02b0bcd9b8dc6bfeaeb81, nativer eingefrorener Embedding-/Prefix-Kern, Mean-Pooling/L2, CPU-Float64 LBFGS-Ausgabekopf, separat trainierter lokaler Metadatenkopf, disjunkte Abnahmefälle, vollständiger Report/Hash-/Core-Vertrag, keine symbolische Ersatzentscheidung. Eingeschränkte experimentelle Aufnahme, nicht Catalog/Population oder allgemeine ABI. Script 8131abfef9c0a38f4635390269cddcce4153df38 schreibt vorab festgelegte 12/12 Sentiment-Fälle, drei Arme mit gleicher Adapterkapazität und gleichem Optimierungsbudget, Ergebnisse inkl. Negativresultaten. Drei Tiny-Tests 420df5c93e4462798937ac61898cf09d4b8bc951.
- **Evidenz:** A1 noch nicht ausgeführt; CI-Workflow ergänzt. Ein erfolgreicher Experimentlauf ist nicht automatisch ein erfolgreicher Kompetenznachweis. Host-definierte Labels und Auswahl des Prefix; synthetische Kopfmerkmale, kein unberührtes externes Benchmarkset. Keine freie semantische Wahrnehmung, autonome Kooperation, vollständige Assimilation oder Strix-Halo-GPU-Abnahme. [Vertrag](FRAGMENT_ADAPTER_A1.md).

### dev25 – tatsächliche A1-Ergebnisse und negative Abnahme

- Code 67075d59de22cc2199194e0af6f411c8e327f8e2, [CI 46160839256](https://github.com/Griggelor/VibeWeights/actions/runs/46160839256), Job 141027564684: tatsächlicher Qwen3-Import, identische Quellhashes zu A0. Pretrained 11/12 Training, 7/12 Holdout; Zufall 12/12, 5/12; Embedding-only 12/12, 6/12. Alle Köpfe 8/8 Holdouts; keine Aufnahme. 1030 trainierte Adapter-/Kopfparameter je Arm, 377.542.656 Byte FP32 Decoderpayload für Pretrained/Zufall, 622.329.856 Byte Embedding je Arm. 24,353 s Gesamtexperiment remote CPU, kein Benchmark. [Unveränderte vollständige Rohdaten](../evidence/v08-fragment-adapter-a1.json).
- Pretrained regularisierter Loss 0,6931471805599453 → 0,692910362651911, Holdout-Logits betragsmäßig <0,0012. Hypothese: Mean-Pooling/L2 und Regularisierung unterdrücken diskriminative latente Richtungen; noch keine kausale Diagnose. Nächster Versuch getrennte Normalisierung, train-only Zentrierung/Skalierung und Mehrskalenvergleich, neue Holdouts. Keine Abnahmeschwelle gelockert.
- Tiny-CI 46160839189 und Basis-CI 46160839186 erfolgreich. dev24 Exact-Head 46160672120/46160672134 grün, PR #7 in main übernommen (0c0f50dfafcba87b6480f3dcc32346ca15d67c52). dev25 technische Versionierung, kein Kompetenznachweis. Neue Exact-Head-CI erforderlich. Keine GPU-Abnahme.

### dev26 – kontrollierte Verbesserung der latenten Schnittstelle

- Basis dev25 `348e4bd7d43f6911e73e9df997d1efbf74b755b7`. Negative A1-Evidenz vollständig erhalten. Tiny-CI dev25 7/7 Linux (3,67 s), 7/7 Windows (5,80 s). Hypothese: schwache Pretrained-Scores können durch dominante Residualrichtungen, Pooling und Regularisierungsskala verursacht sein; keine gesicherte Diagnose.
- Implementierung 9351b1638b05b9f5e013700633db6803d7a37fa7: Token-L2 vor Pooling, optional letzter Token, train-only Zentrierung/RMS-Gain bis 1000, analytische Faltung in gleiche FP32-Readoutgröße; exportierte Gewichte werden bewertet. Repräsentationsbindung, alte Default-Identität erhalten, keine Schwellenlockerung. Script a2089a943f2f81edf7747be7dd4b70b33f65cfed: vorab acht Arme, 2x2 Pooling/Konditionierung bei 6 Blöcken, gematchter Zufall/Embedding, tieferes 16-Block-Paar, neue 16/16 Fälle. Keine Holdout-basierte Auswahl; keine Aussage über allgemeine Kompetenz.
- Drei neue Tiny-Tests, separater Remote-Workflow, [Versuchsvertrag](FRAGMENT_CONDITIONING_A1.md). Noch keine dev26-Messwerte. A2 bewusst zurückgestellt, bis mindestens eine echte Kompetenz nach strikter Abnahme und unabhängiger Wiederprüfung vorliegt. Host wählt Prefix und Labels; keine allgemeine Population, dynamische Koalition oder GPU-Abnahme.

### dev26 – vollständige Messung, erster eng begrenzter A1-Kandidat

- Code ad8b355544f208a6f2e4e30f3bef960c1a993160, [CI 46163192152](https://github.com/Griggelor/VibeWeights/actions/runs/46163192152), Job 141034868345: alle Arme 16/16 Training. Holdout p6-baseline 13/16, p6-pool/p6-condition/p6-combined je 15/16, r6-combined/e-combined/r16-combined je 11/16, p16-combined 16/16 experimentell aufgenommen. Alle CI-Läufe erfolgreich. Gesamtexperiment remote CPU 46,663 s. [Vollständiger Report](../evidence/v08-fragment-conditioning-a1.json).
- 6-Block Pretrained Mean-L2 Radius 0,00896397, Token-L2-Mean 0,374762; Skalierung 111,56 bzw. 2,67. Unterstützt Schnittstellenhypothese; kein allgemeiner Kausal- oder Kompetenznachweis. Keine Schwellenlockerung. Unabhängige neue Datenfamilie vor weitergehender Abnahme.
- dev25 Exact-Head 46163052734/46163052665/46163052664 grün, PR #8 in main übernommen (deee41f8f9ac206fd64847692b6379813c5d97b9). dev26 Metadaten aktualisiert, erneute Exact-Head-CI erforderlich. Nutzerimpuls: systematische Kompetenzkartierung vor willkürlicher Aufgabenvergabe an Fragmente. Nächster Diagnosepfad getrennt vom Betriebsrouting; Aktivierung allein nicht Kompetenznachweis. GPU offen.

### dev27 – Nutzerimpuls: systematische Kompetenzkartierung statt willkürlicher Zuordnung

- Basis dev26 `5f76af4ca5e39051e78cd509f2e49aed6e039c39`, erste enge positive A1-Abnahme 16/16. Methode geändert: erst Kompetenzen im Ursprungsmodell lokalisieren, dann geeignete Fragmente/Adapter evaluieren. Aktivierungsstärke allein reicht bei dichtem Transformer nicht; kausale Intervention separat.
- Scanner `01a8d6463498c2a48fba97daadef611fe5fb2640`: Input-/Residual-RMS und Cosine, reversibler Identity-Bypass aller einzelnen Blöcke und Mehrskalenpartitionen, korrekter-vs-falscher Logit-Margin, Baselinefehler separat, Hook-Cleanup und Baseline-Recheck. Script `a72d0b0b70376394e676fd6da4753f1c60177c8e`: 36 vorab fixierte Fälle in sechs Domänen, Tokenizer-Single-Token-Filter mit expliziten Ausschlüssen. Drei neue Tiny-Tests, getrennte CPU-CI, JSON-Einzelfälle/Regionen und Ranking. [Diagnosevertrag](COMPETENCE_MAPPING.md).
- Keine CI-Ergebnisse für dev27, keine Kompetenzlokalisierung behauptet. Bypass kann generische Pfade stören; Forced Choice, kleine korrelierte Datenfamilie. Folge: neue unabhängige Fälle, gematchte Kontrollen, Activation Patching, evidence-driven Spans und individuelle Adapter-/Kopf-Abnahme. Kein zentraler Router, keine GPU-Abnahme.

- Vor CI: Tokenizer-Grenze präzisiert. Ziffern können nach einem separat tokenisierten gemeinsamen Leerzeichen beginnen; akzeptiert nur exakt dekodierten Prompt bzw. Prompt+Leerzeichen und identische Präfix-IDs, keine Antwortinformation im gemeinsamen Präfix. Sonstige Fälle bleiben explizit ausgeschlossen.

### dev28 – Zielpräzisierung des Nutzers: soziale Selbstzuordnung durch lernende Köpfe

- Korrektur der zuletzt zu stark gewichteten externen Kompetenzkartierung: Expertenidentität und soziale Struktur sollen während Nutzung aus lokalen Entscheidungen, Exploration und verifizierten eigenen/kooperativen Beiträgen entstehen. Kartierung nur optionaler Diagnosepfad. Der bestehende fragment_adapters.py-Kopf mit topic_matches und hostdefinierter Konjunktion weist diese Selbstzuordnung ausdrücklich noch nicht nach.
- [Architektur-/Versuchsvertrag](EMERGENT_SOCIAL_HEADS.md): neutrale individuelle Köpfe, gemeinsamer latenter Impuls, keine ideale Mitgliedschaft als Trainingslabel, marginale Beitragsbewertung, lokale Lernschritte, Ressourcen-/Persistenzgrenzen, Kontrollen und Falsifikationskriterien. Zunächst kontrollierte heterogene Kernpopulation, danach echte Fragmente. Dokumentationsstand, noch keine Codeimplementierung oder neuen Messwerte; laufender dev27-Scan nicht verändert.

- Rückprüfung der ursprünglichen README und `coalition.py`: soziale Selbstorganisation, transaktives Gedächtnis, gezielte historische Partnereinladungen und Exploration Shots sind bereits ursprüngliche Zielvorgaben; im älteren arithmetischen Pfad existieren sogar persistente Paarerfahrung, INVITE/JOIN und seeded SHOT/PROBE. Keine neue Zielarchitektur. Offene Arbeit ist deren Integration in die neuere fragmentbasierte Architektur mit lernenden Köpfen, latenter Ähnlichkeit, belastbarer Beitragsbewertung und produktiver budgetierter Exploration. [Präzisierung](EMERGENT_SOCIAL_HEADS.md). Nur Dokumentation ergänzt, keine Codeänderung.

### dev28 – erste ausführbare soziale Lernschleife

- dev26 Exact-Head 46170363105/110/142/158 erfolgreich, PR #9 in main übernommen (3042fc1b5d87a45ff603cae0fb558c849d6ad499). dev27 tatsächlicher Scan CI 46170514870 erfolgreich, 32 Fälle, 4 Tokenizer-Ausschlüsse, 38 eindeutige Regionen. Tiny-CI 46170514781 rot: Test erwartet 39 statt 38 (doppelte Restspanne 24–28), Test korrigiert, keine Algorithmusänderung. Scanner bleibt optional.
- `social_learning.py` 855ba8532b64f135186edcf4c988cac07a2871c1: vorhandene Cooperation-DB + Op-Protokoll, atomare hashgebundene Episoden und lokale versionierte Utility-/Peer-Köpfe, neutrale Startgewichte, keine vorgegebenen Expertenlabels, gerichtete lokale Einladung/Annahme, seeded Shots, marginale verifizierte Utility, additive Referenzgruppe, A1-Readout-Bridge. Keine allgemeine Population/LLM-Kooperation behauptet.
- Drei-Seeds-Versuch, vier reguläre Regressionstests und eigene CI. Lokal isolierte NumPy-Simulation der Lernregel (nicht Produktionscode) ergab je Seed 7/19/41 in beiden Kontexten korrekte Zwei-Kern-Gruppe mit einer Einladung. Vollständige Produktions-/Persistenz-CI offen. [Vertrag](EMERGENT_SOCIAL_HEADS.md). Keine GPU-Abnahme. Schwellen und Utility sind Hostdesign für kontrollierten Referenzfall, keine allgemeine semantische ABI.

### dev28 – vollständiger persistenter sozialer Referenznachweis

- Code dfe79a4b4b3fed3cab6c0d634562b35dafd0ed23, [CI 46171935723](https://github.com/Griggelor/VibeWeights/actions/runs/46171935723), Job 141062071749: 3 Seeds 7/19/41, je 24/24 Holdouts nach SQLite-Neustart, je 48 Kernaufrufe und 24 historische Einladungen. Summe 72/72, 144 Calls, 72 Invites. Ohne Recall 0/72, frozen neutral 0/72, frozen random shots 3/72 (1/0/2), ohne Trainingsshots 0/72, all-active 0/72. 8,087 s remote CPU. [Verifizierte Log-Zusammenfassung](../evidence/v08-social-learning-ci.json), vollständiger Report im Actions-Artefakt.
- Basis CI 46171935632: 266/266 je vier Jobs, Windows 3.13 286,25 s, Windows 3.12 272,77 s, Linux 3.13 80,60 s, Linux 3.12 48,44 s. Tiny 46171935635: Windows 13/13 in 7,32 s, Linux 13/13 in 3,86 s. Optionaler Scanner 46171935655 grün; korrigierter 38-Regionen-Test bestätigt. Kein GPU-Nachweis. Metadatenrelease dev28 (dev27 optionaler Diagnosepfad enthalten); erneute Exact-Head-CI erforderlich. Nächster Schritt reale Fragmentbrücke, ohne Kompetenzzuordnung in sozialen Köpfen.

### dev29 – reale Fragmente in derselben sozialen Lernschleife

- Basis dev28 `4d0d9f20e3114849c50c5dd41404e5d1b7f5a662`, tatsächliche 72/72 synthetische Holdouts. `fragment_social_ports.py` 81ebb089af0c2b5603d743ba2d5eaf56f698c641: typisierte zwei native Tokenports, gebundene signed Readout-Ausgabe, bounded experimenteller exakter Memo (tatsächliche Forwards separat), bestehende SocialFragmentCore-/Cooperation-Infrastruktur. Keine Themenzuordnung in Köpfen.
- `probe_real_fragment_social.py` c19813d9dfd7c8385bc7441162c08a9cb67fce6c: gepinnte 16- und 6-Block-Qwen3-Prefixe, separate Sentiment-/Form-Readout-Abnahme, random/embedding Kontrollen; keine soziale Ausführung bei fehlender Abnahme. Drei Seeds, 600 Lernimpulse je Seed, neue disjunkte Nutzungstexte 48 Prüfaufträge/Seed, Recall/Shot/Frozen/all-active Kontrollen. Zwei Tiny-Tests, separater CPU-Workflow. Noch keine neuen Ergebnisse. [Versuchsvertrag](REAL_FRAGMENT_SOCIAL.md). Hostdefinierte Ausgabeports, überlappende Prefixe, absichtlich kleine Aufgabe, keine universelle latente ABI, keine autonome Kompetenzentdeckung, keine GPU-Abnahme.

### dev29 – actual real-fragment social results (partial, overall fail)

- Code 3d826951bdf53d349aab483e671cd8db9d5bed5e, [CI 46174378584](https://github.com/Griggelor/VibeWeights/actions/runs/46174378584), job 141069654115. Both real readouts 16/16 admission; form random/embedding also 16/16, sentiment controls 11/16. Joint goal 45/48 vs no recall 0/48, 48 historical invitations; all goals 75/144 vs no recall 30/144, frozen random shots 11/144, no training shots/all active 0/144. Goal 0 30/48, goal 1 0/48 (zero calls), goal 2 45/48. Total learned 128 calls. 60.347 s remote CPU. [Verified log summary](../evidence/v08-real-fragment-social-ci.json); full report Actions artifact. Joint social effect demonstrated for structured ports, not full acceptance, not independent generalization or pretrained-specific form competence.
- Prioritize self-activation credit: clipping of group reward can suppress a useful individual signal when other exploratory contributors are harmful. Test separate isolated contribution utility vs group marginal credit, without changing thresholds or oracle. No claim that this is the only cause. Baseline CI 46174378485 still in progress at recording; tiny 46174378495 green. No GPU acceptance.

### dev30 – separate self-activation and social contribution credit

- dev29 partial positive result documented in `219ddb0d4e85b1669aba8a65ffce5c67e5590119`. Hypothesis clipped leave-one-out utility masks an individually useful contributor when other members are harmful. Known counterexample documented. Opt-in `isolated-activation-v2` (0439935df077c8c01c200e0c9dae2a5bbcfd550c): self-head uses independently assessed singleton vs empty utility, partner heads unchanged; no extra neural forward, explicit extra oracle calls, session-bound policy, v1 default compatible, atomic rollback. Reused dev29 experiment via 2bc2fde572332bd2d3a1f8724a0af20fb33e3378.
- Three baseline tests; matched real-fragment comparison both policies, 3 seeds, same training protocol/thresholds, fresh 16 paired usage examples (48 tasks/seed), no dev29 holdout reuse. Separate CI, [contract](SOCIAL_CREDIT_v08.md). No results yet. Decision: correct participation credit before adding usage-trained readouts; no loosening of gates. Synergistic-only utility, general latent ABI, online skill acquisition, GPU acceptance remain open.

### dev30 – actual matched real-fragment credit result

- Code 07502bb450de9fe24bcb5e75eee36b90e08cc103, [CI 46174815565](https://github.com/Griggelor/VibeWeights/actions/runs/46174815565), job 141071021014. Old 80/144 (32/0/48 by goal); isolated 144/144 (48/48 each goal), 192 calls, 48 invites, all three seeds. Without recall 96/144 (joint 0/48), frozen random shots 11/144, no training shots/all-active 0/144. Both original readouts admitted. 76.528 s total CPU. [Verified log summary](../evidence/v08-social-credit-ci.json); full report Actions artifact. Same thresholds, data and peer credit. Supports the isolated credit hypothesis in this reference case; not general learning or autonomous discovery. Same 16 fresh paired inputs across three seeds, not 144 unique pairs.
- Optional tiny CI and social/real-fragment regressions successful. Baseline CPU CI still running at recording. dev29 retains partial results; no threshold relaxation, no GPU acceptance. Next: usage receipt-bound additive readout training, independent holdout, source checks, original expert preservation.

### dev31 – additiver Adaptertransfer aus tatsächlicher Nutzung

- dev30 matched 144/144 vs 80/144, Nachweis in 613da8ac3b2472150b2e68e6b8c30b69395c4853. Neue Receipt-basierte Trainingsdatenerzeugung 2fa55cac38ae6b0d938e5dd09b94fbaf7948fb27, Provenienz-/Aufnahmebindung 9c0eb5740b6edb59177ff1f63dd1d2e4431fd061, Ausführungsprüfung 4bf2089901f1d5f049f77d63d5b5f4f696be7d51. Ausschließlich verifizierte persistente gemeinsame Ausgaben, keine Parent-Gewichte, keine ungeprüften Kandidatenlabels, alte Experten bleiben erhalten.
- Realer Versuch: soziale Quellpopulation trainieren, 16 tatsächlich verifizierte Nutzungsreceipts nach DB-Neustart, neuer 8-Block-Readout vs Zufall/Embedding, 16 frische Holdouts. Ein Tiny-Integrationstest, eigener CI. [Vertrag](USAGE_ADAPTER_TRANSFER.md). Host wählt Port, Prefix und Quellen; noch keine autonome Entdeckung, keine allgemeine latente ABI oder GPU-Abnahme. Keine Messwerte für dev31.

### dev31 – actual usage-derived readout result, negative admission

- Code a9db8a2d92ebd69f0603b0ec3f5617e97bcd9703, [CI 46175434228](https://github.com/Griggelor/VibeWeights/actions/runs/46175434228), job 141072919591: 16/16 joint source receipts verified, all arms training 16/16. Holdout pretrained 14/16, random 9/16, embedding-only 10/16; none admitted/reloaded. 36.291 s remote CPU. [Verified log summary](../evidence/v08-usage-adapter-ci.json), full report and source SQLite in artifact. All eight technical workflows successful. dev30 exact-head green and merged to main b156fc2cf6d0e3f486da6af90951944c193069f8. dev31 is evidence-bearing experimental code, not accepted new competence. No threshold relaxation. Next local candidate learning proposals from verified history, bounded and independent, larger evidence set and fresh final holdout. GPU open.

### dev32 – lokale Lernanfragen statt manuell gewählter Quellen

- dev31 negative strikte Abnahme erhalten: 14/16 real, 9/16 random, 10/16 embedding; 16 verifizierte Quellen. `local_learning.py` fb9a77172499d6f313b507d72852f0dba1fff66c: begrenzter eigener History-Scan, beide kompatiblen Ports, deduplizierte verifizierte Receipts, Konfliktabbruch, interne train-only Kalibrierung, persistente unabhängige Requests und getrennte strikte Endabnahme. Keine zentralen Kompetenzzuweisungen, kein Absenken der Aufnahmegrenze. Host autorisiert Kandidaten/Quellsession/Oracle; lokale Regel noch kein gelernter Neugierkopf.
- Realer Versuch: mehr Nutzungsbelege aus 600 Lern- und 32 Nutzungsepisoden, 8-Block real/random/embedding, beide Ports, neue 16er End-Holdouts je Port, keine dev31 Holdout-Wiederverwendung. Zwei Tiny-Tests, eigene CI; tatsächliche Resultate offen. [Vertrag](LOCAL_LEARNING_REQUESTS.md). Bewusst strukturierter ABI-Referenzfall, keine autonome allgemeine Kompetenzentdeckung/Population-Aufnahme oder GPU-Abnahme.

### dev32 – real local learning requests, one admitted candidate

- Code eece814dc3bf0cb69f9dce4f92b6ca579175c014, [CI 46176396995](https://github.com/Griggelor/VibeWeights/actions/runs/46176396995), job 141075984398. 31/32 usage verified, 47 distinct source cases (23/24) per port. Real: both requests 8/8 calibration, final 15/16 rejected and 16/16 admitted/reloaded 16/16. Random: port0 abstain 4/8, port1 request 7/8 final15/16. Embedding: 7/8 and8/8 calibration, final14/16 and16/16 (control not admitted). 46.906s CPU. [Verified log summary](../evidence/v08-local-learning-ci.json); full artifact. All three code CI workflows green. No pretrained-specific form advantage, no general curiosity or GPU claim. dev31 exact-head green merged main 62d7d764b1ba9e16aa1ab4f0301ae52d42b757e2. dev32 evidence-head CI pending. Next additive social population growth.

### dev33 – additive soziale Populationsrevisionen

- dev32 Messwerte f6f30c3436d2c632dae6acf7ffdd4c1d74fe80f8: 16/16 form admitted, 15/16 sentiment rejected. dev33 141b02dba12c4d81a381a5c46d2410788a98318f: append-only revisions, CAS, old head rows untouched, neutral new identities, admitted source-bound fragment growth, legacy episode replay and exact revision-specific usage proof. 2a00462fe7a998567f1ad3356e6288c31e8b05c3 adds pointer and regression tests (two base, one tiny), including redundant-output refusal. Real growth experiment repeats dev32, adds all admitted real readouts, measures 24 new tasks before/after and 64 exploration episodes, records interference; no weakened gate. [Contract](SOCIAL_POPULATION_GROWTH.md). CI/results pending. Host admission still explicit, fixed 32-core reference, no production residency/semantic ABI/GPU acceptance.

### dev33 measured: growth succeeds, redundancy fails

- Code 2d9ad99e7ddcde09b9d77d4726b267b37fd00a50, CI 46179114418 job 141084427102, admitted new-p1, historical head rows unchanged, 24/24 pre and immediate post, 0/64 exploration (26 new calls), 16/24 post-training (8 new calls). 61.981 s CPU. All eight technical workflows green. [Evidence](../evidence/v08-social-growth-ci.json). dev32 merged main 0c233bd09dd57c1b0a1a9a184321a3e52ab5b4f2. Preserve failure, no relaxation of verification. Next local exact proposal coalescence and conflicting shot isolation, explicit unresolved conflict. Fixed numeric ABI, not general latent equivalence.

### dev34 – exact alternative proposals instead of blind redundant summation

- dev33 actual 24/24 pre/immediate growth, 0/64 exploration, 16/24 after; evidence d3fcadb52b8018a92447211fbd573890163cc136. dev34 opt-in cfba5013786458407a7a812038c4d71e5e1050cd: exact equal nonzero vectors elect episode-local ticket representative, conflicting shot-only proposals yield to regular classes, unresolved unequal overlaps cannot release; all evaluations counted and isolated self-feedback retained, peer credit only committed. No oracle-based selection/global competency ranking; default unchanged. Three tests, two matched real growth arms with fresh 24-task holdouts, same 64 exploration tasks. [Contract](SOCIAL_PROPOSAL_COORDINATION.md). Actual CI pending. Numeric overlap limitation, no semantic equivalence/general networking/GPU claim.

### dev34 measured: redundancy retention restored, extra computation remains

- Code 9bc40bcb4d915ecc77e45540f88a9b7c15a848bf, CI 46181213815 jobs 141090952518 exact/141090952946 additive. Both 24/24 pre/immediate post-growth, 32 calls. Exploration exact47/64, 180 calls, new38 evaluated/17 committed; additive0/64,159 calls, new26/26. Post exact24/24,48 calls,new16/10 vs additive16/24,40 calls,new8/8. No unresolved overlap exact, but 17 exploration failures. All eight technical workflows green. [Evidence](../evidence/v08-social-coordination-ci.json). Next local experiential alternative memory and pre-forward deference; no general semantic or target GPU claim.

### dev35 – experiential peer deference before expensive computation

- dev34 actual 24/24 post-growth retention,48 calls vs pre32, preserved 0cca72682f58f965664d28c1a784a03288dce86c. dev35 opt-in 149231a505bb3414496982519613bfdf53b8c2fa: bounded local pair history, 3 distinct verified equal nonzero proposals, no mismatch, same context/oracle/artifacts; episode ticket, direct retained peer only; deferred peers remain shot candidates, eval-only excluded. Exact final coordination and verification retained, no extra competence mapping, no permanent exclusion. Two regressions and matched real CI fresh holdout, compare actual calls/savings and success. [Contract](SOCIAL_PEER_DEFERENCE.md). Evidence/results pending; no speedup or general semantics claim. dev33 merged main f037092656d3d78ac1ba8fe6ee1ccd4dee8689ea.

### dev35 measured: retained competence, fewer core calls

- Code 29a14485b91b3084a586436dc29cf6a39bd2e4c4, CI 46182269376 jobs 141094266961 exact/141094267215 deference. Both 24/24 pre/immediate/post-growth; post calls48 vs32 (-33.3%), new committed10 vs9; exploration47/64 and180 calls vs48/64 and154 calls. All nine technical workflows green. Total CPU69.736/71.818s, no runtime speedup. Genesis/revision digests differ between independently run arms (bitwise identity not established); same protocol/admission outcomes. [Evidence](../evidence/v08-social-deference-ci.json). Next local history-bound conflict yielding with no current oracle access, strict abstention on ambiguity. No GPU/general semantic ABI claim.

### dev36 – historische bilaterale Konfliktaushandlung

- dev35 measured 24/24 retained,48→32 calls, 48/64 exploration vs47/64, no wall-time speedup; cross-run artifact digests differ. Evidence 4e2be9db02895b344d46a4b7e8f97f1457451b17. dev36 aa7d23be63dddbfc3bf3e688ed051e2b955509e6: historical-conflicts-v3, same-support exact conflicting proposal pairs, prior independent singleton verification, >=3 distinct inputs no contradictory/ambiguous evidence, direct retained peer only, no current oracle access, strict unresolved abstention. Three tests, shared real form core vs constant fallible peer, exact/learned/frozen matched arms same core identity, fresh 16 holdouts, DB reopen. [Contract](SOCIAL_CONFLICT_NEGOTIATION.md). CI/results pending. Fixed numeric support, singleton oracle, forced all-active experiment; no general semantic negotiation or GPU acceptance.

### dev36 measured: historical conflict negotiation

- Code 0c98f9cc43b5a21aedf03c2a1c03204766cad651, CI 46183256841 job141097380434: shared real core hash across all arms. Exact and frozen8/16 train,8/16 holdout; learned13/16 train,16/16 holdout,8 historical yields and zero unresolved holdout conflicts. 32 calls per phase each,18.043 s combined CPU. All nine technical workflows green. [Evidence](../evidence/v08-social-conflict-ci.json). Forced all-active form task against constant reference peer; no general neural conflict or GPU claim. dev35 merged main 1a0a8eb56a5e96d6b51912393400b1cd3ffbf5cf. Next experimental learned latent bridge across real fragment boundaries.

### dev37 – lernbarer latenter Übergang zwischen realen Blockgrenzen

- dev36 tatsächliche Konfliktabnahme16/16 vs8/16, shared core, evidence 3ffa32b30395045be4682f8b0a87e134e8d92800. dev37 68199df03d92f3dc35b5ae244ce2dd8fd1736cd4: kompakter tokenweiser residualer Low-Rank-Adapter aus gepaarten eingefrorenen latenten Zuständen, train-only SVD/ridge, unveränderter Suffix und tied head; identity/shuffled Kontrollen, strikte Endabnahme (alle final argmax, <=.10 logit L2, jeder boundary error besser als identity). Real zwei festgelegte Gaps6→7/6→8, 24 train/12 held, rank32. Zwei Tests und CI. [Contract](LEARNED_LATENT_BRIDGE.md). Keine heterogene Assimilation, keine universelle latente ABI, keine soziale Aufnahme oder GPU-Abnahme. Referenzgap liefert Supervision, nicht autonome semantische Entdeckung. Messwerte offen.

### dev37 measured: latent bridge partial improvement, negative admission

- Code 328d2844e8e22050992f606a42a56de345e0b3f3, CI46186707898 job141108145842, both gaps identity7/12, learned8/12, shuffled7/12. 153 train tokens,66,560 params,266,512 bytes each; learned mean logit L2 relative .3183/.3711, max .7864/.8624. Both rejected, no reload,37.010s CPU. Tiny CI green, baseline pending at recording. [Evidence](../evidence/v08-latent-bridge-ci.json). Small boundary error does not imply downstream equivalence. Next normalized and causal-context adapter features, separate fresh holdout, no weaker gate; receiver-aware learning thereafter.

### dev38 – conditioned latent feature experiments

- dev37 negative admission preserved 09c2b4fc3e73ab62c0c4bf49260f651f424b74f0. dev38 7e85431f42c32c5d0423bc3e7d9860b2d6b37172: token RMS and causal mean features, residual regression, no future/cross-sequence context, artifact mode binding, legacy raw default. Matched parameter counts rank32 raw/RMS vs21 causal, two gaps, fresh 12 holdouts, identity/shuffled controls. Three tiny tests, real CI. [Contract](CONDITIONED_LATENT_BRIDGE.md). Gate unchanged, no downstream feedback or heterogeneous assimilation claim. Actual results pending.

### dev39 – Shots können eigene rekursive Koalitionen auslösen

- c5a13d79e0726279e48a798bb7f9cb417b385c4e: opt-in shot_recall, gemeinsame Member/Invite-Budgets, lokale Rekrutierung durch Shot und Nachfolger, explorative Provenienz, keine erneute Einladung bereits zurückgetretener Peers außer direktem Shot. Default unverändert. Drei-Core-Kettentest, Konfliktprobe und realer Qwen3 2-Core-Versuch mit niedriger Einzelaktivierung, Vergleich 0/1/1+recall/recall off/2 shots, 8 frische Paare nach Restart. [Contract](SHOT_COALITION_RECALL.md). CI/results pending; deliberate structured reference, not universal ABI.

### dev40 – Empfängerorientiertes latentes Adaptertraining

- 714fb1071429c2c2e7b29978baadb4ce6769149d: eigener gradient-enabled frozen DecoderSpan-Eingang, Inferenzpfad unverändert; RMS-Ridge-Initialisierung, train-only Fehler am tatsächlichen eingefrorenen Suffix/Logit-Head plus kleiner Gap-Residualterm, fixed 72 AdamW steps, original weights frozen. dev38 RMS improvement insufficient; gap6→8 chosen from observed result, new 12 holdouts, same 24 training inputs, identity/initial/refined control same instance/parameters. Two tiny tests and real CI. [Contract](RECEIVER_AWARE_LATENT_BRIDGE.md). Gate unchanged, reference gap supervision still required, no cross-model/general latent ABI or GPU acceptance. Actual measurements pending.

### dev38/dev39 measured evidence (recorded on next integration branch)

- dev38 code54a06cf03817b623f74c29864534e7a6fba53087, CI46187148033 job141109489271. Both gaps no admission. 6→7 raw/RMS/causal6/12, identity6/12; mean logit .2663/.2129/.2227 vs .2523. 6→8 raw6/12,RMS7/12,causal6/12,identity3/12; mean .3537/.2733/.2766 vs .4147. 92.045s CPU. [Evidence](../evidence/v08-conditioned-latent-ci.json). Gate unchanged, dev40 receiver loss refinement.
- dev39 code89893104e0c37b6910712a06b01cc08003b20243, CI46187334041 job141110065744. Both readouts admitted, training16/16. One recursive shot8/8,8 invites/8 recruits,16 actual calls; legacy one, none and no-recall0/8; two shots8/8,16 calls. Zero self activations across arms,26.890s CPU. [Evidence](../evidence/v08-shot-coalition-ci.json). Reference use only. dev36 merged main cc9d485958eee6d3ec3004988de11b1facff23f5. Final branch checks pending at recording. Next typed activation packets for actual independent fragment exchange.

### dev41 – versionierte latente Aktivierungsnachrichten

- f302cc42393c4271ec02da799741346d8dc1e637 stores dev38 and dev39 measured evidence and live bridge manifest checks. a93e48464e575ec9d8351ce44537bd2151a45212: bounded safetensors byte packets, session/episode/store/boundary/route and block provenance, independent recipient span load, explicit admitted bridge allowlist only, final logits terminal boundary. Two tiny tests and real 3×3 native partition transport parity experiment. [Contract](LATENT_PACKET_TRANSPORT.md). CI/results pending; same-source fixed native route, no universal latent language, no distributed networking or GPU acceptance. No failed bridge bypass.

### dev40 measured and dev42 direct inner-span task adaptation

- dev40 actual CI46187568908 job141110813182, identity8/12, initial10/12, refined10/12; mean logit .3939/.2578/.2368, max .6025 refined. 72 steps loss .08581→.04860, 45.657s CPU, no admission. [Evidence](../evidence/v08-receiver-bridge-ci.json). Do not require original gap reconstruction for new task competence. dev38 merged main 2bd9af73a1a29044bc15c4e2dcfd9c12f13d4e5a.
- dev42 7fab323628771095913904bfa60cbbff56ec6400: verified usage-only binary labels train input and output adapters for nonadjacent frozen inner span, no skipped block/teacher target. Source0..4, receiver8..14, fixed/learned input real same core, random/bypass same trainable shape, rank16, fixed3epochs, independent fresh16 holdouts, strict artifact gate and live proof. [Contract](USAGE_TRAINED_INNER_SPAN.md). One tiny test, real CI. Same source, host task/port/span selection, no social admission/general language/GPU claim. Results pending.

### dev41/dev42 actual results

- dev41 CI46187836360 job141111639062 all nine native packet comparisons bit-exact (error0), 5/4/2 hops,50.515s CPU, all six workflows green; merged main8586d3b9dd59092971e48004bf764e946881930b. [Evidence](../evidence/v08-latent-transport-ci.json).
- dev42 codebf4ce549107e38f0b549eebacd605103f8d29d2e, CI46188188000 job141112732376: 31/32 verified sources, all arms31/31 train; learned real15/16, fixed14/16, random11/16, bypass13/16 held; no admission,93 steps,60.247s CPU. All three code workflows green. [Evidence](../evidence/v08-inner-span-task-ci.json). No gate relaxation. Next larger distinct source coverage and integration path for admitted inner spans; separate cross-checkpoint reference.

### dev43 – broader inner-span experience

- dev42 negative evidence preserved 86955c2da00be8fec97c3c3804e1bfdee2e6bee6. Compare recent verified vs bounded full distinct history, strict superset check, same core/rank/2 epochs, fresh16 independent inputs, eight arms, unchanged acceptance. More data => more optimizer steps, no equal compute claim. [Contract](BROADER_INNER_SPAN_EXPERIENCE.md). CI/results pending.

### dev44 – inner-span social integration

- 16dce9984b0752ce659ca3a7a81b979b1fe85934 adds InnerSpanPortCore with exact manifest/live evidence identity and explicit same-store additive growth, no metadata gate or memo bypass. Tiny actual trained admission/neutrality/redundancy/invalidation test. Real conditional expanded-candidate growth with fresh24 tasks and64 prior-usage exploratory tasks, learned deference. [Contract](INNER_SPAN_SOCIAL_ADMISSION.md). No admission if gate fails, no scaling claim. CI pending.

### dev45 – cross-checkpoint and rectangular inner-span adapters

- d8f5cbd172f53031b2290ba64b0edc1b26bcb04c: independent source/receiver store refs, same-width legacy identity retained, rectangular truncate/pad anchor + rank-bounded residual, both dimensions and stores bound. Real Base→Qwen3-0.6B instruct pinned checkpoint, distinct weight/block hash checks, same expanded usage, fresh16 holdouts, eight matched arms; tiny different-width real architecture gradient test plus rectangular unit. [Contract](CROSS_CHECKPOINT_INNER_SPAN.md). CI/results pending; same-family real, different-width tiny only, no generic semantic or GPU claim.

### dev43 measured and dev46 all-admitted follow-up

- dev43 CI46188990916 job141115239200: 31 recent/47 expanded. Recent learned real16/16 admitted/reloaded16/16; fixed16/16 control, random10/16, bypass13/16. Expanded learned14/16, fixed16/16 control, random/bypass14/16. No learnable input advantage over fixed demonstrated; more history not automatically better. [Evidence](../evidence/v08-broader-inner-span-ci.json). 101.488s CPU. dev46 preserves original dev44 expanded-only experiment; adds explicit all-admitted follow-up and separate new social holdout, no gate/fit changes. [Contract](ALL_ADMITTED_INNER_GROWTH.md). CI pending.

- dev45 initial real CI46189304764 failed source preconditions (missing LICENSE in older receiver revision). Pinned corrected upstream license creation revision c1899de289a04d12100db370d81485cdf75e47ca, merged exact parent fix 2cb95d497f058e9cf92ff78dcd1427823452a0af. No gate relaxation or model result from first run.

### dev47 – local inner-span experience-plan selection

- 78f6a274a568edb18b1ba275b11775ad3efbacdc: receipt-only calibration for both ports, recent32/expanded64 nested plans, same 4/class calibration, actual input/output fit, local accuracy/size decision, explicit abstention, immutable request proof and strict independent final execution. Calibration artifacts never admitted. Tiny and real experiment fresh16 cases each port. [Contract](INNER_LOCAL_EXPERIENCE_SELECTION.md). CI/results pending; no universal autonomous semantic learning or hardware claim.

### dev48 – globaler latenter Impuls

- f3ee7ae45d4b1aaa8de6d4c275880929ea8fde74: unsupervised native instruction features, train-only PCA rank16 + fixed constant, unit17-vector, immutable source/manifest and session binding. Same local heads and history, no ideal assignments. Real comparison onehot/latent/constant, 3 seeds ×600 episodes, fresh 12 instructions and8 task pairs per goal, recall ablation. Tiny integrity/restart/growth test. [Contract](LATENT_GLOBAL_IMPULSE.md). CI/results pending; structured oracle/payload, offline encoder cost excluded, no universal or GPU claim.

### dev44–47 measured evidence (recorded on dev48)

- [CI46189133135](https://github.com/Griggelor/VibeWeights/actions/runs/46189133135) job141115698709, code92f3b0d6ca3ca0790312251ada115ad2cba6d7b6: Prospective expanded-only trial: recent learned16/16 admitted/reloaded16/16, expanded learned14/16 rejected; NO_ADMITTED_EXPANDED_CANDIDATE. 124.759s CPU. Tiny actual trained additive integration passed, no full real growth claimed here. Follow-up dev46 uses all admitted candidates. [Evidence](../evidence/v08-inner-span-social-ci.json).
- [CI46189564108](https://github.com/Griggelor/VibeWeights/actions/runs/46189564108) job141117024427, code2cb95d497f058e9cf92ff78dcd1427823452a0af: Corrected receiver revision c1899de289a04d12100db370d81485cdf75e47ca. Actual source and receiver weights SHA differ, selected block hashes verified distinct. 47 training examples. Base learned16/16 admitted/reloaded16/16, fixed15/16; instruct learned15/16 and fixed15/16, no cross-checkpoint admission. Both random13/16, bypass14/16. All trainable real arms47/47, 94 steps, 144.836s CPU. Different-width tiny tests passed; no real heterogeneous-width admission. [Evidence](../evidence/v08-cross-checkpoint-inner-ci.json).
- [CI46189591706](https://github.com/Griggelor/VibeWeights/actions/runs/46189591706) job141117194025, code70520a8e75b2cc50ab34cb6c1bd8c7117702aafe: Recent candidate16/16 reproduced and added as inner-recent-p0, expanded14/16 rejected. Old head rows unchanged, 24/24 before and neutral after growth (32 calls each). Exploration43/64,158 calls,33 new evaluations/23 committed,22 net saved calls. After training24/24,32 calls,8 actual new expert contributions,16 saved calls. 143.446s CPU, all six technical workflows green. First real non-prefix usage-trained inner-span growth, no general task or hardware speed claim. [Evidence](../evidence/v08-all-admitted-inner-growth-ci.json).
- [CI46189862818](https://github.com/Griggelor/VibeWeights/actions/runs/46189862818) job141117964204, code0183717d0535e94f13a73147d1321cc6d91f14bd: 31 verified later usage episodes. Port0 recent32/expanded47 calibration8/8 vs7/8, selected recent; final15/16 rejected. Port1 both8/8, selected recent by smaller evidence tie-break; final16/16 admitted and reloaded16/16. Both train32/32. 85.428s CPU. Local policy chooses experience plan, not final oracle; no general autonomous semantics. Tiny CI green, baseline pending at recording. [Evidence](../evidence/v08-inner-local-experience-ci.json).

### dev48 measured global latent impulse

- CI46190316510 job141119444173 code2dd6321e3df8d7985d0a4899533906d9d2f7aca0: Three seeds 7/19/41, same 24 tasks per seed (not 72 independent inputs): one-hot 66/72, no recall45/72, latent45/72 (16,15,14), no recall33/72, constant0/72. Latent joint14/24 vs0/24 without recall; one-hot joint21/24. Latent76 core calls,58 invitations vs one-hot96 calls,24 invitations; fewer calls coincide with failures, not efficiency proof. Both readouts admitted; 17-dimensional impulse retains .9222665 train variance. 60.563s combined CPU. All eleven technical workflows green. No general natural-language reasoning claim. Next matched perception depth/pooling comparison on fresh instructions and tasks. [Evidence](../evidence/v08-latent-global-impulse-ci.json).

### dev49 – latent instruction perception depth and pooling

- Prespecified comparison prefix4 mean / prefix16 mean / prefix16 last, same rank16 PCA/constant, no task-label training, same local heads and matched 600 episodes×3 seeds, one-hot/constant controls, fresh12 instructions and8 task pairs per goal. No change to prior acceptance or oracle. Different encoder costs not equal. [Contract](LATENT_PERCEPTION_DEPTH.md). CI pending.

### dev50 – bounded local head experience replay

- be7e2aeb290647ffff5b2424c430bcb94624e384: optional local ridge replay on last32 own reward/impulse observations, exact prior head revision and episode receipt checks, no extra oracle or core calls, unchanged online SGD default. Matched real 5 arms (one-hot, latent SGD/ridge, constant SGD/ridge), same shallow perception and new 12 instructions/24 tasks per seed. Two tests, CI pending. [Contract](LOCAL_HEAD_REPLAY.md).

### dev49 measured and dev51 latent usage evidence

- dev49 real CI46247445997 job141297677894: onehot72/72, shallow30/72, deep mean40/72, deep last32/72, constant0/72; joint6/18/10 out of24 for latent variants, zero without recall. 94.269s CPU. [Evidence](../evidence/v08-latent-perception-depth-ci.json).
- dev51 940c43a46f7011ad9285d2fcce319cbab9bd8632: source-bound latent joint release proof, no hardcoded goal coordinate, legacy unchanged; local scanner and inner learner integrated. Real deep mean seed7, 600 social episodes, 32 natural and32 exploratory usage attempts, two fresh16 final sets, strict gate; tiny evidence test. [Contract](LATENT_USAGE_EVIDENCE.md). Results pending.

### dev50 measured local replay

- CI46247672129 job141298413300: Matched fresh 24 tasks per seed: one-hot72/72, latent SGD44/72 (14,16,14), latent replay42/72 (12,14,16), both constant controls0/72. Joint SGD10/24 vs replay12/24; without recall joint0/24 vs2/24. Overall no recall34/72 in both latent arms. SGD54 core calls/44 invitations; replay62 calls/24 invitations. 152.729s combined CPU, no isolated latency measure. No overall quality or compute advantage, preserve SGD default. Technical baseline pending at recording. [Evidence](../evidence/v08-local-head-replay-ci.json).

- dev51 initial CI46248019899 job141299511485 failed before social training on overlapping holdout question from probe_social_credit.py. Replaced that question/statement pair, unchanged disjointness gate; no model result from failed run.

### dev51 measured and dev52 candidate

- dev51 code 1ef3418b60f0f1192eac06fd17d8ad58242a6f5e, CI46248272649 job141300307376: 25 verified usage episodes (23 natural, 2 exploration), port0 expanded41 / port1 recent32 selected from receipt-only calibration; both 16/16 final and reload. 114.278s CPU. All five workflows green. [Evidence](../evidence/v08-latent-usage-ci.json). dev50 CPU matrix also all green (46247672140). No general semantics or growth claim.
- dev52 base 1ef3418b60f0f1192eac06fd17d8ad58242a6f5e: add every strictly admitted real latent-history inner candidate, preserve source proof and old head rows; compare against an SQLite backup of identical genesis, same learned-deference policy and fresh evaluation inputs. 96 exploratory episodes on prior usage, no final-data learning, restart before final assessment. Tiny architecture test now covers both legacy and source-bound latent growth. Results pending. [Contract](LATENT_SOCIAL_GROWTH.md).

### dev53 candidate — latent perception coverage/rank diagnosis

- Base b33c31aecbee9154ee38e3434e68280f65691cf4: independent follow-up to dev49/50, frozen deep mean perception, 24/48 unlabeled PCA coverage and rank16/32; matched 48-instruction local head training, fixed SGD, 600 episodes x3 seeds, one-hot and width-matched constant controls. Fresh 12 instructions /24 tasks, offline missing/recovered/extra membership diagnostics, encoder cost recorded separately. No global labels or routing, no tuning. [Contract](LATENT_PERCEPTION_RANK.md). Results pending.

### dev52/dev53 measured; dev54 causal credit candidate

- dev52 CI46252271215 job141312959402: 2 new admitted spans, baseline/neutral10/24 both, exploration53/96 grown vs44/96 control; final8/24 vs12/24 after restart (36 vs16 calls). Downloaded actual artifact 15306965694; six form-only failures had unwanted sentiment invitations, two no activation. 96 shot episodes, 58 positive /0 negative peer updates, 33 negative marginal with verified removal. Negative retention preserved. CPU284/284 x4, tiny35/35 x2, five workflows green. [Evidence](../evidence/v08-latent-social-growth-ci.json).
- dev53 CI46252628393 job141314111108: onehot66/72, old24-r16 44/72, wide48-r16 and r32 both48/72, constant0/72. Joint wide19/24 vs2/24 without recall. More coverage modest gain; more rank no gain; six one-hot errors from readouts. CPU284/284 x4. [Evidence](../evidence/v08-latent-perception-rank-ci.json).
- dev54 base 2590379d27d06fac23c9e9045506d6d92c310cd3: opt-in strict verified removal counterfactual for negative peer evidence under shots, no extra oracle/core, legacy hashes/default unchanged. Compare block/interleaved experience order factorial on copied actual grown population and fresh holdout. Two focused tests. [Contract](CAUSAL_PEER_CREDIT.md). CI pending.

### dev54 final technical evidence; dev55 nonlinear local head candidate

- dev54 code 06bbc74cbae38f83ae2e7f4ff7eb1f12e6db8042: all14 workflows green, CPU286/286 each Linux and Windows (46253588044). Real factorial mixed outcome as recorded in [evidence](../evidence/v08-causal-peer-credit-ci.json). Merged in main 09275d33e34588e9563924e594fa7310af36578f. Legacy defaults unchanged.
- dev55: bounded degree-two local head features with unit norm, existing local SGD and thresholds, immutable population policy and neutral new experts. Matched real 5 arms, fresh holdouts and three seeds. No hidden-layer training claim; opt-in experiment. [Contract](LOCAL_NONLINEAR_HEADS.md). CI pending.

### dev56 candidate — causal credit replication with no-growth controls

- Base 151001675dac59d53dd16a1f5a84065e002267ee: independent histories seed7/19/41, strict independent inner admission, 4 matched control/growth x legacy/causal blockwise arms per eligible history, fresh 18 instructions/36 tasks, same 96 prior-usage exploration cases. No forced admission, no change to default policy. [Contract](CAUSAL_CREDIT_REPLICATION.md). CI pending.

### dev57 candidate — isolate readout robustness

- Base 87c39bbec95999bca575ecf074a42da46b2ce4c1: original vs matched ordinary/diverse training expansion, pretrained/random/embedding controls; strict original admission unchanged, independent clean/challenge fixtures and reload parity. No social heads or automatic activation of rejected controls. [Contract](READOUT_ROBUSTNESS.md). CI pending.

### dev58 candidate — bounded empty workspace exploration

- Base 33580ec0b6481646d04f11a809b8ec6402b5a361: dev55 failure mode no activation, technical empty-workspace trigger uses existing bounded random shot mechanism, no router/threshold changes or extra oracle attempts. Real matched frozen heads, no shots vs unconditional1/2 vs empty-only1/2; independent tasks, nonempty behavior invariant. [Contract](EMPTY_WORKSPACE_EXPLORATION.md). CI pending.

### dev58 final verification and next plan

- dev58 real experiment as recorded in [evidence](../evidence/v08-empty-workspace-ci.json); all13 workflows green, Windows and Linux each289/289 across four jobs. Merged PR41, main 599c0b359ca10053485abcdd4be3e3966e7621a8. Keep opt-in. Next dev59 verified local learning after empty-workspace exploration; dev60 broader competence controls; dev61 combined growth/causal/empty exploration; dev62 multigenerational usage-derived competencies. No Environment or release acceptance.

### dev59 candidate — retain local learning from empty workspace exploration

- Base 67f08db4454fb50dcba2fab113772249f6336923: four matched arms per 3 independent histories, 96 prior-use adaptation episodes, fresh disjoint holdouts after restart with and without rescue; existing verified causal partner credit and local utility, no runtime changes. [Contract](EMPTY_EXPERIENCE_LEARNING.md). CI pending.

### dev60 candidate — broader controlled competence

- Base 4519ec3c285192e7420aeee82ee96c4d35b22b4e: relational entailment, city-country facts, arithmetic equality; 16/16/16 disjoint cases per domain, paired contrasts, 5 frozen prefix/control arms, strict admission and independent final signal vs random/embedding. No social role assignment. [Contract](BROADER_COMPETENCE.md). CI pending.

### dev61 candidate — combined causal credit, growth and bounded exploration

- Base 4743131c816a6511aac6a6324ac3ea4c4c2fd16c: 3 independent receipt-derived histories, 6 matched unchanged/grown x unconditional/empty/hybrid exploration arms, all causal credit; fresh balanced 36 cases and18 instruction forms, post-restart no-shots/rescue; strict admission and provenance preserved. [Contract](COMBINED_GROWTH_EXPLORATION.md). CI pending.

### dev62 candidate — actual generation-derived evidence

- Base 1cd72f91cc93997e2227399574a538ade3058e01: generation-bound local requests require verified positive contribution by a new identity, exact proof rechecked, old defaults unchanged. Three real histories, first-generation growth then isolated additional verified usage, strict second-generation admission and matched control only if admitted. [Contract](GENERATION_DERIVED_LEARNING.md). CI pending.

### dev63 candidate — correct label coupling in generation experience fixture

- Base d51ea9ec58561e912e4906bd34bb8da4543caf62: dev62 odd offset between alternating labels couples outputs. Retain original result, add crossed permutation control (all four combinations, same inputs/seeds/count), record actual eligible pair counts, all request/admission gates unchanged. [Contract](CROSSED_GENERATION_EXPERIENCE.md). CI pending.

### dev64 candidate — separate local shadow practice

- Base 86f2245328f16653b218d459fac963efde3f727e: opt-in one underexposed owner's probe within member budget, independent solo utility and self-head learning only, protected current coalition/release and no fictitious peer/generation credit. Six matched growth/control x empty/hybrid/shadow arms, fresh holdouts, actual costs. [Contract](LOCAL_SHADOW_PRACTICE.md). CI pending.

### dev65 candidate — native depth/pooling and shifted readout test

- Base 49a5c6f4c563b95020b673249622fdb1a52c10ae: 16/24-block mean vs last pooling, matched random/embedding controls, original train/admission with fresh clean + format-shifted paired holdouts across relation/geography/arithmetic; unchanged strict gates. [Contract](NATIVE_READOUT_DEPTH.md). CI pending.

### dev66 candidate — independently verified alternative cooperation

- Base af814f0f2b84b474a3248d92584be3b57fd610d1: dev64 isolated shadow practice did not improve later participation; add one independently assessed complementary shadow+actual-peer alternative, positive marginal utility of both and verification required for two invitation updates. No change of actual release, no usage provenance from alternative. Six matched arms across three histories, fresh holdouts. [Contract](VERIFIED_SHADOW_COOPERATION.md). CI pending.

### dev67 candidate — three-domain reference population

- Generalized bounded native-token port transport, explicit ABI not social labels. Revalidate relation dev65 gates plus existing two parents. Three real competencies, seven mixtures, shared unlabeled PCA vs onehot/constant controls, 900 episodes per seed and frozen fresh assessment. [Contract](THREE_DOMAIN_POPULATION.md). CI pending.

### dev68 candidate — multiport usage proof and local learning

- Explicit versioned reference ABI, strict real released cooperative per-port evidence, local per-port calibration and existing independent admission, append-only same-source growth. Legacy two-port unchanged; no shadow evidence. [Contract](MULTIPORT_USAGE.md). CI pending.

### dev69 candidate — real multiport local acquisition

- Three histories, verified ordinary cooperative usage, two candidate fragment architectures each probe all ports, strict independent admission, matched additive control if admitted. [Contract](REAL_MULTIPORT_ACQUISITION.md). CI pending.

### dev68–69 final verification

- dev68 diagnostic fix verified; 21 workflows green, merged PR51. dev69 414 verified use receipts, 12 admitted adapters, 86/168 vs90/168 natural after growth, 98/168 both rescue; all3 workflows green, merged PR52. No generalized growth gain. Next dev70 shared native perception and dev71 isolated directional activation feedback.

### dev70 candidate — three-domain native perception comparison

- Four matched shared native projections with depth/pooling varied; fresh instruction/task holdouts, fixed social learning, diagnostic onehot/constant controls. [Contract](THREE_DOMAIN_PERCEPTION.md). CI pending.

### dev71 candidate — directional activation feedback

- Opt-in source population policy transforms measured isolated utility deltas to signed local activation targets, keeps raw delta and all verification/group/peer evidence unchanged. Matched real 2x2 experiment. [Contract](DIRECTIONAL_SELF_CREDIT.md). CI pending.

### dev72 candidate — independent evolutionary selection

- Connect fragment social runtime to separate verified paired interventions, exposure and coverage metrics, persisted independent selection journal; logical archive and reactivation, no deletion or mutation of historic cores/heads. [Contract](SOCIAL_EVOLUTIONARY_SELECTION.md). CI pending.

### dev73 candidate — unknown-competence fragments and additive experiential recombination

- Explicit experimental population policy, immutable blind span compositions with common all-input/all-output readout, no predefined competence mapping; own actual experience required for additive mutation/recombination. [Contract](BLIND_FRAGMENT_EVOLUTION.md). CI pending.

- dev73 real integrated trial: initial blind compositions, experience-gated additive offspring, matched control and independent selection across all seven mixture families; separate fresh final tasks and restart. No production claim.

### dev74 candidate — protected retention and native cache release

- Retain prior measured rare-family need; require no omission or cost increase before archive. Actual owned tensor-reference release for blind compositions after independent selection, shared blocks retained; integrity-bound lazy rehydration and no deletion. [Contract](BLIND_ARCHIVE_RESIDENCY.md). CI pending.

### dev73–74 final verification and dev75 continuation

- dev73 and dev74 merged. Actual seed7 blind evolution: 2 initial unknowns + recombinant, two verified positive unknown contributions during learning, final31/56 vs36 control. No archive decision, no real payload release. Tiny archive/reload tests green. Next dev75 bounded distinct-exposure cold shot lottery (PR58), six real matched jobs pending.

### dev75 final verification and dev76 continuation

- dev75 merged: all18 workflows green, six real jobs, cold exposure217→376 evaluations,11→22 verified positives,616→667 learning successes of864; final98→91 of168, control111. No archive transitions; keep opt-in. dev76 local verified group consolidation candidate PR59, CI pending.

### dev76–77 final verification; dev78–79 continuation

- dev76/77 merged: all4+19 workflows green,320/321 CPU tests x4 respectively. Actual three fits28/28 training, calibration1/4,1/4,2/4, all abstain; final94/168 both arms vs115 control. No real substitution. dev78 generic segment-preserving feature representation PR61; dev79 independent native workload evidence PR62, CI pending.

### dev78–80 final verification; dev81–82 continuation

- dev78–80 merged: all6+23+6 workflows green,321/323/323 CPU tests x4. dev80 exact same proof concat4/12 vs segment10/12 calibration, one admitted experimental child,33 evaluations,3 verified positive learning contributions, zero causal replacement; final30/56 vs39 original control. No archive. dev81 exact composite alternatives PR64, matched post-admission study; dev82 block-granular sharing PR65, real structural parity probe. CI pending.

### dev81–82 verified; dev83 continuation

- dev81 all22 workflows green,325 tests x4, real consolidation all3 abstain, no real composite comparison. dev82 all9 green, actual sharing24 references→16 unique blocks,503390208 bytes avoided, exact parity and trim/reload. Both merged. dev83 resumes pinned successful prior dev80 population for matched further learning rather than stochastic readmission. PR66 CI pending.

### dev83 final verification

- dev83 merged (PR66). Original 1,284 episodes and pinned weights restored; historical aggregate 30/56 reproduced. Both arms before 26/56; legacy/composite practice 131/192 vs142/192, child positive2 vs12 (48/49 evaluations); fresh final23/56 vs24/56, no-recall23/56 vs30/56. Child solo8/56 exact,18 positive utility; both replacement audits RETAIN_PARENTS,3 causal replacements below8, losses/coverage/workload gates fail. No general retention gain, no new admission or archive. Four CPU jobs each325 passed, real run46367326069 successful. Conditional seed19 only.
- Output artifact15352894164 (expires 2027-02-28), SHA256 f29132ca70a7e09979597c87c0ea830c6c4207108da88e7d2d648e5232ee18dc. Contains origin-copy/baseline/composite SQLite and full report; dev80 source artifact15329653108 still required for original adapters. Preserve exact lineage and do not refit.
- Next: persist a self-contained, integrity-bound population checkpoint and continue multiple matched learning phases with recall intervention, fixed holdouts, unchanged original and no promotion. [Evidence](../evidence/v08-preserved-evolution-ci.json).

### dev84–85 final verification

- dev84 merged PR67. Exact 1476-episode start and prior evaluation parity; each arm ends at1860 episodes. Recall-training fresh with recall35→37→39/56, without39→39→40; retention with recall24→25→26, without30→29→27. No-recall training fresh with recall35→35→37, without39→39→40; retention with recall24→20→23, without30→25→27. Practice recall119+121 vs121+128 of384; both RETAIN_PARENTS. No general retention gain, no new admission or archive. CPU335 tests x4; real CI successful.
- Portable checkpoint artifact15356469257 (expires 2027-02-28), outer ZIP SHA256 597048f08b74fe9497e072aed0dd74e7d9e057913c15640a3b77c37d11ba108a, inner checkpoint SHA256 efd9f63a5e74efb0117b8b3040ca1691a20e6792800fd9081dfdee984a3c0835. Both lineages preserved. Still needs durable storage outside expiring Actions artifacts.
- dev85 merged PR68: strict post-checkpoint consolidation evidence and historical compatibility verified. CPU336 tests x4 and all five real regression workflows successful; no real new-generation reproduction tested yet.
- dev86: resume both exact checkpoint branches, new matched learning, descendant-bound local requests and calibrated additive admission if eligible, with an unchanged branch retained. No gate relaxation.

### dev86–87 final verification

- dev86 merged PR69: both exact 1860-episode branches continued to2244; both NO_ELIGIBLE_REQUEST (zero eligible descendant consolidation requests), no new candidate or archive. Practice recall120+124 vs no-recall135+138 of384. No-recall inference on recall-trained line across replay/continuous/fresh suites27/40/36→30/40/39 of56 each; no-recall-trained27/40/32→30/40/39. With-recall inference recall-trained26/39/31→19/32/29 and no-recall-trained23/37/32→22/32/31. Mixed retention, no broad growth claim; CPU336 x4, both real jobs successful.
- Both exact portable checkpoints: recall_training artifact15371461701 outer ce740887876072111b91eae3dca5c3202281f2381f304bb7180544eae2da70d9 inner 7f967255ff6f7938f024313ead48090b2b82f632ed9b2d43e185676f64ddb4b1; no_recall_training artifact15370022788 outer 68c87e440398fac1c1f4b3cd8895097d01dd0dc6ca5f6b388e955f6741816fe2 inner 3e3a9b730b9d3ec15e9d66a86770b2b751aa49d9f40aee7d3de795c1bbd55e76. Expire 2027-02-28; durable archive still open.
- dev87 merged PR70: optional generation boundary for mutation and recombination, shared integrity reader and unchanged legacy proofs. CPU337 x4; all eight real regression workflows successful. Tiny recombination technical evidence, not a new actual population descendant.
- dev88: real post-boundary mutation and recombination from both exact lineages, matched control and separately admitted unknown candidates; no forced participation or default changes.


### dev88–89 final verification and priority decision (30.11.2026)

- dev88 actual: both lineages at 2628 episodes, each control + mutation u4 from consolidated u3 + recombinant u5 from u2/u0. Four staged descendants across two histories; no admission failure. Recall-trained control/mutation/recombination practice262/284/271 of384, frozen final recall129/122/128 of224, no-recall140/143/143. No-recall-trained practice277/302/287, final recall126/121/124, no-recall138/138/138. Per lineage mutation57/56 exposures and1 verified positive each; recombinant56/56 exposures and2 verified positive each. All candidate selection reports INSUFFICIENT_EXPOSURE_COVERAGE_OR_DEPENDENCIES; no archive. No generalized improvement, no promotion. CPU337 tests per Linux 3.12 log; all four CPU jobs and both real jobs successful. PR71 merged.
- dev89 local post-boundary reproductive requests: deterministic bounded neutral lotteries, no manual parent IDs, stale/forged-plan guard, technical staging only. CPU338 tests on Linux 3.12; four CPU jobs and eight real regression workflows green. PR73 merged. No real recurring autonomous cycle yet.
- Archive: main workflow46504227176 successful, draft release ID463894925, all five actual uploaded assets (four original archives plus manifest) downloaded and verified; not published. dev83/84/86 no longer dependent on expiring Actions artifacts. dev88 archives must still be added separately before expiry 2027-02-28.
- User requests random weight mutation (~5%) explicitly; add separate shape-preserving random mutation exploration with parent immutable, matched clone control, RMS definition proposed, native COW test required. [Active roadmap](ACTIVE_ROADMAP.md) governs sequence: bounded closed cycle, then LoopedWSP, then Olmicro, then target platform acceptance. No implementation of the new random mutation in this documentation round.


### dev90–92 candidate implementation and native mutation verification

Base5891bf0a8a9e44ac4d3fbc151c0e781b7ff0bc03. Hypothesis: shape-preserving random weight perturbation may add useful variation independently of structural evolution, and bounded generation driver can repeat evidence-based birth/exposure without manual parent nominations. Separate same-parent zero-rate clone, no new expert control, same seeds and budgets. No changed gate. 

## P0 work in progress — 30.11.2026

- dev88 archive PR74 merged 9f8df08e4f887cea12df63b7da71343d1768d4fc after read-only archive run46509155975 successful (both exact ZIPs 23,032,859 + 22,913,532 bytes, verifier2 tests, Linux CPU both successful, Windows matrix still running at merge). Main archive verify job142169775702 successful, draft upload job142172041821 queued at last check; durable dev88 storage not yet confirmed.
- dev90 PR75 head3776fec093ef05c6143ea6e2043358feb50af314: neutral random resident parent, identical same-ID clone control in separate branch, 5% RMS FP32 adapter-only mutation, bound historical parent manifest and receipt. Tiny tests and matched real dev88 continuation (fixed structural mutation branch in each history, all six histories excluded from practice, 384 learning tasks each, five 56-case suites, unchanged independent selection). Real run46509633633 and CPU46509633425 pending; no competence claim or main integration.
- dev91 PR76 head a01e685fdebede0b3f72db72106e57861a11f3ce (stacked on dev90): actual Qwen3 native decoder block copy-on-write. Run46510052403 job142170618787 success, tiny1 passed, real block1 in plan[[0,2],[4,6]], all11 parameter tensors achieved relative RMS .05 to within1e-6, 62,923,776 additional private parameter bytes vs251,695,104 logical total; three other blocks shared. Four hidden-input cases lengths1/5/17/31: original and zero-rate clone exact, variant output changed, exact same-environment recipe reconstruction after releasing private reference. Recipe SHA256 869d5f71782552d5cc36274d43dfbc80208b514911c84cee04b953bdfdb4a3fe. CPU matrix pending. Technical CPU native span, not yet population admission, semantic benefit, quantized or physical GPU evidence.
- dev92 PR77 head8c67560b0f06cd4f5bd4b7347eaa1352b63c3513 (stacked on dev90): bounded advance_generation driver, local request planner plus optional separate neutral random adapter slot, stage before additive admission, append-only practice, independent selection reports, new generation boundary, no automatic residency change. Two-generation tiny native test workflow46510440893 queued, CPU46510440196 pending. No real recurring cycle yet; explicit caller checkpoint/recovery and dependency-clearance remain.

Next: verify actual dev90 outcomes and regression jobs, repair if needed, merge tested candidates only. Then connect native COW to immutable expert manifest, shared pool/residency/reload and run real matched mutation; use dev92 driver for two successive actual rounds with matched no-birth control, independent selection and preserved checkpoints. Do not select lineages by holdout scores or start P1 before bounded P0 decision. No new P1/P2 model imports.


### Nutzerpräzisierung nach dev91 — vollständige Kopie

## Präzisierung der Nutzeranforderung: vollständige Expertenmutation

Die Zieloperation ist eine eigenständige vollständige Kopie des gewählten Experten, nicht die Mutation eines isolierten Adapters oder eines zufällig ausgewählten nativen Blocks. Alle zum Experten gehörenden neuronalen Gewichtstensoren und internen gewichteten Verbindungen über sämtliche Schichten sind im Mutationsraum; keine feste Auswahl von Schichten, Ports oder Kompetenzbereichen. Elternexperte und andere Experten unverändert. Kind mit eigener Identität, eigenem vollständigem rekonstruierbaren Gewichtsstand und eigener weiterer Entwicklung. dev90 (Adapter-only) und dev91 (ein nativer Block) sind ausdrücklich technische Vorversuche, keine Abnahme dieses Ziels. Nächster P0-Mutationsschritt: volle Expertenkopie und architekturweite zufällige Perturbation inklusive aller zugehörigen nativen Blöcke und Adapter; bei gemeinsam genutzten ursprünglichen Gewichten darf eine Mutation niemals andere Experten verändern. Geteilte unveränderte Bytes oder verlustfreie Delta-Repräsentation sind lediglich optionale Speicheroptimierungen nach nachgewiesener exakter unabhängiger Rekonstruktion, kein Ersatz für die vollständige Kopie als eigenständige Experteninstanz und kein Grund zur Begrenzung des Mutationsraums. Zunächst vollständige materielle Kopie als Referenz. Die bisherige 5%-RMS-Definition ist ein vorgeschlagener erster Versuch, nicht 5% der Schichten oder notwendigerweise 5% der Einträge; alternativ später zufällig ausgewählte Einträge über den gesamten Experten. Nullgewichte, Bias und Normparameter in den Mutationsraum aufnehmen; bei einem vollständig nullwertigen Tensor benötigt die RMS-Regel eine gesondert definierte Skala, nicht stillschweigend beliebige Werte. Interne Topologieänderungen (Verbindungen hinzufügen/entfernen, neue Struktur) sind eine zusätzliche spätere Variante. Der Umgang mit bereits gelernten lokalen Wahrnehmungs-/Kooperationsköpfen und externen sozialen Beziehungen ist eine separat zu prüfende Kontrollentscheidung: bisherige neutrale Initialisierung bleibt zunächst Vergleichsarm; vollständige Übernahme bzw. Mutation der eigenen Kopfgewichte separat erproben, keine automatische Übertragung historischer Nutzenevidenz auf das Kind. Keine Änderung der unabhängigen Ergebnisprüfung und Selektion.

Nur Dokumentationskorrektur dieser Runde; keine Vollmutation implementiert. Die bestehenden dev90–92 Kandidaten und Messungen bleiben unverändert als Vorversuche erhalten.


### dev93–94 implementation and full real material proof

Base dev90 3776fec093ef05c6143ea6e2043358feb50af314; user clarification d45dbc5. Hypothesis: complete material copy with architecture-wide perturbation can produce independently executable unknown competencies without modifying any parent weights. Same-structure clone and mutation, no oracle used for construction; full tensor and storage coverage measured. Actual technical evidence, not semantic benefit. 

## P0 Fortsetzung nach vollständiger Expertenkopie — 30.11.2026

- dev88 durable archive COMPLETE: main run46509815565 jobs142169775702 and142172041821 successful; unpublished draft release463936115, both original checkpoint archives and manifest actual uploaded bytes downloaded and SHA256-verified. CPU archive PR run46509155862 all green; historical dev86 draft unchanged.
- dev90 PR75 head3776fec093ef05c6143ea6e2043358feb50af314: CPU46509633425 and eight native regressions green; actual matched adapter-only experiment46509633633 both real jobs still running. dev91 PR76 technical real one-block COW46510052403 and CPU46510052246 green. dev92 PR77 technical two-generation lifecycle46510440893, A0 46510440314 and CPU46510440196 green. dev90–92 remain candidate branches until actual dev90 run finishes; no general competence claim.
- dev93 PR78 head ce2101d867862452e953c9d7400942307cb10a91: full independent material copy of every used Qwen3 blind expert tensor, including entire token embedding, all used decoder blocks and adapter/bias. Tiny native run46512411112 2 passed (clone parity, storage isolation, complete mutation, admission, descendant of material child, release/reload, tamper). Real pinned Qwen3 run46512722784 job142180046624 SUCCESS: four used blocks plus embedding and adapter =47 tensors,218509315 FP32 parameters; actual changed218509207, relative RMS range0.04999999726205414–0.05000000130296199, private payload874037260 bytes, clone disk874076334, mutant disk874077323. All four clone feature/output cases exact; all four mutant feature cases changed, one of four final output vectors changed; exact material reload, no parent aliases, additive admission and preserved parent/heads. No semantic population gain measured. Actual weight files created and reloaded on runner; only evidence manifests/report retained by this technical workflow, not cross-run durable material files. Remaining CI pending.
- dev94 PR79 head bc3450b42cdd22d4860ef138e3d0112bdb7b469d (dev93 + dev92): opt-in random slot defaults to full material mutation, explicit historical adapter mode, zero-birth control, independent selection reports. Material checkpoint directory copies all material expert files, SQLite/history/heads and report, exact file hashes, 8GiB bound, restore requires pinned external nonmaterial core identities and exact source state. Two-round tiny lifecycle with restart and matched no-birth control, CI46513304552 and CPU46513304331 queued. Native structural recombination of full material parents explicitly deferred to avoid silently reverting weights; full mutation can reproduce material descendants. Own external social head weights still neutral for clean experiment; full head-copy/perturbation and topology changes separate follow-up. No automatic residency transitions or dependency clearance, no quantization/physical GPU claims.

Next decision: verify dev90 actual comparison, dev93 regression and dev94 restart CI, integrate only tested code; then two actual generations on retained dev88 lineages with matched no-birth and complete zero-rate clone controls. Preserve full material expert bytes and independent hashes for actual persistent lineages (large-file storage remains open). Do not treat successful numeric perturbation as competence gain. Maintain P0 scope; no LoopedWSP/Olmicro integration yet.


## dev90–94 integrated; dev95 real P0 experiment — 30.11.2026

- dev90 PR75 merged 29f780baa2cc71400e40212b3124f40a5e9ff967. Actual both lineages × control/clone/adapter mutation 0.05, all six at3012 episodes; same parent u1, same seed; both Qwen jobs46509633633 and all CPU/real regression jobs green. Without recall training, practice288/294/295 of384, frozen final recall152/146/146 and no-recall187/185/185 of280. With recall training, practice254/254/255, frozen final recall160/158/158 and no-recall189/186/186. Clone/mutation evaluated49/49 (no-recall-trained) and50/50 (recall-trained), zero verified positive practice contribution for either new child. Same final frozen scores for clone and mutation in both settings; no useful advantage demonstrated. All selection reports INSUFFICIENT_EXPOSURE_COVERAGE_OR_DEPENDENCIES, no residency changes. Preserve all six branches; not select by holdout. Actual portable checkpoint pins in evidence/v08-random-weight-exploration-ci.json; Actions expiry2027-02-28, durable archive pending.
- dev91 PR76 merged c1f6d07504756074f619bfbc01c06874c63cfea3, all four CPU jobs46510052246 and A0 46510053920 green. Actual one-block numeric COW run46510052403 already documented; technical precursor only.
- dev92 PR77 merged ccd6a0e80fa1e26f99e6ac041210d7096e414b9b. Two-generation technical run46510440893 and A0 46510440314, CPU46510440196 all green. Adapter-only historical control retained.
- dev93 PR78 merged 629a0b8d72752996c6dac1f9df20b083e9b87a3d. Actual full material numeric proof46512722784 (218509315 FP32 parameters,47 tensors,874037260 private bytes, parent/clone parity and material reload exact), CPU46512722358 four green and all seven native regression workflows plus A0 green. Full material mutation is now part of main, not a population-wide competence result.
- dev94 PR79 merged 5b47ddcc3cab7c66e63ef7c4a67afe21315d7209. Tiny two-generation and material checkpoint restart run46513304552:2 passed; CPU46513304331 four green; A0 46513304310 green. Merge conflict due to previously integrated dev92 resolved using exact seven tested dev94 blobs on latest main, preserving main-only docs and unrelated files; resolution head dd5bef0b7ab02c51f175d1b6f5ff76620b3f19b4. Combined main CI pending. No automatic application of selection, durable external large-asset backup or physical GPU evidence.
- dev95 PR80 candidate head4247a27b208467343c36f4f5dca41caf5a1ce2a1: real 2 histories × 3 treatments, predeclared dev88 mutation branch 2628 episodes, 2×96 new practice with no birth/0% full material clone/5% full mutation, matched neutral seeds and logical child IDs, 112 held cases each both recall modes, all previous dev88/90 practice and old held blocked. Independent frozen assessment; historical episode-ID correction because negotiation hashes episode IDs; no positive evidence manufactured, no automatic residency. Full material snapshots of both rounds uploaded by workflow (not yet confirmed), 90-day expiry, external baseline exact source pins. Real run46515476599 ongoing, CPU46515476694 and tiny46515476638 pending. Previous candidate run46515301561 superseded; do not treat as final evidence. User still wants full expert internal weights; social heads neutral until controlled separate experiment. P0 remains active.

Next: verify six final dev95 reports and actual material snapshot uploads, compare same practice schedule, same parent lottery/IDs in clone and mutation, exact restart and paired held gains/losses before any conclusion. Archive dev90 and successful full material snapshots durably, not just manifests. If no stable improvement after two actual rounds, document and move to P1 as planned; do not iterate endlessly. P0 physical selection/dependency clearance and hardware remain unaccepted.



## dev95 actual evidence / P0 bounded decision — 30.11.2026

PR80 merged b83346d1d433fd957cd8c45677e7d985849505c5. Run46515476599 all six real jobs successful, CPU46515476694 and tiny lifecycle46515476638 successful. First candidate46515301561 failed historical parity because the frozen episode IDs changed coordination hashes; corrected in 4247a27b208467343c36f4f5dca41caf5a1ce2a1. All six histories restored exact dev88 source and historical suite parity; all 192 practice hashes identical across all six jobs. Each reaches2820 episodes, exact restored state after both rounds. Each clone/mutation treatment selected u0 then u1 by the same neutral lottery, same child IDs; four mutated and four exact-clone births total, all independent full weights. No new generation selected a material child as parent in this real run (tiny dev93 did verify such a descendant). Each treatment/history new births evaluated35+32=67 during its birth rounds. Positive verified contributions: no-recall-trained clone3, mutation3; recall-trained clone2, mutation2. No promotion or residency transition; all selection decisions INSUFFICIENT_EXPOSURE_COVERAGE_OR_DEPENDENCIES.

Control / clone / full mutation:
- No-recall training practice143/151/144 of192; final frozen recall67/64/64 and no-recall78/77/77 of112.
- Recall training practice130/140/134 of192; final frozen recall65/65/66 and no-recall79/77/77 of112.
- Full mutation has no replicated net competence gain over clone or control. Additional expert effect in learning is not durable independent improvement. The bounded two-generation exploration is complete; do not extend it solely to optimize these same tasks. Advance active research to P1 LoopedWSP single published constructed kernel after starting preservation of the actual material snapshots. P0 technical lifecycle demonstrated, not full autonomous learning, structural reproduction for material experts, dependency-clearance/application of residency, inherited head mutation, physical GPU acceptance or full goal acceptance. These remain open, not silently waived.

Actual six artifact uploads successful, total 12270820457 bytes, expire 2027-02-28; both rounds' full material SafeTensors and SQLite included. External original nonmaterial experts pinned to durable dev88 archives. Checkpoint digests and complete CI summaries: [evidence](../evidence/v08-material-generations-ci.json). Durable storage of these large artifacts still pending, not merely a recipe or manifest. GitHub release individual asset limit requires bounded parts, exact SHA256 reconstruction, never publish an app release. Preserve all treatments, not choose by held scores.



## P1 start and durable preservation — 30.11.2026

- dev90 durable archive PR81 merged 7cdf1e12986ac5d3b111ef23f9c5b76e754c5d28. Main run46517235555 verified actual downloaded asset bytes, draft release463969116, both original dev90 archives and manifest retained; no publication.
- dev95 large-archive infrastructure PR82 merged c16a8c27c3fe21bcc5bb486dbde244250678f257. Read-only synthetic exact ZIP split/reconstruct/tamper test run46517600835 succeeded, both Linux CPU jobs46517600796 green at last check; Windows still pending at merge. Main run46518065418 verify and draft jobs succeeded, six archival jobs transferring/checking actual bytes (two at a time); not yet durable acceptance. 12,270,820,457 original bytes in six source artifacts; parts <=512 MiB, exact member hashes and reconstruct original outer SHA256, no recipe-only replacement or deletion. See docs/MATERIAL_ARCHIVE.md and evidence/research-checkpoint-archive-dev95-pins.json. All existing lineage artifacts retained.
- P0 bounded decision already documented: dev95 six matched two-generation runs technically successful, no stable improvement vs identical clone/control, all 8 new experts retained; no physical residency/fully autonomous competence growth claim. Active research P1 now starts with one kernel, not Olmicro or more Qwen experiments.
- dev96 PR83 head ce5a80c3a7c5fcbb22db4910de1a7df149674ad9: published LoopedWSP parity, upstream 2752cd9f2d2e1e3e30e6686b3dbc23d8bcab875c, MIT. Pinned exact source Git blobs, independent NumPy FP64 numeric sparse attention and MLP, causal per-loop cache, input cap128 bits, max128 loops and 2M attention pairs. Actual real workflow46517951721 job142198578393 SUCCESS:161/161 independent parity cases correct and exact upstream logits, logical parameters24766 (stored entries8227), source weight file38249 bytes SHA256 1d260717a0d7ddd9866b20aba14b8512b072d290e4564e4989e667700f635e13. Depth sweep 0,1,4,8,16,32,64 exact reference logits; selected 32-bit test at16 loops failed parity (other tested depths succeeded; no monotonic guarantee). Full original 4096-token capacity not tested. No semantic population or GPU/low-precision claim. Artifact15426033235 includes original weights/config/license/report. Binary connector cannot directly fetch NPZ bytes (UTF-8 decode restriction), so original is loaded from pinned public source, not vendored into repository; actual SHA256 recorded and MIT license checked in on branch. CPU46517951543 pending; dev96 not merged yet.

Next: verify dev96 regressions, merge; preserve exact original weights (tiny artifact/pinned upstream) and integrate one numeric core through existing expert ABI with independent task/transport mapping and neutral participation heads; compare matched population without/with constructed core, no topic-based routing, no parity solution in adapter, no forced participation. If the bounded P1 experiment fails, record failure instead of broadening to several models. Keep P0 incomplete elements visible, monitor dev95 archival verification. P2 Olmicro remains deferred.



## P1 continuation — 01.12.2026

- dev95 durable archive COMPLETE: main workflow46518065418 all eight jobs successful, draft release463973635 (not published); all six original 12,270,820,457-byte combined artifacts streamed, verified both material generation checkpoint manifests and actual member hashes, losslessly split into <=512MiB parts, uploaded, actual assets downloaded, exact original ZIP bytes reconstructed and compared. All six treatment histories and both generations with actual material weights retained. See [verified receipts](../evidence/v08-dev95-durable-archive-ci.json) and pins. Main CPU46518380495 green.
- dev96 merged b97bb05cf2f4cae0703bfd3a2cbe6716ceb22993 (PR83): real reference46517951721 161/161 exact logits and oracle answers, CPU46517951543 all four jobs successful. FP64 bounded published parity core is in main; full original context, semantic generality and hardware not accepted.
- dev97 PR84 candidate c86f628a9c0ea38b7fce69e8cccd823b614d9de9. Experimental LoopedPortCore binds original pinned artifact, exact uniform two-token alphabet and transport digest, same mapping on all ports, abstains on incompatible token segments; no task name/goal/port preference/answer in execution. Explicit opt-in admission in existing social population, neutral new heads, unchanged parents. Segment-specific recurrence counters with separate source identity; legacy workload contract preserved. Actual artifact ABI smoke46578517877 in progress, CPU46578517340 Linux 3.12/3.13 success, Windows and broad existing native regressions pending. Technical smoke uses all-active only to check transport and admission, not an emergence claim.
- dev98 PR85 candidate 4254a94b65a817ab4dfa2f5181e4e2b3b5ae9a8d (stacked on dev97). Continue **both actual dev95 no-birth controls** (2820 episodes) with exact dev88 original fragments, independently verify both dev95 material manifests and retention parity. Prespecified control vs additive constructed w0; same 224 mixed binary/text practice tasks, 32 per nonempty mask, seed, recall training policy and frozen latent instruction vectors. 56 fresh mixed tasks with balanced eight label triples per mask and bit lengths9–14 vs practice3–8; 56 prior independent material retention cases, both inference recall settings without shots. Held text reused from dev95 holdout (not used as training), not wholly new linguistic items. Numeric alphabet compatibility is explicitly programmed transport, not autonomous semantic mapping. Oracle sees full group output only; no central competency router, no forced held activation. Verify actual local self-activation, exploratory exposure, positive marginal contributions and joint positive contributions with other cores, paired independent gains/losses and logical recurrent work. Independent selection with dependencies_clear=False, no archival decision applied. Save exact WSP weights/license, original adapters, origin and both final histories in verified ZIP; restore exact states. Real workflow46578787100 (two histories) queued at last check, CPU46578787021 pending. No new competence result or main integration yet.

Next: verify dev97 actual artifact smoke and full regression suite; repair if needed. Confirm dev98 source parity, actual training/held receipts, both checkpoint uploads, same schedules and outcome before merge. If bounded test fails, document and decide whether one justified correction or P2. No further model imports, no claim of general latent ABI. Full autonomous learning, material structural reproduction, applied dependency-cleared selection and physical GPU residency remain open under P0/platform gates.


**dev97 CI correction (01.12.2026):** First actual ABI smoke 46578517877 failed during Python imports before core execution, missing `packaging` used by `safetensors.torch`; workflow-only correction head 5c582863877cc0bb1c618a55060f33df8ccec730 pins packaging==26.0 and adds pip check. Corrected smoke 46579030124 and CPU46579029874 queued; unchanged runtime code. dev98 uses existing fragments dependency install and its unchanged runtime is identical to dev97. Real run46578787100 remains queued, no actual mixed results. Do not merge before the relevant regression and actual smoke evidence.


## dev97 final verification and dev98 correction — 01.12.2026

PR84 merged 160709b40519f043b3aa8d1b790e7f383bb6f664. Corrected actual smoke46579030124 PASS: pinned core, uniform ports, numeric abstention, neutral admission, recurrent workload. Four CPU jobs46579029874 successful (Linux 3.12:343 passed); all 21 additional real regression workflows on corrected head successful. The earlier smoke failure was missing packaging; dependency only fix, no numerical change. dev98 original run46578787100 both jobs failed at fixture construction after restoring exact source state (UnboundLocalError from imported fresh() shadowed by held list). Corrected candidate c07fd709c97ed2b7bd2355fa07ce67cbfb39855a, PR85 now targets main; function alias native_readout_fixtures, no changes to schedule, weights, evaluation or thresholds. Rerun46583858938 and CPU46583858966 active at last check. No real mixed competence result yet. Keep P1 bounded; do not begin P2 until measured results. Next verify actual learning, independent holdout, checkpoint restoration and paired comparisons.
