# PT01 · Isolierter Nachkomme des eingefrorenen Phi

Nur bei bestandener Ausgangsmessung in beiden Familien. Der Controller verifiziert die Cold-Berichte und das Manifest des versionierten Datensatzes. Die Entwicklungsantworten von #900 sind der unveränderte Bezug. Ohne Regel höchstens ein Treffer je Familie, alle fünf Kontrollen richtig. Beim exakten Abruf mindestens drei richtige Zuordnungen, zwei zusätzliche Treffer, kein Verlust und alle fünf Kontrollen. Die beiden unselektierten Reihenfolgen sind Vergleichsarme.

## Ein festes Verfahren

Die bestehende Implementierung native_aligned_offspring mit ihrem numerischen Vorabtest prüft die tatsächliche Kreuzentropie und die Gradienten. Vier aktivierungsbezogene Richtungen der letzten MLP-Ausgangsprojektion, 16 Adam-Schritte bei 0,02 und relativer Obergrenze 0,03. Seed 524 für die numerische Probe. Vollständiges Vokabular inklusive EOS. Nur acht synthetische Übungsbeispiele, kein Üben mit Kontrollfällen. Bei Ablehnung der numerischen Prüfung keine Umgehung. Im Erfolgsfall muss genau ein Tensor im Nachkommen verändert sein. Die Referenz wird zurückgesetzt und anhand des vollständigen Modellhashes geprüft. Im Artefakt wird nur die geprüfte Differenz der Projektion aufbewahrt.

## Beurteilung

Frischer Prozess pro Variante. Die beiden Modelle sehen dieselben Fragen ohne Journal und Lehrer. Die Inferenz liest nur die Fragen und Kontrollfragen des jeweiligen Abschnitts. Ein weiterer Prozess muss den geänderten Zustand und alle Ausgaben identisch reproduzieren. Die frühere Referenz muss in der Entwicklungsstufe einschließlich Tokens unverändert sein. Pro Familie mindestens drei Treffer von vier, mindestens zwei neue Treffer ohne Verlust und fünf von fünf Kontrollen. Fehlschläge bleiben im Nenner. Bei einem Fehler keine nächste Stufe. Die Reihenfolge ist Entwicklung, einmalige Kalibrierung, dann erst Abschlusstest. Weder Wahl eines Zwischenstands noch automatische Zulassung. Ein nachträgliches Wiederholen der Entwicklung gilt nicht als unabhängige Bestätigung.

## Gemessene Basis und Plattformkorrektur

[Ausgangslauf](https://github.com/Griggelor/VibeWeights/actions/runs/50531980712) in #900, beide Cold-Berichte exakt. Für jede Familie ergeben sich 0/4 und 5/5 ohne Regel sowie 4/4 und 5/5 mit der passenden Regel. Die Reihenfolge beider Regeln beeinflusst die Anwendungen bei Schals mit 2/4 bzw. 4/4 und bei Lampen mit 3/4 bzw. 2/4. Beide unselektierten Varianten verfehlen die Fremdwelt in beiden Familien. Auswahl ausschließlich aus der bezeichneten Welt ist hier ein messbarer Vorteil.

Windows erzeugte im ursprünglichen Generator CRLF. Deshalb schlug test_blind_vs_scoped in den CPU-Matrizen #900 bis #902 unter Windows fehl. Der Generator schreibt nun auf allen Plattformen direkt die ursprünglichen UTF-8-Bytes mit LF. Der neue Test prüft alle 16 Dateien gegen die unveränderten Prüfsummen vom ersten Lauf. Die Linux-Artefakte und Eingaben der Inferenz bleiben unverändert.
