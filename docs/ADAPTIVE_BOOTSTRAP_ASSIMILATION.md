# Adaptive Bootstrap Assimilation (ABA) — Architekturentscheidung 08.12.2026

**Current bootstrap decision (09.12.2026):** The user authorized a stronger Phi ~3B-class bootstrap candidate after the final dev332 negative gates. Prioritize pinned Microsoft Phi-4-mini-instruct 3.8B in dev333/334; Granite1B remains frozen comparison and fragment source. No qualified model replacement/admission yet. The earlier Granite-specific plan below is historical where it conflicts with this priority. [Current continuation](DEVELOPMENT_CONTINUATION_ABA_DEV334_POINTER.md).

**Status: Nutzerentscheidung und Forschungsplan. Keine bestandene Assimilation.** Diese Entscheidung priorisiert den neuen Entwicklungsweg; sie ersetzt nicht die fünf Ziele aus [Vision v0.5](VISION_ARCHITEKTUR_v05.md), die dezentralen Architekturregeln, [Fragment Assimilation](FRAGMENT_ASSIMILATION.md), [K1/K2 und L1/L2](KNOWLEDGE_RELIABILITY_AND_LANGUAGE.md) oder [DL1–4](DIALOGIC_LEARNING.md). Sie löst frühere offene Bootstrap-Modellauswahl und die Priorität isolierter Fragmentversuche ab. Alte Evidenz, Kandidaten und gemessene Negativergebnisse bleiben erhalten.

## 1. Nutzerentscheidungen und Forschungsfrage

- Zunächst vollständiges, kleines, semantisch nutzbares MoE: Granite 3.1 1B-A400M-Instruct als eigene Startintelligenz, nicht bloß externer Lehrer.
- Selbstlernende, selbststrukturierende, erweiterbare Umgebung um diesen Kern entwickeln. Nachweis durch kumulativen, generalisierenden Kompetenzgewinn in natürlicher Sprache, nicht weitere isolierte fest verdrahtete Klassifikationsköpfe.
- Danach Granite 3.1 3B-A800M-Instruct (verwandte Architektur) und Phi-tiny-MoE-instruct (heterogen) als erste Assimilationsquellen; anschließend größere Modelle, Flash-Next erst bei nachgewiesenem Nutzen.
- Zweiter, konvergierender Weg: Der kleine Kern und die wachsende Population lernen, **Adapter für die latente Integration fremder ausführbarer Modellteile selbst zu entwickeln**. Wenn dieser Weg trägt, kann die ursprüngliche fragmentbasierte Architektur über gelernte Schnittstellen entstehen statt über manuell konstruierte universelle Semantik. Kein Entweder-oder: der vollständige Kern liefert anfangs Semantik, die Factory erzeugt und qualifiziert schrittweise eigenständige Fragmente mit Adaptern; Kern später weiterer Teilnehmer, reduzierbar oder ersetzbar nur bei nachgewiesener Retention.
- Keine automatische Veränderung der Originalgewichte. Keine zentrale kognitive Router-/Planerinstanz über die Population; interne native MoE-Router eines importierten Modells zulässig. Keine zweite Environment, kein separater Wissensspeicher, keine künstliche Begrenzung auf feste Top-K/Expertengruppen. Technische Ressourcenlimits, explizite Lehrerautorisierung, Herkunft, unabhängige Qualifikation und additive Versionshaltung bleiben bindend.

## 2. Modell- und Ressourcenstrategie

| Rolle | Modell | Quelle / Bindung |
|---|---|---|
| Kern | ibm-granite/granite-3.1-1b-a400m-instruct | https://huggingface.co/ibm-granite/granite-3.1-1b-a400m-instruct ; exakt bereits verwendete Revision 0da7a48b0276d500ce5922fd2b33944091fc6c09, model.safetensors SHA256 ac02591061f1344027a7e7b11dbb4143f75f166c47dc09b742f5de3ab1dde1d1 (dev256). Apache-2.0. |
| Homogene Quelle | ibm-granite/granite-3.1-3b-a800m-instruct | https://huggingface.co/ibm-granite/granite-3.1-3b-a800m-instruct ; erst bei Experimentbeginn unveränderliche Revision und alle Gewichts-/Tokenizer-Dateien pinnen. |
| Heterogene Quelle | microsoft/Phi-tiny-MoE-instruct | https://huggingface.co/microsoft/Phi-tiny-MoE-instruct ; eigener Modellcode: genaue Revision, Lizenz und Codeprüfung/isolierte Ausführung vor Laden, niemals blind trust_remote_code aktivieren. |
| Spätere Quelle | Flash-Next | kein Download, keine Modellannahme für diesen Prototyp. |

