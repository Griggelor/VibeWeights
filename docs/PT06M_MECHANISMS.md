# Wie entwickelt sich VibeWeights beim Sprachunterricht?

20. Dezember 2026 · [Versuchsplan](PT06V_PLAN.md) · [Sprachmessungen](PT06V_RESULTS.md) · [Roadmap](ACTIVE_ROADMAP.md)

**Der Einstiegspunkt entscheidet.** Der lokale Unterricht in PT06L, G und V läuft ohne `SocialPopulation`, PyTorch und große Sprachmodelle. Die soziale Laufzeit kann Gewichte dafür lernen, wer teilnimmt, wen ein Experte einlädt und welchen Vorschlag er berücksichtigt. Neue Kerne entstehen in einem eigenen Generationslauf. Im Forschungsversuch PT06M lassen sich Sprachunterricht und sozial gelernte Beteiligung erstmals für die hier getesteten PT06-Fragen zusammen untersuchen. Es gibt keine automatische Verbindung zum Nutzerprofil.

| Vorgang | Dauerhafte Änderung | Wann er greift |
|---|---|---|
| Bestätigte Tatsache | Lineares Assoziationsgewicht in einer Bank | [Expert.revise](../src/vibeweights/lesson_weights.py) korrigiert die betroffene Adresse mit einem der 64 orthogonalen Codes. Ein Widerruf entfernt sie und verdichtet die Belegung. |
| Auswahl eines Wegs aus zwei Fakten | Je Welt und Bereich neu berechnete Projektion mit sechs Zeilen | [Links](../src/vibeweights/link_weights.py) prüft anhand bestätigter Beispiele vier vorgegebene Wege. Eine eindeutige Übereinstimmung bei vollständiger Evidenz ermöglicht eine Antwort. |
| Formulierung, alternative Form, zwei Beobachtungen | Nach Ja ein oder zwei sprachliche Formen im lokalen Profil | [PT06G](../src/vibeweights/context06l.py) und [PT06V](../src/vibeweights/variants06v.py) vergleichen Beobachtungen mit den Fakten. Die Rollen und feste Wörter werden als Strukturen gespeichert. Das Vorwissen wird dabei gelesen. |
| Neue Kombination | Keine neue dauerhafte Beobachtung | [Induktion](../src/vibeweights/induction06l.py) erzeugt passende Veränderungen aus drei bestätigten Konstruktionen. Entzug einer nötigen Stütze kann die Ableitung entfernen. Das ist symbolische Kombination, keine Mutation eines Netzes. |
| Eigenaktivierung und gerichtete Einladung | Lokale lineare Gewichte und Journalrevisionen | [Köpfe](PT06M_HEADS.md) erhalten je nach Betriebsart Rückmeldung über den Beitrag. `learn=False` friert neue Schritte ein. Ein bereits gelernter Kopf kann weiter aktiv sein. |
| Aufnahme eines fremden Textes | Separater Empfangskopf | [Soziallernen](PT06M_SOCIAL.md) untersucht die Wirkung mit und ohne Partnerbeitrag. Bei verifiziertem Nutzen oder Schaden kann sich das künftige Verhalten ändern. |
| Mutation und Generation | Neues unabhängiges Material und ggf. erweitertes Experiment | [Mutation](PT06M_MUTATION.md) benötigt eine gesonderte Ausführung mit Eltern, Budget und Einstellungen. Eine Geburt belegt keine Verbesserung. |

Die kleinen Aktivierungs- und Empfangsköpfe sind von den Attention-Köpfen eines Transformers zu unterscheiden. Auch das [lineare PT06L-Vergleichsmodell](PT06L_WEIGHTS.md) steuert den Dialog nicht. Die getesteten Abläufe aktualisieren weder Phi noch dessen Attention-Gewichte.

## Gemeinsamer Versuch mit echter sozialer Laufzeit

[ClassroomPeer](../src/vibeweights/peer06m.py) bindet ein bestätigtes PT06V-Profil schreibgeschützt als experimentellen Textteilnehmer ein. Beide Teilnehmer nutzen denselben Code. Das erste Profil hat aus zwei Situationen die Frage nach einem Zeichen in zwei Wortstellungen gelernt. Das zweite Profil kennt die neuen Paketdaten. Im Experiment kennen die beiden Profile weder den jeweils anderen Lernstand noch die erwartete Antwort der Bewertung. Wenn das erste Profil die Frage versteht, aber den Wert nicht kennt, kann es die Frage in der gemeinsamen deutschen Grundform stellen. Der andere Experte prüft die Anfrage und liest die eigenen Gewichte. Alle Profile und Fragen in diesem Versuch sind synthetisch und für den gemeinsamen Versuch bestimmt.

