"""Recompute all PT11L report tables from the individual starts and audits."""
import json
from math import fsum

from check_tables11h import DOCS, table, joint, values, loss, comparison

CASES = dict(stable="Stabil", temporary="Rückkehr", lasting="Umkehr bleibt", turn="Nichtlinear")


def read(name):
    return json.loads((DOCS/"evidence/pt11"/(name+"11l.json")).read_text(encoding="utf-8"))["groups"]


def total(rows):
    return [sum(c) for c in zip(*rows, strict=True)]


def summary(data, key):
    return [[label, *total(r[key] for r in data[s])] for s, label in CASES.items()]


def results(groups, modes):
    main, *others = modes
    return table(["Lage", main, *others, "Brier "+main],
                 [[label, joint(groups[s], main), *[comparison(groups[s], main, m) for m in others],
                   loss(groups[s], main)] for s, label in CASES.items()])


def tables():
    g, h, k, l, a, b, d, e = (read(prefix+t) for prefix in ("", "audit_")
                              for t in ("trust", "questions", "invent", "scale"))
    yield results(g, ("trust", "flat", "forget", "off", "only"))
    yield results(g, ("trust", "accepted", "instant", "lock", "direct"))
    rows = []
    for s in ("temporary", "lasting"):
        for m in ("trust", "direct", "forget", "lock"):
            rows.append([CASES[s]+" · "+m, *[joint(g[s], m, p)
                                              for p in ("early", "mid", "first", "later", "after")]])
    yield table(["Lage", "16", "24", "25", "28", "32"], rows)
    rows = []
    for s, label in CASES.items():
        for name in ("memory", "judge"):
            rows.append([label+" · "+name, *total(r["selected"][name] for r in a[s])])
    yield table(["Empfehlung", "Gewählt", "Anderer Weg", "Sofort besser", "Sofort schlechter",
                 "Abgeschlossen", "Besser", "Schlechter"], rows)
    yield table(["Abgelehnt", "Ratschläge", "Anderer Weg", "Besser", "Schlechter",
                 "Wahlen mit besserem Angebot"], summary(a, "declined"))
    rows = []
    for s, label in CASES.items():
        rows.append([label, *total(r["returns"] for r in a[s]), *total(r["recovery"] for r in a[s])])
    yield table(["Rückkehr", "Nach Pause", "Fällig", "Besser", "Schlechter",
                 "Nach drei Verlusten", "Fällig", "Besser", "Schlechter"], rows)
    yield table(["Gegen Direct", "Anderer Weg", "Besser", "Schlechter", "Zu Recall",
                 "Besser", "Schlechter"], summary(a, "override"))
    yield results(h, ("active", "random", "quiet", "none"))
    rows = []
    for s, label in CASES.items():
        for m in ("active", "random", "quiet", "none"):
            variances = ([fsum(r["variance"][m][j] for r in b[s])/len(b[s]) for j in (0, 1)]
                         if m != "none" else ["–", "–"])
            flags = total(r["flags"][m] for r in b[s])
            rows.append([label+" · "+m, sum(x["asked"] for x in values(h[s], m)),
                         *variances, joint(h[s], m), *flags[:3], sum(flags[3:])])
    yield table(["Fragewahl", "Zusatzantworten", "Varianz Pool", "Varianz Auswahl", "Treffer",
                 "A 9–16", "A 17–24", "A 25–32", "B 9–32"], rows)
    yield results(k, ("invent", "latest", "fixed", "alone"))
    rows = []
    for s, label in CASES.items():
        versions, unique, ready, paths, novel, *_ = total(r["invention"] for r in d[s])
        selected = sum(r["selected"]["new"][0] for r in d[s])
        rows.append([label, versions, unique, ready, paths, selected, novel])
    yield table(["Regeln", "Erzeugt", "Verschieden", "Vor Runde 25", "Folgen 25–32",
                 "Gewählt", "Eigener Weg"], rows)
    yield table(["Andere Parameter", "Gewählt", "Abgeschlossen", "Besser", "Schlechter"],
                summary(d, "distinct"))
    yield results(l, ("scale", "bounded", "trust", "direct"))
    rows = []
    for s, label in CASES.items():
        rows.append([label, *total(x["outside"] for x in values(l[s], "scale")),
                     *total(r["scale_effect"] for r in e[s]), *total(r["override"] for r in e[s])[:3]])
    yield table(["Einfluss", "Unter 0", "Über 1", "Anders als begrenzt", "Fällig",
                 "Besser", "Schlechter", "Anders als direkt¹", "Besser", "Schlechter"], rows)
    rows = []
    for groups, audit, main, other in ((g, a, "trust", "direct"), (h, b, "active", "quiet"),
                                        (k, d, "invent", "latest"), (l, e, "scale", "trust")):
        for s, label in CASES.items():
            delta = [sum(r["results"][main]["after"][i]-r["results"][other]["after"][i]
                         for r in groups[s]) for i in range(3)]
            flips = total(r["flips"][other] for r in audit[s])
            if flips[0]-flips[1] != delta[2]:
                raise ValueError("joint flip imbalance")
            rows.append([main+" − "+other+" · "+label, *delta, *flips])
    yield table(["Runde 32", "Δ A", "Δ B", "Δ beide", "Gewonnen", "Verloren"], rows)
    rows = []
    for trial, groups in (("L1–4", g), ("L5", h), ("L6", k), ("L7", l)):
        for case in ("exercise", "probe", "check", "extra"):
            if case == "extra" and groups is not h:
                continue
            data = [r["withdrawal"][case] for group in groups.values() for r in group]
            rows.append([trial+" · "+case, len(data), sum(x["exact"] for x in data),
                         *[sum(x[key] for x in data) for key in ("advice", "choice", "changed")]])
    yield table(["Entzug", "Fälle", "Exakt", "Ratgeberwechsel", "Wegwechsel", "Andere Antworten A"], rows)


if __name__ == "__main__":
    report = (DOCS/"PT11L_RESULTS.md").read_text(encoding="utf-8")
    blocks = [block for block in report.split("\n\n") if block.startswith("|")]
    if blocks != list(tables()):
        raise ValueError("PT11L report differs from evidence")
    print(f"{len(blocks)} PT11L tables verified.")
