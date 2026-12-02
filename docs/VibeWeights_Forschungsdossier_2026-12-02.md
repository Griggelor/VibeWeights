# VibeWeights — Forschungsdossier und Entwicklungsempfehlungen

**Stand:** 02.12.2026 · Literatur- und Projektrecherche, keine Architekturfreigabe

**Projektbasis:** [Repository](https://github.com/Griggelor/VibeWeights), `main` beim Abruf `73fa2199f3c722b3a194989551e8c89716d2393b`; [Vision v0.5](https://github.com/Griggelor/VibeWeights/blob/main/docs/VISION_ARCHITEKTUR_v05.md), [Roadmap](https://github.com/Griggelor/VibeWeights/blob/main/docs/ACTIVE_ROADMAP.md), [Knowledge-first](https://github.com/Griggelor/VibeWeights/blob/main/docs/KNOWLEDGE_FIRST_LEARNING.md), [Memory v0.7](https://github.com/Griggelor/VibeWeights/blob/main/docs/MEMORY_ARCHITECTURE_v07.md), [Evolutionsvertrag](https://github.com/Griggelor/VibeWeights/blob/main/docs/EVOLUTIONARY_POPULATION_CONTRACT.md).

## Kurzfazit

Die bisherige Runtime ist eine brauchbare experimentelle Basis. Die wesentlichen Forschungsengpässe sind nun funktional aussagekräftige latente Schnittstellen, reproduzierbarer Kompetenzerwerb und Retention unter veränderter Kooperation, nicht weitere Modellimporte. Die negative Olmicro-Readout-Studie ist ein wertvoller Hinweis: mehr technische Integration oder Exposition allein reicht nicht aus. Ein kleiner Satz gezielter Experimente ist besser als weitere Optimierung der bisherigen binären Aufgaben.

1. Q8 ist der bevorzugte Gewichtsformatpfad für geeignete Kerne. FP32/FP64 bleiben Referenz und für empfindliche Komponenten zulässig. Keine globale Q4-Pflicht.
2. Nach P3 die Expert Factory um begrenzte, reproduzierbare Gewichtsprogramme erweitern; formale Konstruktion, gezielte Gewichtsänderung und Destillation getrennt messen.
3. Latente Interoperabilität mit Ankerrepräsentationen und trainierbaren kleinen Übersetzern testen, bevor KV-Cache-Transfer oder komplexe Crosscoder eingeführt werden.
4. Lokale Relevanz, kontrafaktischer Beitrag, Unsicherheit und explorative Exposition getrennt lernen. Keine zentrale fachliche Route.
5. Wissensledger, episodische Erfahrung, Gewichte und Organisationszustand getrennt halten. Konsolidierung muss neue unabhängige Fähigkeiten und Retention nachweisen.
6. Den rekurrenten Workspace mit expliziten Zustands-, Kommunikations- und Halteverträgen weiterentwickeln. Ein reicherer Informationsaustausch ist nicht automatisch nützlicher.

## Recherchemethode und Grenzen

Gezielte Webrecherche über arXiv, Konferenzseiten, Forschungsgruppen, Quellcode-Repositories und Herstellerdokumentation, mit Schwerpunkt auf 2026 sowie grundlegenden älteren Arbeiten. Primärquellen bevorzugt; neuere Preprints/Blogs ausdrücklich als solche gewertet. Die folgende Auswahl ist breit und kuratiert, keine systematische Metaanalyse oder erschöpfende Volltextprüfung aller Publikationen. Bei nicht erreichbaren Volltexten ist die Bewertung auf verfügbare Abstracts bzw. Projektbeschreibungen begrenzt. Keine fremden Experimente lokal reproduziert, keine Lizenzfreigabe für Übernahme von Code oder Gewichten erteilt. Quantitative Angaben zu Papers sind berichtete, aufgabenspezifische Ergebnisse; keine zwischen Studien harmonisierte Rangliste. Projektmesswerte stammen aus tatsächlichen GitHub-CI-Berichten.

## 1. Gewichtsraum, Expert Factory und gezielte neuronale Konstruktion

| Quelle | Ansatz und Befund | Übertragung / Grenze |
|---|---|---|
| [WeightCode, 19.11.2026](https://arxiv.org/abs/2611.25476), [Code](https://github.com/Gen-Verse/WeightCode) | Ausführbare Gewichtsprogramme installieren gezielte Berechnungen, können auf andere Instanzen erneut angewandt werden und weitere Fähigkeiten hinzufügen. | Sehr hohe Priorität. Rezept als eigenständiges Artefakt neben Gewichten, modellspezifische Rekonstruktion. Kopierte Deltas und sequentielle Änderungen können interferieren; keine allgemeine Assimilation bewiesen. |
| [WeightLoop, 05.11.2026](https://arxiv.org/abs/2611.07319) | Ein vom LLM erstelltes festes Editierprogramm nutzt später experimentelles Feedback zur persistenten Anpassung. | Wiederverwendbarer begrenzter Lernoperator statt immer neuer Lehreraufrufe. Offline-Replay in konkreter Domäne, kein Nachweis autonomer allgemeiner Kompetenz. |
| [Language Models Can Rewrite Their Own Weights, 16.11.2026](https://arxiv.org/abs/2611.21885) | 27B-Modell erzeugt eigene Gewichtsänderung; 6,6 Prozentpunkte auf 490 ungesehenen Aufgaben berichtet; kleinere getestete Modelle scheitern. | Separater starker Lehrer/Editor kann sinnvoll sein; Selbstreparatur ist nicht gleich allgemeinem Lernen. Originale unverändert lassen. |
| [Keel, 18.11.2026](https://arxiv.org/abs/2611.25257) | Frontier-Lehrer analysiert und repariert Wiederholungsschleifen kleiner VLMs in Gewichten. | Mechanismusorientierte Reparaturen als Kandidaten, keine globale Halteschwelle nach Holdout optimieren. |
| [Sparks, 02.11.2026](https://rikiyat.github.io/blog/weight-space-programming/) | Forschungsblog über erste direkte LLM-Gewichtsanalysen/-konstruktion; spätere Antwort auf Kritik. | Inspirationsquelle, nicht als validierte allgemeine Methode behandeln. |
| [Program-as-Weights, 02.07.2026](https://arxiv.org/abs/2607.02512) | Trainierter 4B-Compiler erzeugt kleine Adapter für eingefrorenen Qwen3-0.6B-Interpreter. | Fuzzy-Funktionen als lokal wiederverwendbare Experten. Compilertraining, spezialisierter Interpreter und Aufgabenverteilung begrenzen Übertragbarkeit. |
| [Tracr, NeurIPS 2023](https://proceedings.neurips.cc/paper_files/paper/2023/hash/771155abaae744e08576f1f3b4b7ac0d-Abstract-Conference.html), [Code](https://github.com/google-deepmind/tracr) | Kompiliert explizite Programme in Transformergewichte. | Formale Referenzen und Interpretierbarkeit; kein automatischer semantischer Kompetenzerwerb. |
| [ALTA, 2024](https://arxiv.org/abs/2410.18077) | Programmierung von Schleifen und Gewichtscompiler für Universal Transformer. | Nächster formaler Konstruktionspfad neben LoopedWSP; Originalsemantik, Laufzeit und Zahlenpräzision prüfen. |
| [Synthesis and Verification of Transformer Programs, IJCAI 2026](https://ijcai.org/proceedings/2026/434) | Automatische Verifikation/Synthese in C-RASP. | Formale Eigenschaftsgates für geeignete Experten; Sprachklasse begrenzt. |
| [LoopedWSP, 23.11.2026](https://mbzuai-oryx.github.io/LoopedWSP/), [Code](https://github.com/mbzuai-oryx/LoopedWSP) | LLM-konstruiertes iteratives neuronales Algorithmusmaterial. | Bereits im Projekt nachgewiesene Paritätsreferenz; nicht mit allgemeiner Intelligenz verwechseln. |
| [Text-to-LoRA, 2025](https://arxiv.org/abs/2506.06105), [Code](https://github.com/SakanaAI/text-to-lora) | Hypernetwork erzeugt Adapter aus Aufgabenbeschreibung. | Vergleichsarm für Expert Factory; feste Backbone-Kompatibilität. |
| [SHINE, 06.02.2026](https://arxiv.org/abs/2602.06358), [Code](https://github.com/Yewei-Liu/SHINE) | Kontext wird in einem Durchlauf in LoRA-Adapter überführt. | Knowledge-first: aus geprüften Quellen ein langlebiges Gewichtsartefakt ableiten. Faktenledger bleibt kanonisch. |
| [Weight Space Learning Survey, 10.03.2026](https://arxiv.org/abs/2603.10090) | Geometrie, Repräsentation und Generierung im Gewichtsraum. | Literaturkarte für weitere gezielte Recherchen, keine einzelne einsetzbare Methode. |

## 2. Latente Schnittstellen und heterogene Assimilation

| Quelle | Ansatz und Befund | Übertragung / Grenze |
|---|---|---|
| [Relative representations, ICLR 2023](https://luca.moschella.dev/publication/moschella-relative-representations-2023/), [Code](https://github.com/lucmos/relreps) | Ähnlichkeiten zu gemeinsamen Ankerbeispielen bilden relative Repräsentation. | Erste kostengünstige ABI-Brücke; Ankerqualität, nichtlineare Unterschiede und ungesehene Semantik testen. |
| [Model Stitching, NeurIPS 2021](https://papers.nips.cc/paper/2021/hash/01ded4259d101feb739b06c399e9cd9c-Abstract.html) | Trainierbare Verbindungsabbildung zwischen eingefrorenen Modellteilen. | Funktionsprobe statt allein Cosinus-/CKA-Vergleich. Rohes Zusammenstecken von Fragmenten nicht voraussetzen. |
| [Platonic Representation Hypothesis, 2024](https://arxiv.org/abs/2405.07987) | Empirische Ähnlichkeit und Konvergenzhypothese gelernter Repräsentationen. | Motivation für gemeinsame Semantik; keine Identität von Koordinaten oder garantiert universelle Sprache. |
| [Multi-Way Representation Alignment, ICML 2026](https://proceedings.mlr.press/v306/achara26a.html) | Gemeinsamer orthogonaler Repräsentationsraum via Generalized Procrustes Analysis. | Alternative zum paarweisen Adapterwachstum; Abstract verfügbar, Volltextabruf nicht gelungen. |
| [Cross-Architecture Model Diffing with Crosscoders, 12.02.2026](https://arxiv.org/abs/2602.11729) | Gemeinsame und architekturspezifische sparse Features identifizieren. | Diagnose von nützlichen, redundanten und unterschiedlichen Kompetenzen; Feature-Vorkommen ist kein Kausalnachweis. |
| [Sparse Crosscoders, Anthropic 2024](https://transformer-circuits.pub/2024/crosscoders/) und [Diffing-Update 2025](https://transformer-circuits.pub/2025/crosscoder-diffing-update/) | Vorläufige Forschung zu Features über Schichten und Modelle. | Später mögliche Hilfsmittel für strukturelle Assimilation und Interferenzmessung. |
| [LatentMAS, 2025 / ICML 2026](https://arxiv.org/abs/2511.20639), [Code](https://github.com/Gen-Verse/LatentMAS) | Latente Gedanken, gemeinsamer Arbeitsspeicher, keine Textvermittlung in den internen Schritten. | Referenz für Workspace und Decodertrennung; nicht ungeprüft auf beliebige inkompatible Kerne übertragen. |
| [Latent Space Communication via KV Cache Alignment, Januar 2026](https://arxiv.org/abs/2601.06123) | Gelernte Projektionen zwischen KV-Räumen. | Modellabhängige Übersetzer; nicht universeller Cache-ABI. |
| [Latent Cache Flow, Mai 2026](https://arxiv.org/abs/2605.22863) | Kompakter Cachekanal, Cross-Context-Variante. | Bandbreite/Adapterkosten reduzieren; Patent-/Lizenzlage separat klären, kein direkter Austausch mit recurrent GDN state. |
| [Dual-Cache Latent Space Communication, August 2026](https://arxiv.org/abs/2608.20617) | XKV übersetzt/retrieviert Informationen aus heterogenen Cachegeometrien. 45 Datensatz-Modellpaar-Konfigurationen berichtet. | Fortgeschrittene Option erst nach kleinem Funktionsnachweis. Aufwand gegen Anker und Hidden-State-Brücke vergleichen. |
| [Beyond Tokens, Juni 2026](https://arxiv.org/abs/2606.05711) | Taxonomie: Nachrichtentyp, Ausrichtung, Fusion. | ABI explizit nach Typ, Raum, Provenienz und Anwendung strukturieren. |
| [HeteroFusion, EMNLP 2026](https://aclanthology.org/2026.emnlp-main.939/) | Funktionale Topologieausrichtung und konfliktbewusste Fusion. | Spätere Architekturübertragung; Abstract, kein vollständiger Methodencheck. |
| [LS-Merge, ICLR 2026](https://proceedings.iclr.cc/paper_files/paper/2026/hash/ef0f1d04d0c43fd3e8f9fb9e56111d50-Abstract-Conference.html) | Gewichte in glattem latentem Raum kodieren und zusammenführen. | Langfristige Gewichtskonsolidierung als Forschung, nicht direkter Ersatz für runtime-seitige Kommunikation. |

### Vorgeschlagenes Experiment: Latent Bridge 0

Zwei eingefrorene vorhandene Familien, neue parallele Ankerbeispiele mit identischer zugrundeliegender Semantik. Getrennte Anker-, Kalibrations-, Auswahl- und Testdaten. Vergleiche: Embedding-only; bisheriges gepooltes Readout; relatives Ähnlichkeitsprofil; Ridge/orthogonaler Übersetzer; kleine MLP-Brücke. Gleiches Parameter-/Beispielbudget soweit sinnvoll, keine aus dem Test abgeleitete Schichtwahl. Miss Retrieval, funktionale Übertragung, Kalibration, Coverage/Abstention, Oracle-Erfolg, Beitrag zum Ensemble, Kosten. Falsche Anker/zufällige Translation als Negativkontrolle; Teacher und Adapter dürfen die Zielaufgabe nicht als verstecktes Orakel lösen. Erst nach echter funktionaler Verbesserung richer hidden states / XKV untersuchen. Nicht automatisch in alte P2-Holdouts zurückkehren.

## 3. Dezentrale Organisation, lokale Experten und kausale Beiträge

| Quelle | Ansatz | Übertragung / Grenze |
|---|---|---|
| [Continual Learning via Local Module Composition, NeurIPS 2021](https://proceedings.nips.cc/paper_files/paper/2021/hash/fe5e7cb609bdbe6d62449d61849c38b0-Abstract.html), [Code](https://github.com/oleksost/LMC) | Modullokale Relevanz und Outlier-getriebenes Wachstum; bei vielen Modulen erschwerte Auswahl. | Sehr nahe am eigenen Wahrnehmungskopf. Lokales Modell der Eingabeverteilung zusätzlich zur erwarteten Nützlichkeit; OOD und Neuheit nicht automatisch Kompetenz. |
| [Recurrent Independent Mechanisms, ICLR 2021](https://mlanthology.org/iclr/2021/goyal2021iclr-recurrent/) | Eigenständige rekurrente Mechanismen, sparse Aufmerksamkeit und bedarfsbezogene Aktivierung. | Strukturvorbild für lokale Zustände; nicht unverändert das Konkurrenz-/Top-k-Gating importieren. |
| [Shared Global Workspace, ICLR 2022](https://mlanthology.org/iclr/2022/goyal2022iclr-coordination/) | Gemeinsamer kapazitätsbeschränkter Kanal unterstützt Koordination und Spezialisierung. | Kommunikation als begrenzte Ressource, lokale Gruppen und globale Zusammenfassung; kein zentraler kognitiver Planer. |
| [Neural Production Systems, NeurIPS 2021](https://papers.nips.cc/paper/2021/hash/d785bf9067f8af9e078b93cf26de2b54-Abstract.html) | Regeln werden auf Entitäten gebunden, dynamische sparse Interaktionen. | Typisierte Objekte, Relationen und Gültigkeitsmasken statt allein drei additiver Zahlenports. |
| [CR-DMS, September 2026](https://doi.org/10.1016/j.neucom.2026.135079) | Repräsentationsgetriebene Erweiterung und Komplexitätsregularisierung. | Redundanz und Kapazitätsbedarf messen; Architektursearch nicht zentral übernehmen. |
| [DeModCL, 2026](https://ieeexplore.ieee.org/abstract/document/11664356) | Dezentrales Continual Learning mit ausgerichteten Modulen und selektiver Zusammenarbeit. | Verwandte verteilte Lernprobleme; Edge-Clients sind nicht automatisch neuronale Experten. |
| [CCPO, März 2026](https://arxiv.org/abs/2603.21563), [Code](https://github.com/bhai114/ccpo) | Kontrafaktische individuelle Beiträge gegen globales Reward-Signal. | Bestehende isolierte Aktivierungscredit-Politik ausbauen, keine Beliebtheitsspirale. |
| [Shapley-Coop, NeurIPS 2025](https://papers.nips.cc/paper_files/paper/2025/hash/80164880902980257ef58412322fc374-Abstract-Conference.html) | Kooperationsanreize über marginale Beiträge. | Synergien, Redundanz und seltenen Nutzen berücksichtigen; kombinatorische Kosten begrenzen. |
| [C3: Exact Is Easier, 2026](https://arxiv.org/abs/2603.06859), [Code](https://github.com/EIT-EAST-Lab/C3) | Fixierte Historie und alternative Aktionen zur kausalen Zurechnung. | Inspiration für Zustandssnapshots vor Einladungen und Beiträgen. Latente Zustände müssen explizit reproduzierbar sein; Textagenten-Annahmen nicht ungeprüft übernehmen. |

### Vorgeschlagene Kredit- und Aktivierungstests

Ein Experte führt getrennte Schätzungen für lokale Relevanz, inkrementellen kausalen Nutzen, Unsicherheit und Kosten. Nur verifizierte Erfahrung als Trainingssignal; keine Bewertung anhand eigener Confidence. Teste auf synthetisch bekannten Abhängigkeiten: A und B einzeln wertlos, gemeinsam korrekt; A/B redundant; C selten unverzichtbar; D häufig aktiv, aber schädlich. Vergleiche leave-one-out mit wenigen budgetierten kontrafaktischen Teilkoalitionen. Für eine Coalition mit Wert v: D_i=v(S)-v(S\{i}); Paarinteraktion v(S)-v(S\{i})-v(S\{j})+v(S\{i,j}). Diese Größen gelten für die fixierte Koalition und sind keine universellen Kompetenzwerte. Nicht ausgeführte alternative Zustände als unbekannt kennzeichnen.

## 4. Rekursive Berechnung, Reasoning und Zustände

| Quelle | Ansatz | Übertragung / Grenze |
|---|---|---|
| [Adaptive Computation Time, 2016](https://arxiv.org/abs/1603.08983) | Lernbare Anzahl interner Schritte. | Haltekopf gegen feste Tiefen und harte Budgets vergleichen. |
| [Huginn / Recurrent Depth, 2025](https://arxiv.org/abs/2502.05171), [Code](https://github.com/huskydoge/recurrent-pretraining) | Recurrent core mit variabler effektiver Tiefe; 3,5B-Demonstration. | Architekturidee statt weiterer Import eines großen Modells. |
| [Tiny Recursive Model, 2025](https://arxiv.org/abs/2510.04871) | Kleine geteilte rekurrente Netze für strukturierte Puzzles. | Wenige Parameter, iterative Tiefe; Benchmarkprotokolle/Training/Testzeitkosten berücksichtigen. |
| [Lattice Deduction Transformers, Mai 2026](https://arxiv.org/abs/2605.08605), [Code](https://github.com/lcrh/lattice-deduction-transformers) | Projektion latenter Zustände über Deduktionslattice, korrekte Antwort oder Abstention auf getesteten Aufgaben fast immer. | Explizite Zustandsrestriktionen und sichere Verifikation, keine allgemeine Soundness behaupten. |
| [Latent Recurrent Thoughts, September 2026](https://arxiv.org/abs/2609.01117) | Kleiner rekurrenter Reasoner verfeinert kontinuierliche Latents; eingefrorener LLM-Decoder. | Sehr nahe an Denken getrennt von Sprache; Decoder muss kausal geprüft werden, damit er nicht heimlich die Aufgabe löst. |
| [What Limits Recursive Reasoning Models, September 2026](https://arxiv.org/abs/2609.39967) | Kontrollierte Untersuchung von Trainingshorizont, Rekursion und Zustandsupdates. | Schleifen nicht einfach maximieren; Fortschritt, effektive Tiefe und Stabilität prüfen. |
| [CHARM, September 2026](https://arxiv.org/abs/2609.33270), [Code](https://github.com/water-vapor/charm) | Strukturierter sparse Aufgabenspeicher mit rekurrentem Reasoning. | Alle Speicherparameter und Zusatzdaten in Kostenbilanz aufnehmen; nicht allein Backbone-Größe. |
| [CLRS Benchmark, ICML 2022](https://proceedings.mlr.press/v162/velickovic22a), [Code](https://github.com/google-deepmind/clrs) | Klassische algorithmische Aufgaben und Ausführungshinweise. | Neue formal überprüfbare Aufgabenfamilien und OOD-Längentests, nicht erneut nur Parität. |

### Vorgeschlagenes Experiment: typisierter rekurrenter Workspace

Keine globale kognitive Route. Nachrichten enthalten Typ, Raum-/ABI- und Quellenidentität, Gültigkeitsmaske, Zustand/Revisionsbezug und Budget. Erlaubte Updates lokal und revisionsgebunden. Ein technischer Scheduler sorgt lediglich für Zustellung, Speicher, Grenzen und Konfliktprüfung. Teste feste Schleifentiefen gegen Haltekopf, Fortschritt, Wiederholungs-/Zyklusabbruch und unabhängige Verifikation. Ein möglicher erster Zustandsvertrag: ein Graph aus Objekten und Relationen mit monotoner Einschränkung zulässiger Werte. Identische Orakelregeln für symbolischen und neuronalen Vergleich, keine versteckte Berechnung im Decoder. Temporäre Gruppen dürfen sich überlappen und verändern. Rechen-, Nachrichten- und Speicherbudgets separat.

## 5. Kontinuierliches Lernen, Gedächtnis und Konsolidierung

| Quelle | Ansatz | Übertragung / Grenze |
|---|---|---|
| [Language Models Need Sleep, Juni 2026](https://arxiv.org/abs/2606.03979), [Google Research, 27.10.2026](https://research.google/blog/the-sleep-framework-a-new-way-for-llms-to-retain-knowledge-in-continual-learning/) | Knowledge Seeding/Distillation, Replay und selbst erzeugte Curricula. | Konsolidierungsmodus am Ende autorisierter Lernzyklen, kein unkontrolliertes Training während des Antwortens. |
| [Nested Learning / HOPE, NeurIPS 2025](https://proceedings.neurips.cc/paper_files/paper/2025/hash/4309616aaed8e848009bc4a7ef73b493-Abstract-Conference.html) | Unterschiedliche Lern-/Gedächtniszeitskalen und selbstmodifizierende Komponenten. | Lokale Aktivierungsköpfe, Organisationsgedächtnis und Kompetenzgewichte mit separaten Updatefrequenzen. |
| [Titans, NeurIPS 2025](https://proceedings.neurips.cc/paper_files/paper/2025/hash/a4ca07aa108036f80cbb5b82285fd4b1-Abstract-Conference.html), [Titans + MIRAS](https://research.google/blog/titans-miras-helping-ai-have-long-term-memory/) | Lernbarer neuronaler Langzeitspeicher, überraschungsorientiertes Update. | Nicht jede Erfahrung schreiben; Überraschung ist kein Wahrheits- oder Nützlichkeitsnachweis. |
| [SEAL, NeurIPS 2025](https://proceedings.nips.cc/paper_files/paper/2025/hash/6b41e04c41726e2a60e456d0a2b961ab-Abstract-Conference.html), [Projekt](https://jyopari.github.io/posts/seal) | Modell erzeugt selbst Finetuningdaten und Updateanweisungen; RL und SFT. | Autorisierte Lernaufträge und Datenkuration, neue Kandidaten getrennt von Produktion. Nicht gradientenfrei. |
| [On-Policy Distillation / GKD, ICLR 2024](https://deepmind.google/research/publications/48050/) | Schüler lernt auf eigenen Trajektorien mit Lehrerfeedback. | Assimilation und Konsolidierung auf eigenen tatsächlichen Fehlern statt nur vorgefertigten Lehrbeispielen. |
| [Gradient Episodic Memory, 2017](https://ai.meta.com/research/publications/gradient-episodic-memory-for-continual-learning/) | Replaybedingte Retentionsbedingungen und Transfermetriken. | Separate alte Kompetenzen schützen; Gradient-Mechanismus nur relevant, wenn Training genutzt wird. |
| [Loss of plasticity, Nature 2024](https://www.nature.com/articles/s41586-024-07711-7) | Fortlaufendes Lernen kann Fähigkeit zum Lernen verlieren; wenig genutzte Einheiten gezielt erneuern. | Zusätzlich Forgetting auch Plasticity messen. Erneuerung als neuer Kandidat, nie Löschung seltener Kompetenz. |
| [Spectral Collapse, ICML 2026](https://proceedings.mlr.press/v306/prakash26b.html) | Verlust von Plastizität und spektrale Degeneration. | Effektiven Rang, Aktivierungsdiversität und Lernfortschritt diagnostisch messen. |
| [Bayesian continual learning, Nature Communications 2025](https://www.nature.com/articles/s41467-025-64601-w) | Unsicherheitsabhängige Parameterupdates, Stabilität/Plastizität. | Option für lokale Updategates, zunächst an kleinen Köpfen. |
| [LongMemEval](https://arxiv.org/abs/2410.10813) | Abruf, temporales Denken, Updates, Abstention über lange Interaktion. | Ledger-Testmatrix: Revision, Widerspruch, Zeit, Quellen und fehlende Evidenz. |
| [MemoryAgentBench](https://arxiv.org/abs/2507.05257) | Abruf, Test-time-Lernen, weiträumiges Verständnis, selektives Vergessen. | Nicht bloß Recall-Accuracy bewerten. |
| [Latent Context Compilation, 2026](https://arxiv.org/abs/2602.21221) | Kontext in kompakte tragbare Buffer-Tokens kompilieren. | Abgeleitete, invalidierbare Kompression statt Kanonisierung verlustbehafteter Zustände. |
| [Continual Learning Bench, Juni 2026](https://arxiv.org/abs/2606.05661) | Zustandsbehaftete Aufgabenfolgen mit lernbarer latenter Struktur in sechs Domänen. | Test echter Verbesserung durch Erfahrung; für lokale kleine Modelle passende Subaufgaben statt Frontier-Scorevergleich. |
| [Towards Lifelong Learning of LLMs, ACM CSUR 2025](https://doi.org/10.1145/3716629) | Übersicht interne und externe Wissensintegration. | Hilft, externe Fakten, gelernte Gewichte und episodische Evidenz nicht zu verwechseln. |

### Vorgeschlagener Konsolidierungsvertrag

1. Neue, belegte Information in Ledger schreiben (Quelle, Version, Status, Elternbelege). Bei Widerspruch getrennte Hypothesen und unabhängige Prüfung.
2. Lernbedarf aus verifizierten Fehlern, nicht bloß Überraschung ableiten.
3. Bei wiederholter Verwendung Kandidat aus Fakten, Methoden und eigenen Fehlversuchen konstruieren. Lehrer temporär, offline nutzbarer Kandidat.
4. Getrennte Praxis-, Kalibrations-, Selektions- und Holdout-Datensätze. Baselines: unverändert, Ledger-only, Retrieval+kleiner Adapter, Gewichtsprogramm, optional on-policy Destillation.
5. Teste neue Kompetenz ohne Lehrer und getrennt ohne Abruf der neu gelernten Fakten, um Parameterlernen von Memory-Retrieval zu unterscheiden. Neue Fakten/Verfahren und Retention alter seltener Fähigkeiten gesondert bewerten.
6. Akzeptanz als additive Version; Parent bleibt erhalten. Separater Selektionsprozess. Archivierung reversibel, keine physische Löschung.

## 6. Evolution, Exploration und wissenschaftliche Selbstverbesserung

| Quelle | Ansatz | Übertragung / Grenze |
|---|---|---|
| [MAP-Elites, 2015](https://arxiv.org/abs/1504.04909) | Archiv leistungsfähiger, qualitativ unterschiedlicher Lösungen. | Evidenzarchiv nach Verhaltens-/Kostenprofil statt globaler Fitnessliste; keine Zwangszuordnung durch Router. |
| [Evolutionary optimization of model merging recipes, Nature MI 2025](https://www.nature.com/articles/s42256-024-00975-8) | Evolution von Merge-Rezepten in Parameter- und Schichtfolgenräumen. | Spätere gezielte Rekombination kompatibler Eltern; unabhängige Retention. |
| [Git Re-Basin](https://arxiv.org/abs/2209.04836) | Permutationsausrichtung vor Merge. | Gleiche Formen bedeuten nicht gleiche Funktion; vor Gewichtsaddition Alignment prüfen. |
| [TIES-Merging](https://arxiv.org/abs/2306.01708) | Auflösen konfligierender Task-Deltas. | Vergleichsarm bei gemeinsamem Backbone, keine generelle heterogene Verschmelzung. |
| [AlphaEvolve](https://arxiv.org/abs/2506.13131), [Code](https://github.com/google-deepmind/alphaevolve) | Evaluatorgestützte Evolution von Programmen. | Ideen für Gewichtsprogramme, Evaluatoren, Experimente; getrennte Suche/Prüfung. |
| [Voyager, TMLR 2024](https://ut-austin-rpl.github.io/publications/2024/03/14/wang-tmlr24-voyager/) | Curriculum und wiederverwendbare ausführbare Skills. | Neugier als Fähigkeitserwerb mit beobachtbarer Rückmeldung; Codebibliothek ist nicht automatisch neuronales Lernen. |
| [AI Scientist-v2](https://github.com/SakanaAI/AI-Scientist-v2) | Hypothesen, Experimentbaum, Auswertung. | Inspiration für Research-Lifecycle, fremden generierten Code nur isoliert ausführen. |
| [The Agentic Scientist, Oktober 2026](https://pub.sakana.ai/agentic-scientist/) | Expliziter Forschungszyklus mit Experimentkontrollen und menschlicher Prüfung. | Forschungsziel: auch negative Ergebnisse, Baselines, Quellen, Verifikationsprotokolle dauerhaft speichern. |
| [Dynamic Agent Skills Survey](https://arxiv.org/abs/2607.10113) | Taxonomie von persistenten und evolutionären Skill-Artefakten. | Artefakt-Lebenszyklus als Referenz, kein Beweis des neuronalen VibeWeights-Zielsystems. |

Vorgeschlagene Explorationswege: unveränderte vollständige Kopie (Kontrolle), vollständige zufällige Gewichtsvariation (bestehende Nutzerentscheidung), gezielte Gewichtsprogramme, Rekombination nach Alignment, Destillation tatsächlich kooperierender Gruppe. Nicht alle gleichzeitig ausführen. Neuheit allein ist kein Nutzen. Verifizierte Lernfortschritte pro Kostenbudget, offene Kompetenzlücken und Informationsgewinn als getrennte Hypothesen für Curiosity. Selten nützliche Fähigkeiten schützen. Keine Erweiterung aufgrund eines einzelnen Scores.

## 7. Q8, Kernel, Windows/Strix Halo und Ressourcen

### Aktuelle reale Projektergebnisse

Dev127 exact-head `3504970dff95fde6615e9ffac6acf7543e22a0ce`: [Realtest 46966121390](https://github.com/Griggelor/VibeWeights/actions/runs/46966121390), Job 143767423986, und [CPU-Matrix 46966121166](https://github.com/Griggelor/VibeWeights/actions/runs/46966121166) erfolgreich; noch nicht integriert beim letzten Abruf. 42 echte Token-basierte Vergleichsfälle, sechs einzigartige Blöcke, originalfreier exakter Reload, falsche Identität und Tamper abgelehnt.

| Blockbereich | FP32 bytes | Q8 bytes | Median relative RMS | Max relative RMS | Median Q8/FP32 CPU-Laufzeit |
|---|---:|---:|---:|---:|---:|
| [0,1) | 62.923.776 | 16.720.896 | 0,8172 % | 0,8620 % | 2,1183x |
| [0,3) | 188.771.328 | 50.162.688 | 0,3947 % | 0,4226 % | 2,1411x |
| [8,11) | 188.771.328 | 50.162.688 | 0,01553 % | 0,02283 % | 2,1853x |

73,4267% weniger Gewichtsbytes. Für sechs direkt mit dev123 vergleichbare Fälle in Block0: Q8 0,7565–0,8412%, Q4 12,895–14,882% relativer Hidden-RMS-Fehler. Q4-Block 8.856.576 bytes. Rund 17-fach geringerer Medianfehler auf diesen sechs Fällen, nicht 17-fach bessere Kompetenz. Für den späten Span wird die unveränderte FP32-Präfixausgabe eingespeist; kein Vollmodellvergleich oder kumulativer Fehlerbeweis. Q8-Referenz ist noch etwa doppelt so langsam wie FP32 auf CPU. Weder physische UMA-Ersparnis noch Kompetenzretention oder GPU-Latenz gemessen. Keine automatische Quantisierung der Embeddings, Zustände, Normen oder LoopedWSP-FP64-Gewichte.

Dev125 Q4 Sensitivitäts-Realtest 46964624773 erfolgreich; CPU-Matrix 46964624841 ein Windows-3.12-Fehler, drei erfolgreich. Q4 wird gemäß Nutzerentscheidung nicht weiter optimiert. Dev126 numerische Anwendung: Realtest 46964899750, erweiterte Suite 46964899560, CPU-Matrix 46964899601 erfolgreich; noch nicht integriert. Die Anwendung gibt das nicht verifizierte gemischte Ergebnis korrekt nicht frei. Kein neuer stabiler Kompetenznachweis.

| Quelle/Projekt | Nutzen | Grenze |
|---|---|---|
| [LLM.int8(), 2022](https://arxiv.org/abs/2208.07339) | Ausreißerbehandlung und gemischte Präzision bei INT8-Matmul. | Andere Quantisierung als eigene group64 Q8, Resultate nicht direkt übernehmen. |
| [TorchAO Quantization](https://docs.pytorch.org/ao/stable/api_reference/api_ref_quantization.html), [Inference](https://docs.pytorch.org/ao/stable/workflows/inference.html) | Referenz für explizite Tensorformate, Weight-only und Kerneltrennung. | Int8WeightOnlyConfig nutzt per-channel; Geräte-/Kernelunterstützung und Zahlenvertrag prüfen. |
| [llama.cpp/GGML](https://github.com/ggml-org/llama.cpp) | Quantisierte GPU- und CPU-Matrixoperationen. | Ganzer LLM-Server passt nicht als generischer Expertenkernel. Q8_0 hat anderen Formatvertrag; isolierte Operatorschnittstelle prüfen. |
| [AMD Quark auf Strix Halo, 2026](https://rocm.blogs.amd.com/artificial-intelligence/quark-strix-halo/README.html) | Lokale Quantisierung und Backend-Export, praktischer Plattformbezug. | Bericht betrifft ausgewählte W4A16-Pfade; kein Nachweis für unser W8A32 oder GDN. |
| [AMD Ryzen PyTorch Windows](https://rocm.docs.amd.com/projects/radeon-ryzen/en/latest/docs/install/installryz/windows/install-pytorch.html) und [Limitationen](https://rocm.docs.amd.com/projects/radeon-ryzen/en/latest/docs/limitations/limitationsryz.html) | Offizielle Beispiele für gfx1151 und PyTorch 2.9.1/ROCm 7.2.1; Windows-Unterstützung beschränkt. | Nicht ungeprüft vom Linux-CI-Pin 2.10.0 auf unterstützten Windows-Stack schließen. GPU-Training laut dokumentierter Version nicht unterstützt. Aktuelle lokale Version testen. |
| [DXGI Video Memory Info](https://microsoft.github.io/DirectX-Specs/d3d/ResourceHeaps.html) | OS-seitige Prozessbudgets und CurrentUsage pro Speichersegment. | UMA: keine einfache Summe aus CPU-RSS und GPU-Nutzung; richtige Adapter-/Node-Zuordnung und Zeitpunkte. Kein exakter physischer Peak durch einzelne Samples. |

Vorgeschlagene Abnahme: vorhandene dev124-Suite auf tatsächlichem Windows/Strix Halo mit gepinntem zulässigem Stack und keinen Fallbacks ausführen. Gewichtsspeicher, Allocator-Peak, OS-Prozess-RSS, DXGI-Budget/Usage und Latenz getrennt. Q8 als physische Repräsentation eigener, unveränderlicher Materialversionen in Ressourcenplanung integrieren. Gemeinsame Blockinstanz nur einmal zählen; Quantisierungsmetadaten, Embedding, temporäre Dekompression, Ausgabe und Zustand getrennt. Zunächst vergleichbarer FP32/Q8 Operatorbenchmark bei typischen Formen/Sequenzlängen; dann erst Backend-optimierter Q8-Kernel. Keine unnötige Komplettdequantisierung residenter Blöcke.

## 8. Priorisierte Entwicklungsfolge (Vorschlag, keine neue verbindliche Roadmap)

| Paket | Hypothese und Resultat | Gate |
|---|---|---|
| P3a | dev126 und dev127 verifizierte Kandidaten integrieren, dev125 Fehler sauber klassifizieren und Q4 pausieren. Q8 Ressourcenplanung und Reload. | Vorhandene Tests grün, Materialidentität unverändert, echte Q8 Retentionsprobe, keine Produktionsersetzung. |
| P3b | Native Anwendung nach Neustart rekonstruieren, positive und negative verifizierte Freigabe prüfen, Zielgerät messen. | Windows GPU ohne Fallback, vollständige Suite, Journal-/Receipt-Replay, keine Verletzung Ressourcengrenzen. |
| R1 | Gemeinsame neue formale Aufgabenfamilie mit CLRS-inspirierter Protokollierung. | Reproduzierbare unabhängige Orakel, Kontrollen, neue Seeds und Aufgabenlängen. |
| R2 | Latent Bridge 0: relative Anker + kleiner Übersetzer gegen bisherige Readout-Kontrollen. | Ungesehene semantische/kausale Funktion und verbesserte Kooperation, nicht nur Vektorähnlichkeit. |
| R3 | Gewichtsprogramm-Expert-Factory: eingeschränkter Compiler, gezieltes installiertes Können. | Lehrerfreie neue Aufgabe plus Retention; Artefakt und Rezept reproduzierbar; Original erhalten. |
| R4 | Typisierter rekurrenter Workspace mit lokalem Fortschritt und Abstention. | Vorteil gegenüber festem Tiefen-/Nachrichtenbudget; korrekte Zustände und Verifier; keine zentrale Route. |
| R5 | Konsolidierung und Curiosity aus nachgewiesenen Fehlern/Bedarf. | Mehrere aufeinanderfolgende unabhängige Aufgaben; Lehrer ausgeschaltet, alte Kompetenzen erhalten, Kosten und Negativergebnisse dokumentiert. |

### Mindestmetriken je Experiment

Neue Kompetenz ohne Lehrer; alte Kompetenz pro Familie und seltene Abhängigkeiten; Forward-/Backward-Transfer; Coverage/Abstention und Fehler bei akzeptierten Antworten; kausale Einzel- und Gruppenbeiträge; Lernfortschritt je Erfahrung; Parameter-/Pufferbytes; tatsächliche Zielgerätlatenz; Reproduzierbarkeit von Zustand, Artefakt und Ergebnis. Training, Kalibration, Auswahl und finalen Holdout getrennt. Budget und Kriterien vor Datenauswertung festlegen. Mindestens unveränderte und gleich große/gleich aufwendige Kontrollen, mehrere Seeds oder unabhängige Historien. Auch fehlgeschlagene Versuche und Konfidenzintervalle berichten. Keine Behauptung allgemeiner Intelligenz oder stabiler selbsttätiger Verbesserung ohne entsprechenden langfristigen Test.

## Entscheidungen und offene Punkte

Dieses Dossier schlägt Experimente vor, ohne Code, Roadmap oder Architektur des Repositories zu verändern. Q8-Priorität ist bestehende Nutzerentscheidung. Vorgeschlagene Ankerbrücke, Gewichtsprogramm-Artefakte, Rekurrenz- und Konsolidierungsversuche sind neue Empfehlungen, keine implizit beschlossenen Umbauten. Neuere Paper sind zum Teil Preprints oder Projektblogs. Nicht alle Volltexte oder Repositories wurden vollständig technisch auditiert; Code, Lizenzen, Modellpins und tatsächliche Hardwarekompatibilität vor Übernahme separat prüfen. Langfristige CI-Leseberechtigung für unveröffentlichte Referenz bleibt offen. Tatsächliche GPU-/UMA-Abnahme und dauerhafter Kompetenzzuwachs sind nicht nachgewiesen.