Die Übersetzung in zehn vereinbarte Grundformen ist programmiert. Die Erkennung des neuen Wortlauts und die Fakten werden vorher unterrichtet. Der Austausch nutzt [SocialPopulation.run](../src/vibeweights/social_learning.py) und den [Textpfad](../src/vibeweights/social_native_text.py). Beide erhalten denselben konstanten Einheitsimpuls. Es gibt keine vorgegebene Teilnehmerliste für die Schlussprüfung. Die Textschnittstelle zählt bei diesem deterministischen Teilnehmer UTF-8-Bytes. Der Prüfer erhält nur die erzeugten Texte und akzeptiert genau eine passende Antwort neben Rückfragen oder Enthaltungen. In keinem Lauf darf eine ungeprüfte Ausgabe automatisch an Nutzer gehen. Auch bei erfolgreicher Verifikation bleibt `released=None`.

| Schritt | Aussage des [Interventionstests](../tests/test_pt06m_bridge.py) |
|---|---|
| Erste Übung | Beide werden zur Erkundung hinzugezogen. Der Sprachkundige kann die erste Frage selbst beantworten. |
| Zwei kooperative Übungen | Nur zusammen ist die Antwort möglich. Für jeden Empfänger werden die Varianten mit und ohne fremden Beitrag vor der Bewertung berechnet. Jede vollständige Zweiergruppe benötigt sechs Textaufrufe. |
| Journal wieder öffnen | In der lernenden Sitzung muss der erste Kopf allein die Schwelle von 0,35 überschreiten und den zweiten über eine gerichtete Einladung holen. Beide neuen Fragen müssen ohne weitere Lernschritte gelingen. |
| Ursachen isolieren | Einladung sperren, Austausch ausschalten, einen Teilnehmer entziehen oder mit eingefrorener Lerngeschichte testen. Dann muss die Lösung jeweils ausfallen. Bei erzwungener Teilnahme muss auch die eingefrorene Kontrolle antworten können. |
| Kompetenz prüfen | Ohne gelernte Formen oder ohne Fakten darf selbst Zwangsteilnahme keine Antwort erzeugen. Die ursprünglichen Profile müssen bytegleich bleiben. |

Die **Einladung** kann hier für den Erfolg notwendig sein. Der **Empfangskopf** akzeptiert bereits bei einem Startwert von null. Seine positive Aktualisierung ist dadurch allein noch kein Nachweis eines notwendigen Beitrags. Deshalb enthält [der separate Versuch](../tests/test_pt06m_social.py) auch eine schädliche Nachricht. Ein erlernter Verzicht auf den Empfang muss im Vergleich zur eingefrorenen Kontrolle die Antwort retten. Die Mutation wird im Sprachversuch überhaupt nicht aufgerufen.

## Reproduktion und Grenzen

Mit den Testabhängigkeiten im vollständigen Checkout ausführen. Für die drei Fragmenttests ist zusätzlich die im Projekt vorgesehene Option `.[fragments]` nötig. Der [gezielte Workflow](../.github/workflows/pt06m.yml) verwendet kleine lokal initialisierte Gewichte im Offline-Modus. Er prüft zusätzlich zur Vollmutation die vorhandene [zweistufige Generation mit Adaptermutation](../experiments/fragment_tests/test_generation_cycle.py). Der GitHub-Entwurf dieses Zweigs enthält die tatsächlichen Lauf- und Messnachweise einschließlich etwaiger Fehler.

```sh
python -m pytest -v -s tests/test_pt06m_heads.py tests/test_pt06m_social.py tests/test_pt06m_bridge.py
python -m pytest -v -s experiments/fragment_tests/test_pt06m_mutation.py experiments/fragment_tests/test_full_expert_mutation.py experiments/fragment_tests/test_generation_cycle.py
```

Der konstante Impuls misst das Erlernen einer Zusammenarbeit im selben Aufgabenbereich. Er prüft keine automatische Wahl zwischen Themen. Der Prüfer liefert verlässliches externes Feedback für künstliche Aufgaben. Die Partner schreiben ein gemeinsames lokales Journal mit Texten. Der Versuchsaufbau bietet weder Berechtigungsprüfung für fremde Profile noch eine semantische Absicherung gegen bösartige Partner. Er ist ausschließlich für diesen geschlossenen Experimentkontext bestimmt. Kein Nutzerprofil, keine autonome produktive Übernahme, keine Aussage über alle historischen Lernverfahren, externe Sprachmodelle oder GPU-Betrieb.

Vier frühere Workflows verwendeten `runner.temp` in der Umgebung des gesamten Jobs. Am Ausgangsstand gab es vier Fehlermeldungen ohne Jobs. Die Festlegung von `HF_HOME` erfolgt jetzt in einem eigenen Schritt über `RUNNER_TEMP` und `GITHUB_ENV`. Die bisherigen Bedingungen für Zweige und Modelle bleiben gleich. Ein übersprungener Lauf belegt keine Modellfunktion.