Granite 1B ist ca. 1.3B Gesamtparameter / 0.4B aktiv, Hidden-Größe 1024, 32 interne Experten; tatsächliche Config/Parameter und Speicher messen, nicht aus Modellnamen ableiten. Vorarbeit dev254 Ganzmodell/Block-Replay und dev256 2-Layer-Prefix bitgenau cold-restorable. Daraus folgt keine ausreichende Sprachkompetenz. Native LLM-Familie und genaue Version bleiben bindend. Erste Probes CPU/FP32 (numerischer Referenzpfad), BF16 und später Q8 als kontrollierte Vergleiche; Q8-Entscheidung 02.12. bleibt. Strix Halo Windows x64, 96 GiB GPU-Budget, portable Studio/Engine/Expert/Data bleibt physisches Ziel. Gewichtsbudget der drei Modelle grob 16.8 GB BF16 (kein VRAM-Benchmark). Keine Vollmodell-Backpropagation als Standard. Lokale Gradienten auf ausgewählten Side-Netzen/Adaptern, cached detached latents, BF16/FP32 Training; Q8 für qualifizierte Inferenzmaterialien. Ressourcenlimits für Token, Layer, Iterationen, Speicher, Trainingsschritte und Hardwarezeit; nicht harte kognitive Top-K.

## 3. Zwei eng verbundene Architekturpfade

```mermaid
flowchart LR
 U[Natürliche Sprache] <--> C[Granite 1B Kern - frozen]
 C <--> P[Versionierte latente Ports]
 P <--> W[Bestehende Environment / Workspace]
 W <--> E[Adaptive autonome Experten]
 W <--> K[KnowledgeLedger / Erfahrung]
 E --> F[Expert Factory - begrenzte Konstruktion]
 T[Autorisierte externe Quellen / Fragmente] <--> A[Trainierbare Adapter]
 A <--> W
 F --> A
 A --> V[Unabhängige Qualifikation]
 V --> E
```

A: Vollständiges Kernmodell als semantischer Ausgangspunkt, native Side-Netze und laterale residuale Korrekturen. Sprache ist Ein-/Ausgang, kein vorgeschriebener interner Denkkanal. Eigene Experten werden an realen Zuständen aktiv, können andere Experten rekrutieren, erhalten Zustände und kommunizieren über lokale Relevanz, nicht eine zentrale Aufgabenklassifizierung.

B: **Adapter-Assimilation (lernender Konstruktor)**. Fremde Fragmente sind tatsächlich ausführbare native Bereiche mit eigenem Eingangs-/Ausgangsvertrag (Layer/Block, nicht beliebige Tensor-Schnitte), Originalgewichten, Token/Positions-/Cache-Verträgen. Factory erzeugt Kandidaten aus einer begrenzten Typbibliothek (lineare/low-rank Projektion, normierte Residualbrücke, Cross-Attention/latente Slots, später zustandsbehaftete Module). Kern darf eine typisierte Lerninitiative oder Konstruktor-Spezifikation vorschlagen; Validator prüft Ressourcen, Quellen, Formen, Identität, Training, Zulässigkeit. Optimierer trainiert nur Kandidat, nicht unkontrolliert Runtime. Lernen eines Adapters bedeutet reale Gewichtsänderungen aus Trainingsdaten; "Modell lernt Adapter zu bauen" zusätzlich nachweisen durch selbst initiierte, erfolgreich qualifizierte neue Schnittstellen und später Transfer auf ungesehene Modellteile. Ein Hostskript mit fest vorgegebener Adapterform ist lediglich die erste technische Voraussetzung, keine Selbstorganisation.

Repräsentationen sind nicht durch gleiche Tensorform semantisch kompatibel. Gleichfamilige Paare zuerst, unterschiedliche Tokenizer danach über unabhängige Textspannen oder gelernte Attention-Slots statt erzwungener Token-1:1-Zuordnung. Kein KV-Cache-Transfer als erste Schnittstelle. Input und Output getrennt qualifizieren. Für bidirektionale Kommunikation causal time ordering: gelesener Zustand, begrenzte lokale Verarbeitung, nur danach zulässige Injektion; keine Zukunftsinformation, kein unbegrenzter Loop. Kern- oder Quellenabhängigkeit explizit messen. Der vollständige Kern ist innerhalb der Environment ein Teilnehmer, nicht der permanente Chef.

