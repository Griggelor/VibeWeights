"""Rebind all 48 PT03 diagnostic rows to the original practice prompts and scores."""
from collections import Counter
import json
import math
from statistics import median, mean

from check_transfer03 import ARMS, ARCHIVE, audit, digest, read
from diagnose_transfer03 import CLASSES
from pt02_data import check, encode

HERE = ARCHIVE.parent / "trace03"


def mass(options, word):
    return sum(math.exp(options[k]["total"]) for k in (word, word.capitalize()))


def summarize(arm, report, original, scores):
    check(report["arm"] == arm and report["state"] == original["state"] and
          report["training_steps"] == 0 and report["admission"] is False, "model state")
    ordered = [(family, r) for family in CLASSES for r in original["rows"][family] if "-" in r["key"]]
    check(len(ordered) == report["native_calls"] == len(report["rows"]) == 16, "design")
    counts, records, cases = Counter(), [], {}
    for (family, q), row in zip(ordered, report["rows"], strict=True):
        key = q["key"]
        check(row["group"] == "practice" and row["family"] == family and row["key"] == key
              and row["prompt"] == q["question"] and row["answer"] == q["answer"], "free answer")
        top = row["top5"]
        check(len(top) == len({x["token"] for x in top}) == 5 and
              all(math.isfinite(x["logp"]) and x["logp"] <= 0 for x in top) and
              all(a["logp"] >= b["logp"] for a, b in zip(top, top[1:])), "top five")
        opt = row["options"]
        gold = scores[family]["details"][key]["expected"]
        other, = [w for w in CLASSES[family] if w != gold]
        check(set(opt) == {gold, other, gold.capitalize(), other.capitalize(), "Unknown"}, "options")
        for value in opt.values():
            check(value["ids"][-1] == 200020 and len(value["ids"]) == len(value["logp"]) >= 2
                  and sum(value["logp"]) == value["total"] and value["rank"] >= 1
                  and all(math.isfinite(x) and x <= 0 for x in value["logp"]), "sequence")
            check(value["rank"] >= 1 + sum(x["logp"] > value["logp"][0] for x in top), "rank")
        answer = row["answer"]["text"].strip()
        lower, upper = opt[gold], opt[gold.capitalize()]
        large = max(lower["logp"][0], upper["logp"][0])
        rec = dict(key=key, lower_rank=lower["rank"], upper_rank=upper["rank"],
                   gap=top[0]["logp"]-large, chosen=answer,
                   correct=answer.casefold() == gold,
                   tie_unknown=large == top[0]["logp"] == opt["Unknown"]["logp"][0],
                   lower_first=lower["logp"][0] > upper["logp"][0],
                   lower=lower["total"] > opt[other]["total"],
                   upper=upper["total"] > opt[other.capitalize()]["total"],
                   combined=mass(opt, gold) > mass(opt, other),
                   over_unknown=mass(opt, gold) > math.exp(opt["Unknown"]["total"]),
                   first_margin=lower["logp"][0] - opt[other]["logp"][0],
                   total_margin=lower["total"] - opt[other]["total"])
        records.append(rec)
        counts[answer] += 1
        cases.setdefault((family, key.split("-")[0]), []).append(len(records)-1)
    check(len(cases) == 8 and all(len(p) == 2 for p in cases.values()), "paired rows")
    result = dict(outputs=dict(counts), lower_rank_median=median(x["lower_rank"] for x in records),
                  upper_rank_median=median(x["upper_rank"] for x in records),
                  gap_median=median(x["gap"] for x in records),
                  correct_tied_with_unknown=sum(x["correct"] and x["tie_unknown"] for x in records),
                  lowercase_ahead=sum(x["lower_first"] for x in records),
                  strictly_behind=sum(x["gap"] > 0 for x in records),
                  end_flips=sum((x["first_margin"] > 0) != (x["total_margin"] > 0) for x in records))
    for label in ("correct", "lower", "upper", "combined", "over_unknown"):
        result[label] = [sum(x[label] for x in records),
                         sum(all(records[i][label] for i in p) for p in cases.values())]
    geo = report["geometry"]
    if arm != "parent":
        check(len(geo["norms"]) == len(geo["cosine"]) == 16 and
              all(math.isfinite(x) and x > 0 for x in geo["norms"]), "norms")
        for i, line in enumerate(geo["cosine"]):
            check(len(line) == 16 and abs(line[i]-1) < 1e-8 and
                  all(abs(x) < 1.000001 and abs(x-geo["cosine"][j][i]) < 1e-8
                      for j, x in enumerate(line)), "cosines")
        paired = [geo["cosine"][i][j] for i, j in cases.values()]
        result["pair_cosine_min_mean_max"] = [min(paired), mean(paired), max(paired)]
    else:
        check(geo is None, "no parent intervention")
    return result


def review(home=HERE):
    scores = audit()
    result = {}
    manifest = read(home / "manifest.json")
    for arm in ARMS:
        path = home / arm / "report.json"
        cold = home / arm / "cold.json"
        check([digest(path), digest(cold)] == manifest[arm]["files"], "file hashes")
        check(read(cold) == dict(status="COLD_EXACT", report_sha256=digest(path)), "replay")
        result[arm] = summarize(arm, read(path), read(ARCHIVE / f"practice-{arm}.json"), scores[arm])
    return result


if __name__ == "__main__":
    actual = review()
    check(encode(actual) == (HERE / "summary.json").read_bytes(), "summary")
    print(json.dumps(actual, indent=2))
