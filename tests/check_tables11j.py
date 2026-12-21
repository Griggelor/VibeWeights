"""Recompute every PT11J table from the per-start records."""
import json
from math import fsum
from check_tables11h import DOCS, table, joint, values, loss, comparison

LABELS = {"stable": "Stabil", "return": "Rückkehr", "xor": "Nichtlinear",
          "turn": "Wechsel", "noise": "Fehlantworten"}


def read(name):
    path = DOCS/"evidence/pt11"/(name+"11j.json")
    return json.loads(path.read_text(encoding="utf-8"))["groups"]


def mean(items):
    items = list(items)
    return fsum(items)/len(items)


def score_table(groups, modes):
    return table(["Lage", *modes], [[LABELS[s], *[joint(groups[s], m) for m in modes]]
                                   for s in LABELS if s in groups])


def contrasts(groups, pairs):
    return table(["Saldo (Siege)", *[a+" − "+b for a, b in pairs]],
                 [[LABELS[s], *[comparison(groups[s], a, b) for a, b in pairs]]
                  for s in LABELS if s in groups])


def tables():
    g, review, h, j = map(read, ("strategy", "review_strategy", "funding", "optional"))
    modes = ("adaptive", "short", "greedy", "narrow", "middle", "broad", "random", "full")
    yield score_table(g, modes)
    yield contrasts(g, [("adaptive", m) for m in modes[1:]])
    rows = []
    for s, label in LABELS.items():
        group = values(g[s], "adaptive")
        rows.append([label, *map(sum, zip(*(r["widths"] for r in group), strict=True)),
                     mean(r["now"] for r in group), mean(r["late"] for r in group),
                     loss(g[s], "adaptive")])
    yield table(["Lage", "2 × 12", "3 × 8", "6 × 4", "Sofort", "Später", "Abschluss"], rows)
    rows = []
    for s, label in LABELS.items():
        for m in ("adaptive", "greedy"):
            counts = list(map(sum, zip(*(r["returns"][m] for r in review[s]), strict=True)))
            rows.append([label+" · "+m, *counts[:3], counts[4], counts[3]])
    yield table(["Erneute Prüfung", "Angebote", "Gewählt", "Sofort besser",
                 "Später geprüft", "Später besser"], rows)
    rows = []
    for s, m in (("stable", "broad"), ("noise", "greedy"), ("return", "short"),
                 ("turn", "narrow"), ("turn", "full"), ("xor", "narrow"), ("xor", "greedy")):
        won, lost = map(sum, zip(*(r["flips"][m] for r in review[s]), strict=True))
        rows.append([LABELS[s]+" · "+m, won, lost, won-lost])
    yield table(["Adaptive gegen", "Gewonnen", "Verloren", "Saldo"], rows)
    names = ("once", "twice", "narrow", "wide", "fresh", "chain")
    yield table(["Nur dieser Weg", *names], [
        [label, *[sum(r["standalone"][k][2] for r in review[s]) for k in names]]
        for s, label in LABELS.items()])
    rows = []
    all_rows = [r for group in review.values() for r in group]
    for k in names:
        rows.append([k, *[round(mean(r["work"][k][i] for r in all_rows)) for i in range(4)],
                     *[mean(r["utilities"][k][i] for r in all_rows) for i in range(2)]])
    yield table(["Weg", "Übungen", "Radialterme", "Neu", "Archiv", "Δ jetzt", "Δ später"], rows)
    yield score_table(h, ("adaptive", "fixed", "random", "flex", "repeat", "grow", "base", "always"))
    yield contrasts(h, [("adaptive", "fixed"), ("adaptive", "random"), ("flex", "repeat"),
                        ("flex", "grow"), ("flex", "base"), ("always", "flex")])
    rows = []
    for s, label in LABELS.items():
        if s not in h:
            continue
        for m in ("adaptive", "flex", "always"):
            data = values(h[s], m)
            rows.append([label+" · "+m, *[sum(r["counts"][i] for r in data) for i in range(2)],
                         *[sum(r["work"][i] for r in data) for i in range(2)],
                         mean(r["now"] for r in data), mean(r["late"] for r in data)])
    yield table(["Zusatztraining", "R", "G", "Übungen", "Radialterme", "Δ jetzt", "Δ später"], rows)
    yield score_table(j, ("open", "cautious", "always", "flex", "base", "adaptive"))
    yield contrasts(j, [("open", m) for m in ("always", "cautious", "base", "flex", "adaptive")])
    rows = []
    for s, label in LABELS.items():
        if s not in j:
            continue
        for m in ("open", "cautious", "always"):
            data = values(j[s], m)
            rows.append([label+" · "+m, *[sum(r["counts"][i] for r in data) for i in range(3)],
                         *[sum(r["work"][i] for r in data) for i in range(2)], loss(j[s], m)])
    yield table(["Freiwilliger Aufwand", "R", "G", "Pause", "Übungen", "Radialterme", "Brier"], rows)
    rows = []
    for trial, groups in (("J1–5", g), ("J6", h), ("J7", j)):
        for case in ("exercise", "immediate", "delayed"):
            records = [row["withdrawal"][case] for entries in groups.values() for row in entries]
            rows.append([trial+" · "+case, len(records), sum(e["exact"] for e in records),
                         sum(e["width"] for e in records) if groups is g else "–",
                         sum(e["choice"] for e in records), sum(e["changed"] > 0 for e in records),
                         sum(e["changed"] for e in records)])
    yield table(["Entzug", "Fälle", "Exakt", "Breitenwechsel", "Andere Wahl",
                 "Betroffene Läufe", "Andere Antworten A"], rows)


if __name__ == "__main__":
    report = (DOCS/"PT11J_RESULTS.md").read_text(encoding="utf-8")
    blocks = [block for block in report.split("\n\n") if block.startswith("|")]
    if blocks != list(tables()):
        raise ValueError("PT11J report differs from evidence")
    print(f"{len(blocks)} PT11J tables verified.")
