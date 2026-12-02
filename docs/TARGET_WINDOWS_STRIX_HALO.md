# Zielsystem: Windows 11 / AMD Strix Halo

**Latest pointer (02.12.2026): dev131 integrated; dev132 workspace candidate.** dev129–131 all exact-head workflows passed (2+2+3); dev128 combined main CPU PASS. dev131 extended CPU suite all8 PASS. dev132 Q8 explicit workspace cap candidate, extended8/8 PASS and functional retention regression PASS; remaining gates pending. No actual Windows HIP/UMA, total peak cap or production admission. See [current continuation](DEVELOPMENT_CONTINUATION_DEV132.md).

**Latest integration:** dev128/PR116 merged at 57cfdbf7d2d8ddecb44d33abbd6a8ac32849cbf6 after all14 exact-head workflows SUCCESS. Main combined CPU run46984758070 pending/in progress at handover. PR117 retargeted to main, dev129/130/131 remain candidates; their successful real tests do not replace pending complete CPU gates. Next verify merge regression and exact-head CI before further merges.

**Latest pointer (02.12.2026):** dev127 integrated; dev128–131 candidates extend mixed Q8 residency and two-process restart. Proposed dev131 extended suite on [PR119](https://github.com/Griggelor/VibeWeights/pull/119) adds explicit Windows HIP gfx1151 check; use only after integrated/verified. Actual hardware, DXGI and physical UMA still OPEN. [Continuation](DEVELOPMENT_CONTINUATION_DEV131.md).

Primäre Zielplattform laut Nutzer: Windows 11 auf AMD Strix Halo. Linux bleibt CPU-Referenz, nicht Abnahmeersatz. Konkrete RAM-/UMA-Konfiguration, Treiberversion, PyTorch-Build und GPU-Backend sind noch nicht erhoben. Keine Annahme eines bestimmten verfügbaren HIP-Builds oder einer bestimmten VRAM-Größe.

## Aktueller Stand (02.12.2026, dev124 integriert)

Die drei nativen Kernfamilien besitzen explizite Gerätepfade. Der gemeinsame CPU-Test mit vier echten Experten und einer persistenten Gewichtsbudgetgrenze ist erfolgreich; dev116 prüft zusätzlich die geplante native Arbeit vor der Ausführung; dev117 begrenzt benannte native Puffer, dev118 bündelt den vollständigen fünfstufigen CPU-Diagnoselauf (alle Stufen bestanden); siehe [Zielsystem-Suite](TARGET_DEVICE_SUITE.md); dev119/121 ergänzen geprüfte Koalitionspuffer und phasenbezogene Speichertelemetrie, dev120 sichert die Originalreferenz dauerhaft, dev122 zeigt erste isolierte Q4-Machbarkeit ohne Kompetenzfreigabe. dev123 bestätigt die exakte Wiederherstellung quantisierten Materials, bei 12,9–14,9% Hidden-RMS-Abweichung auf realen Tokens; dev124 vollständiger erweiterter CPU-Suite-Lauf erfolgreich. Tatsächliche Ziel-GPU-Ausführung und physische UMA-Belegung stehen aus. Siehe [native Geräteprüfung](NATIVE_DEVICE_PREFLIGHT.md), [gemischter Geräte-/Budgettest](MIXED_NATIVE_DEVICE_PROBE.md) und [Ressourcenbudget](NATIVE_RESOURCE_BUDGET.md). Die Tests messen verwaltete Tensorbytes und ggf. Backend-Allocator-Werte, nicht den gesamten physischen Speicher. Keine stillschweigende CPU-Rückfallstrategie.

## Stufe 1: reproduzierbare CPU-Basis

Windows-CI mit Python 3.12/3.13 bleibt verpflichtend, inklusive bytegenauer Artefaktreproduktion. CI 46141227674: Linux beide erfolgreich, Windows jeweils 241/242; einzig `test_head_reproduction` scheitert an CRLF im neu generierten Coalition-JSON. Git-Checkout erzwingt LF. Generatorfix `2a8d1753c555f5602233eea72097f914c434a15c` in dev18, auch in dev19 übernommen. Keine Änderung der Gewichte oder Vergleichsanforderung.

## Stufe 2: explizite Geräteprüfung auf dem Zielrechner

In der gewünschten Python-Umgebung aus dem Repository:

```powershell
python -m pip install -e ".[test]"
python -m pytest -q
python scripts/probe_population_device.py --require-windows --device cpu --output probe-cpu.json
python scripts/probe_population_device.py --require-windows --device cuda:0 --output probe-gpu.json
```

Der letzte Befehl setzt einen funktionierenden PyTorch-GPU-Build voraus. Bei HIP nutzt PyTorch ebenfalls die Schnittstelle `torch.cuda`; ein fehlendes Backend führt explizit zu FAIL, niemals zu CPU-Fallback. Das Skript meldet Gerätetyp, tatsächliches Tensordevice, Gerätebezeichnung, Torch-/HIP-/CUDA-Version, Allocator-Werte (soweit GPU) und Prüfschritte. Es nutzt einen temporären Katalog, verändert keine vorhandenen Experten und benötigt keinen Modell-Download. CI führt die CPU-Variante aus. Die GPU-Ausführung auf Strix Halo steht aus.

## Stufe 3: weitergehende Hardware-Abnahme

- Separat prüfen: Gewichtsresidenz und Archivierung bei wachsender Population, reale UMA-/Allocator-Grenzen, freie Systemressourcen und stabile Wiederaufnahme.
- Hostgetriebene synchrone Affine-Referenz ist noch keine parallele GPU-Kooperation. Keine Durchsatz- oder Latenzziele ohne Messungen.
- CPU-Basis bleibt erhalten. Keine Auswahl oder Installation eines alternativen Backends ohne kompatiblen, reproduzierbaren Testpfad. Weitere Backends und Training auf GPU bedürfen eines eigenen Implementierungs- und Abnahmeabschnitts.

Precision direction 02.12.2026: Q8 preferred for suitable native weight material; Q4 comparison retained, WSP FP64 unchanged, actual Q8 device and competence evidence pending.