## 4. Lernen, Kompetenzen, Wachstumszyklus

1. Tatsächlicher Misserfolg/Unsicherheit oder hoher Ressourcenverbrauch wird als epistemisch getrennte Erfahrung festgehalten. Kein bloßes Router-Signal ist Beleg.
2. Lokaler Kompetenzbedarf löst eine begrenzte Lerninitiative aus; autonome Initiierung getrennt von host-vorgegebener Testaufgabe prüfen.
3. Factory schlägt Adapter/Experte/Erweiterung vor; Quellenrechte und Provenienz, Budget, Material-ID, Original-Pins, Scope, Eltern, Datenaufteilung festschreiben.
4. Kandidat erhält echte latente Zustände und unabhängige Lernsignale. Erste Lernziele: Residualrekonstruktion oder alignment (nur strukturell); anschließend Task-/Verhaltensverlust und Distillation bei tatsächlich besseren Quellen; Retention/Rehearsal und Teacher Dropout. Keine held labels als Eingabe, keine nachträgliche Schwellenanpassung. Nach Training neue Revision, nicht Überschreiben des bisherigen Kandidaten.
5. Unabhängige Qualifikation (auch Kosten, Negativkontrollen, Verteilung, Retention). Kein Beweis allein durch Antwort eines Lehrers oder Zunahme von Modellparametern.
6. Nur bestandene Kandidaten additiv in bestehende Registry/Population aufnehmen, dokumentierte Abhängigkeiten, Wiederherstellbarkeit, eventuelle Quarantäne und Korrektur. Keine Admission durch Testskript ohne vollständige Gates.
7. Selbstständiger Lernzyklus wiederholt sich auf weiteren unabhängigen Aufgaben. Bei redundanten Fähigkeiten konsolidieren; Originale behalten. Externe Quelle offline, nach Prozessneustart; eigene Kompetenz gegen eingefrorenen Ausgangskern vergleichen.

## 5. Versuchsplan und harte Abnahmen

| Stufe | Implementierung / Messung | Akzeptanz und Grenze |
|---|---|---|
| A1/dev296 | Vollständiges gepinntes Granite 1B, natürliche deutsch/englische Prompts, echte generative Inferenz; native Boundary; read/write Hidden-State-Port, disabled und zero-delta | Exakte Token-/Logitparität mit Original bei abgeschalteter/Null-Brücke, unveränderte Originalgewichte; tatsächlicher nicht-null Eingriff beeinflusst nachfolgende Logits. Getrennte vorab fixierte Sprach-Gates; keine generelle Semantikbehauptung aus technischer Parität. |
| A2 | Kleine trainierbare low-rank/Side-Adapter an tatsächlichen Layerzuständen, echte Trainingsschritte und cold restore | Getrennte train/held Texte; source pins; Verbesserung gegenüber Null/Zufall auf unabhängigen held latents; gleiche Ergebnisse bei Neustart. Rekonstruktion ist noch keine semantische Kompetenz. |
| A3 | Erste universelle zustandsbehaftete Experten mit Input/Output/Recruitment, vorhandene Environment und Factory | Native lokale Relevanz, keine fest verdrahtete Lösung im Kopf/Encoder/Decoder; kontrollierte Injektion und echtes bidirektionales Verhalten; full vs zero/shuffled/unrelated/matched compute. |
| A4 | Bedarf und selbst vorgeschlagene Lerninitiative für neue Kompetenz bzw. neuen Adapter | Ohne vom Host vorgegebenen Experten-/Adapterentscheid; typed bounded spec, wiederholbare Entscheidung, Negativfall ohne unnötiges Wachstum. |
| A5 | Tatsächliche strukturelle Erweiterung, mehrere Lernzyklen | Neue qualifizierte Revision/Experte, lokale Kooperation, Admission/Quarantäne, keine Altkompetenzverluste; Vergleich gleicher Parameter-/Rechenbudgets gegen nicht adaptiven Kern und normale PEFT. |
| A6 | Kumulativer semantischer Kompetenzgewinn ohne externe Quellen | Unabhängige Aufgabenfamilien und Paraphrasen, offene Generierung zusätzlich objektiv prüfbare Semantik, cold restart, Retention; keine Promptlösung, keine reine Wiederholung/RAG. |
| A7 | Granite 3B als externe latent-only Quelle | Erst Quellenkompetenz gegen Kern belegen; paired source-off/zero/shuffled/real; teacher offline nach Lernen; dauerhafter Gewinn auf neuen Aufgaben. |
| A8 | Phi-tiny als heterogene latent-only Quelle | Getrennte sichere Ausführung, unterschiedliche Repräsentationen/Tokenizer; gleiche Kontrollen; keine bloß textuelle Transferbehauptung. |
| A9 | Originale Fragmentarchitektur durch selbst erlernte Adapter / Konsolidierung | Neue ungesehene Fragmente autonom anbinden, Quelle vollständig entzogen, persistente unabhängige Gewichte, kumulative Retention und Generalisierung. Kern optional reduzieren nur bei gemessener Gleichwertigkeit. |

