# Integrierter Forschungsstand · 19.12.2026

Ausgangspunkt ist #889. Die beiden Forschungszweige #893 und #898 haben dieselbe gemeinsame Basis und disjunkte Änderungen. Auf einem separaten Zweig wurden die 14 neuen Dateien von #893 mit den 35 Änderungen von #898 kombiniert. Die Dateidifferenzen des gemeinsamen Commits da641fc74df309356ef8a03fb0c9e97a04847341 wurden gegen beide Eltern einzeln abgeglichen. Dieser Stand enthält die Labore 03 bis 05, den deutschen Dialog, Journal- und Regeltests sowie die arithmetische Kontrolle. Keine Übernahme nach main.

Die neuen Tests prüfen die Übereinstimmung der Auswertung für Lab 03 und 05, die Identität der ursprünglichen arithmetischen Kontrollfrage sowie die Ablehnung eines Berichts mit geänderten Bytes. Das Skript scripts/audit_lab04.py prüft die heruntergeladenen ZIPs aus #890 und #893 bis #898. Keine Modellgewichte erforderlich. Bei den ursprünglichen Dateinamen der Artefakte bleiben.

```sh
python scripts/audit_lab04.py VERZEICHNIS
python scripts/audit_lab04.py VERZEICHNIS velocity journal episode scope
python -m pytest -q tests/test_lab_integration_04_05.py
```

Der Prüfer validiert die gespeicherten Cold-Berichte. Für neue Inferenz die einzelnen Workflows auf den dokumentierten Versuchsköpfen verwenden. Die synthetische Wiedergabe zweier Welten im selben Prompt dient nur dem Test und ist keine Änderung des regulären Datenzugriffs.
