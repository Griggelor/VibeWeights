# Vollmutation und Aufnahme eines Nachkommen

Ausgangsstand [908bdff1](https://github.com/Griggelor/VibeWeights/commit/908bdff142681eb9387fd2f1f184a0cd1a3c307d) · [Einordnung und Prüfungen](PT06M_MECHANISMS.md)

## Tatsächlicher Pfad und Aktivierung

[`advance_generation`](../src/vibeweights/generation_cycle.py) arbeitet mit `SocialPopulation`, nicht mit der separaten numerischen [`Population`](../src/vibeweights/population.py). Der Zufallspfad ist standardmäßig aus: `random_exploration=True` und freie Kapazität bei `max_births > 0` aktivieren ihn. Standard ist `random_mode="full"`, `random_rate=.05`. `random_rate=0.` erzeugt eine Klonkontrolle. `random_mode="adapter"` wählt einen anderen, hier nicht untersuchten Pfad. Die Kapazität beträgt höchstens drei Geburten und insgesamt 32 Cores. Daneben existieren erfahrungsgebundene lokale Anfragen über [`plan_generation` und `stage_request`](../src/vibeweights/local_reproduction.py).

[`choose_full_parent` und `stage_full_expert`](../src/vibeweights/full_expert_mutation.py) wählen aus sortierten, nicht archivierten CPU-Blindfragmenten per gesetztem Seed neutral einen Elternkern. Q8-experimentelle Kerne sind ausgeschlossen. Die Ausgangspopulation und ihr Erfahrungsschwanz werden geprüft. Die Operation erzeugt in einem eigenen Materialverzeichnis eine Kopie des Embeddings, aller im Plan verwendeten nativen Blöcke und des Adapters einschließlich Bias. `mutate_tensor` erzeugt pro Tensor eine eigene deterministische Gaußstörung mit relativer RMS-Größe 0,05. Bei Nulltensoren gilt eine ausdrücklich abgeleitete Ersatzskala. `rate=0` kopiert ohne Störung. Das ist keine topologische Mutation und umfasst keine externen sozialen Köpfe.

Der Generationslauf rekonstruiert den Kandidaten als `FullExpertCore` und ergänzt ihn additiv mit `pop.extend`. Dabei werden ursprüngliche Identitäten und existierende Kopfzeilen geprüft. Anschließend laufen vorgegebene Übungsepisoden. [`evaluate_selection`](../src/vibeweights/social_selection.py) erstellt für neue Mitglieder unabhängige gepaarte Berichte mit `dependencies_clear=False`. Mit `residency_applied=False` bleiben Entscheidungen über Auslese, Archivierung und Löschung offen. Die getrennte numerische `Population.select` verlangt explizite, vom Host attestierte Evidenz. Diese Schnittstelle ist nicht der hier getestete SocialPopulation-Pfad.

## Test, Ausführung und Grenzen

Der Test erstellt lokal ein kleines synthetisches Qwen3-Modell. Nach einer realen Episode erstellt er mit demselben Elternteil und Seed einen 0%-Klon und einen 5%-Mutanten über `stage_full_expert`. Er prüft identische Metrikschlüssel, Nulländerung beim Klon und 5%-RMS je Tensor beim Mutanten. Klonfeatures bleiben exakt gleich, Mutantenfeatures ändern sich. Außerdem kontrolliert er getrennten Embeddingspeicher, unveränderte Elternadapter und -features sowie die additive Aufnahme des Mutanten bei erhaltenen Elternidentitäten und sozialen Köpfen. Die kontrollierte Intervention ist also die Mutationsrate. Ein veränderter Featurevektor belegt hier weder eine bessere Antwort noch einen Leistungsgewinn.

Im vollständigen Checkout dieses Zweigs mit installierten Projektabhängigkeiten einschließlich CPU-PyTorch, Transformers, Safetensors und pytest ausführen.

```bash
python -m pytest -q experiments/fragment_tests/test_pt06m_mutation.py
```

Der [Interventionstest](../experiments/fragment_tests/test_pt06m_mutation.py) prüft weder den gesamten `advance_generation`-Scheduler noch dessen spätere Selektionsberichte, Persistenz über Neustart, reale Modellgewichte, GPU-Ausführung oder statistische/generaliserbare Leistungsänderungen. Die bereits vorhandene [Native-Integration](../experiments/fragment_tests/test_full_expert_mutation.py) untersucht zusätzlich vollständige Blockisolation, Wiederladen, Manipulationsschutz und weitere Generationen.

Der Test soll mehrere mögliche Fehler sichtbar machen, darunter ein unwirksamer Mutationsoperator, ein veränderter Klon, fehlender Tensor in einer der beiden Metrikmengen, Mutation des Elternadapters oder der Elternfeatures, geteiltes Embedding, fehlende additive Aufnahme und unerwartete Änderungen bestehender Köpfe. Nicht jeder denkbare Speicher-Alias oder spätere Schaden am Elternkern ist damit ausgeschlossen. Identische Metrikmengen belegen allein nicht, dass beide Mengen architekturweit vollständig sind.