Bei allen Stufen: Baseline, train/validation/held nach Familien getrennt, fixe Seeds, unveränderliche Quellen/Code, unveränderte Originale, alle negativen Ergebnisse sichern; getrennte technische und wissenschaftliche Gates. Held-Evaluation darf nicht stillschweigend als Training dienen. Report Rohantworten, Zustands-/Gewichtspins, tatsächlich ausgeführte Calls, Ressourcen, Datenherkunft, konkrete Intervention. Offene Sprachaufgaben nicht allein per Stringgleichheit beurteilen; strikte Antwortformatmetrik getrennt von begrenzter normalisierter Inhaltserkennung und später unabhängiger semantischer Evaluation. Keine generalisierte AGI-Aussage. A6 und A9 sind Forschungsmeilensteine, nicht erwartete garantierte Erfolge.

## 6. Literatur und Auswahlrationale

Aus Recherche 08.12.2026, methodische Ausgangspunkte, **keine Replikationsbehauptung**:
- Ladder Side-Tuning (https://arxiv.org/abs/2206.06522): getrenntes trainierbares Seitennetz, Gradienten nicht durch großes Basismodell nötig; nicht unmittelbar übertragbare Speicherersparnis.
- CALM (https://arxiv.org/abs/2401.02412): Komposition eingefrorener LLM über Cross-Attention, nicht autonome Assimilation.
- SEMA (https://arxiv.org/abs/2403.18886): Neuheit/Adapterexpansion, überwiegend visuelle Continual-Learning-Evaluation; Router nicht übernehmen.
- Progressive Neural Networks (https://arxiv.org/abs/1606.04671), Progress & Compress (https://proceedings.mlr.press/v80/schwarz18a.html): additive Kapazität, spätere Konsolidierung.
- Recurrent Independent Mechanisms (https://arxiv.org/abs/1909.10893), Shared Global Workspace (https://arxiv.org/abs/2103.01197), Perceiver (https://proceedings.mlr.press/v139/jaegle21a.html): selektive modulare Kommunikation, kompakter latenter Raum.
- Activation Communication (https://proceedings.mlr.press/v267/ramesh25a.html): Aktivierungstransfer als methodische Vergleichslinie; keine Identitätsannahme.
- Frühere Recherche nannte Bicameral Model, LatentMAS, Cache-to-Cache, StateBridge und causal KV-cache audits als weitere Ansatzpunkte. Vor Übernahme exakte Paper/Version/Code und Aussageumfang erneut prüfen. Kein unbestätigter Benchmarkwert als Abnahme.

## 7. Repository und Übergabe

Bestehende Bausteine wiederverwenden: Environment, Population, Expert Factory, KnowledgeLedger, ExperienceIndex, guarded review, memory transactions, conflict lifecycle, NativeLanguageExpert, FragmentStore- und Granite-prefix-Probes. dev231–233 integriert; dev234 sequenzieller Integrationskandidat; dev291–295 CPU-Matrizen technisch PASS, wissenschaftliche Sprachgates dev292 FAIL, dev295 tatsächliche Jobs abgeschlossen, Bericht gesondert auditieren. dev290 negative native-memory-withholding-Befunde bleiben unverändert. Kein Bulk-Merge alter Forschungszweige, keine Freigabe ohne genaue CI/Blob-Prüfung. Forschungsbasis dev295 exact f4fd8d93f850b060ffe07a4a5808161ea27ec671, PR301. Der nächste nummerierte Kandidat dev296 setzt A1 um. Alte isolierte Kopf-Sweeps nicht fortführen, sofern keine materiell neue Hypothese; K1/K2 und DL1–4 bleiben notwendige Querschnittsziele. Für den nächsten Chat zuerst dieses Dokument und dann den neuesten dev296+ Fortsetzungsstand lesen; GitHub-Status/Artefakte direkt verifizieren.
