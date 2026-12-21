"""Reconstruct PT11K report tables from all six per-start records."""
import json
from math import fsum

from check_tables11h import DOCS, table, joint, values, loss, comparison

CASES = dict(stable="Stabil", temporary="Rückkehr", lasting="Umkehr bleibt",
             turn="Nichtlinear", noise="Fehlantworten")


def read(name):
    return json.loads((DOCS/"evidence/pt11"/(name+"11k.json")).read_text(encoding="utf-8"))["groups"]


def total(rows, field):
    return [sum(c) for c in zip(*(r[field] for r in rows), strict=True)]


def results(groups, modes):
    main, *others = modes
    return table(["Lage", main, *others, "Brier "+main],
                 [[CASES[s], joint(groups[s], main), *[comparison(groups[s], main, m) for m in others],
                   loss(groups[s], main)] for s in CASES if s in groups])


def tables():
    g, h, k, a, b, d = (read(prefix+t) for prefix in ("", "audit_")
                        for t in ("review", "criterion", "open"))
    yield results(g, ("adaptive", "one", "four", "eight", "plain", "bold"))
    yield results(g, ("adaptive", "blind", "forced", "forget"))
    rows = []
    for s in ("temporary", "lasting"):
        for m in ("adaptive", "blind", "forget", "eight"):
            rows.append([CASES[s]+" · "+m, *[joint(g[s], m, p)
                                              for p in ("early", "mid", "first", "later", "after")]])
    yield table(["Lage", "16", "24", "25", "28", "32"], rows)
    rows = []
    for s in CASES:
        bits = [r["recognition"] for r in a[s]]
        rows.append([CASES[s], *[sum(r[i] for r in bits) for i in range(4)],
                     sum(r[4] == 25 for r in bits) if s in ("temporary", "lasting") else "–"])
    yield table(["Widerspruch", "A 9–16", "A 17–24", "A 25–32", "B 9–32", "Passend A in 25"], rows)
    rows = []
    for s in CASES:
        group = values(g[s], "adaptive")
        rows.append([CASES[s], *total(group, "sizes"), *total(group, "bonuses"),
                     sum(r["checked"] for r in group)])
    yield table(["Wahl", "1", "2", "4", "8", "0", "0,025", "0,1", "Kontrollfälle"], rows)
    yield table(["Beibehalten", "Keep", "Verschlechterung vermieden", "Learn",
                 "Davon schlechter", "Wahl schlechter als Keep"],
                [[CASES[s], *total(a[s], "veto")] for s in CASES])
    rows = []
    for s in CASES:
        flips = [sum(col) for col in zip(*(r["flips"]["forget"] for r in a[s]), strict=True)]
        rows.append([CASES[s], *total(a[s], "restores"), *flips])
    yield table(["Archiv", "Recall", "Stand geändert", "A alt ab 25", "Davon besser",
                 "Gewonnen", "Verloren"], rows)
    yield results(h, ("learned", "raw", "instant", "lag4", "lag8", "scalar"))
    rows = []
    for s in CASES:
        if s in h:
            group = values(h[s], "learned")
            centers = [v for r in group for v in r["centers"]]
            rows.append([CASES[s], *total(group, "delays"), sum(r["trained"] for r in group),
                         min(centers), max(centers)])
    yield table(["Dauer", "1 Paar", "4 Paare", "8 Paare", "Lernziele", "Zentren min.", "Zentren max."], rows)
    rows = []
    for s in CASES:
        if s in b:
            changes = [r["correction"] for r in b[s]]
            count, up, down = [sum(x[i] for x in changes) for i in range(3)]
            flips = [sum(col) for col in zip(*(r["flips"]["raw"] for r in b[s]), strict=True)]
            rows.append([CASES[s], count, up, down, fsum(x[0]*x[3] for x in changes)/count, *flips])
    yield table(["Korrektur", "Andere Wahl", "Besser", "Schlechter", "Fehlergewinn", "Gewonnen", "Verloren"], rows)
    yield results(k, ("open", "capped", "eight", "all", "priced"))
    rows = []
    for s in CASES:
        if s in d:
            for m in ("open", "priced", "capped", "eight", "all"):
                data = values(k[s], m)
                rows.append([CASES[s]+" · "+m, sum(sum(r["sizes"][8:]) for r in data),
                             sum(r["beyond"] for r in data), sum(r["checked"] for r in data),
                             joint(k[s], m), loss(k[s], m)])
    yield table(["Rückblick", "Über 8 gewählt", "Über 8 genutzt", "Kontrollfälle", "Treffer", "Brier"], rows)
    rows = []
    for groups, main, other in ((g, "adaptive", "forget"), (h, "learned", "raw"), (k, "open", "capped")):
        for s in CASES:
            if s not in groups:
                continue
            delta = [sum(r["results"][main][p][i]-r["results"][other][p][i] for r in groups[s])
                     for p in ("first", "after") for i in range(3)]
            rows.append([main+" − "+other+" · "+CASES[s], *delta])
    yield table(["Einzeltreffer", "A 25", "B 25", "Beide 25", "A 32", "B 32", "Beide 32"], rows)
    rows = []
    for trial, groups in (("K1–5", g), ("K6", h), ("K7", k)):
        for case in ("exercise", "probe", "check"):
            data = [r["withdrawal"][case] for group in groups.values() for r in group]
            rows.append([trial+" · "+case, len(data), sum(x["exact"] for x in data),
                         *[sum(x[key] for x in data) for key in ("size", "bonus", "choice", "changed")]])
    yield table(["Entzug", "Fälle", "Exakt", "Dauer", "Bonus", "Weg", "Andere Antworten A"], rows)


if __name__ == "__main__":
    report = (DOCS/"PT11K_RESULTS.md").read_text(encoding="utf-8")
    blocks = [block for block in report.split("\n\n") if block.startswith("|")]
    if blocks != list(tables()):
        raise ValueError("PT11K report differs from evidence")
    print(f"{len(blocks)} PT11K tables verified.")
