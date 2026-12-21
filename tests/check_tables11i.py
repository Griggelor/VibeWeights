"""Rebuild PT11I tables from the two paired experiments and their post-hoc reviews."""
from collections import Counter
import json
from math import fsum

from check_tables11h import DOCS, table, joint, values, loss, comparison

SETTINGS = {"stable": "Stabil", "split": "Lücken", "return": "Rückkehr",
            "xor": "Nichtlinear", "noise": "Fehlantworten"}


def read(name):
    return json.loads((DOCS/"evidence/pt11"/(name+"11i.json")).read_text(encoding="utf-8"))["groups"]


def pooled(entries):
    n, better, worse, _ = map(sum, zip(*entries, strict=True))
    return [n, better, worse, fsum(r[0]*r[3] for r in entries)/n]


def selected(rows):
    return values(rows, "learned")


def tables():
    g, h, a, b = map(read, ("choice", "compose", "review_choice", "review_compose"))
    controls = ["raw", "plain", "practice", "local", "discard"]
    yield table(["Lage", "Learned", "Brier", *controls], [
        [label, joint(g[s], "learned"), loss(g[s], "learned"), *[joint(g[s], m) for m in controls]]
        for s, label in SETTINGS.items()])
    for modes in (controls, ["no_learn", "no_recall", "no_grow", "no_spawn"]):
        yield table(["Saldo (Siege)", *modes], [
            [label, *[comparison(g[s], "learned", m) for m in modes]] for s, label in SETTINGS.items()])
    routes = ["learn", "recall", "grow", "spawn", "peer", "extra", "wait"]
    yield table(["Lage", *routes], [[label, *[
        sum(r["counts"].get(k, 0) for r in selected(g[s])) for k in routes]] for s, label in SETTINGS.items()])
    stats = []
    for s, label in SETTINGS.items():
        rows = selected(g[s])
        stats.append([label, *[sum(r[k] for r in rows) for k in ("asked", "switches", "used")],
                      sum(sum(r["widths"]) for r in rows), max(max(r["widths"]) for r in rows)])
    yield table(["Lage", "Anfragen", "Kopfwechsel durch Archiv", "Nachgeholt", "Neuronen", "Maximum"], stats)
    stats = []
    for s, m in (("split", "local"), ("return", "no_recall"), ("xor", "no_grow"),
                 ("xor", "plain"), ("stable", "no_recall"), ("noise", "no_recall")):
        won, lost = map(sum, zip(*(r["flips"][m] for r in a[s]), strict=True))
        stats.append([SETTINGS[s]+" · "+m, won, lost, won-lost, joint(g[s], "learned", "mid"),
                      joint(g[s], m, "mid")])
    yield table(["Lage · Kontrolle", "Gewonnen", "Verloren", "Saldo", "R24 Learned", "R24 Kontrolle"], stats)
    stats = []
    for tag, data in [("I1–6", a), ("I7", b)]:
        for s, label in SETTINGS.items():
            if s in data:
                stats.append([tag+" · "+label, *pooled([r["corrected"] for r in data[s]])])
    yield table(["Wahlkorrektur", "Geändert", "Besser", "Schlechter", "Gewinn"], stats)
    stats = []
    for route in ["learn", "grow", "spawn", "recall", "peer", "extra", "combo"]:
        data = b if route == "combo" else a
        stats.append([route, *pooled([r["review"][route] for rows in data.values()
                                      for r in rows if route in r["review"]])])
    yield table(["Gegen Warten", "Gewählt", "Besser", "Schlechter", "Gewinn"], stats)
    stats = []
    for s in ("stable", "return", "xor"):
        rows = h[s]
        stats.append([SETTINGS[s], joint(rows, "learned"), loss(rows, "learned"),
                      joint(rows, "fixed"), comparison(rows, "learned", "fixed"),
                      joint(rows, "random"), comparison(rows, "learned", "random")])
    yield table(["Lage", "Learned", "Brier", "Fixed", "Δ (Siege)", "Random", "Δ (Siege)"], stats)
    stats = []
    for s in ("stable", "return", "xor"):
        for mode in ("learned", "random"):
            rows = values(h[s], mode)
            proposed = sum((Counter(r["programmes"]) for r in rows), Counter())
            picks = sum((Counter({k[6:]: v for k, v in r["counts"].items() if k.startswith("combo:")})
                         for r in rows), Counter())
            stats.append([SETTINGS[s]+" · "+mode, len(proposed), len(picks), sum(picks.values()),
                          *[sum(v for k, v in picks.items() if len(k) == i) for i in (2, 3, 4)]])
    yield table(["Lage · Suche", "Verschiedene Angebote", "Davon gewählt", "Wahlen", "2", "3", "4"], stats)
    stats = []
    for tag, data, modes in [("I1–6", g, ("learned", "plain", "practice", "no_recall")),
                             ("I7", h, ("learned", "random", "fixed"))]:
        for m in modes:
            costs = [r["costs"] for rows in data.values() for r in values(rows, m)]
            stats.append([tag+" · "+m, *[round(fsum(c[k] for c in costs)/len(costs)) for k in
                          ("raw_candidates", "choice_predictions", "check_predictions",
                           "tested_training_examples", "selected_training_examples", "archive_parameters")]])
    yield table(["Pro Lauf", "Kandidaten", "Wahl", "Nachprüfung", "Geübt", "Übernommen", "Archiv"], stats)
    stats = []
    for tag, data in (("I1–6", g), ("I7", h)):
        for case in ("exercise", "feedback"):
            events = [r["withdrawal"][case] for rows in data.values() for r in rows]
            stats.append([tag+" · "+case, len(events), sum(e["exact"] for e in events),
                          sum(e["choice"] for e in events), sum(e["changed"] > 0 for e in events),
                          sum(e["changed"] for e in events)])
    yield table(["Entzug", "Fälle", "Exakt", "Andere Wahl", "Betroffene Läufe", "Andere Antworten A"], stats)


if __name__ == "__main__":
    report = (DOCS/"PT11I_RESULTS.md").read_text(encoding="utf-8")
    blocks = [block for block in report.split("\n\n") if block.startswith("|")]
    if blocks != list(tables()):
        raise ValueError("PT11I report differs from evidence")
    print(f"{len(blocks)} PT11I tables verified.")
