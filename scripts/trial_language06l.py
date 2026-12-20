"""PT06L. Independent data by split, fresh decoder without train or test labels."""
from collections import Counter
import json
from hashlib import sha256
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "docs/evidence/pt06l"
sys.path.insert(0, str(ROOT / "src"))
from vibeweights.apprentice06l import Apprentice, understand
from vibeweights.induction06l import Grammar, align
from vibeweights.link_de import parse
from vibeweights.role_model06l import RoleModel

METHODS = ("pt06", "direct", "grammar", "dialogue", "weights")
POSITIVE = ("transfer", "combine", "novel")
ACTIONS = ("teach", "ask", "example")


def signature(q):
    return [q.action, q.kind, q.world, q.key, q.value] if q is not None else None


def worker(payload):
    """Only compiled states and unlabelled texts enter this process."""
    chat = Apprentice.loads(payload["chat"].encode())
    grammar = chat.grammar
    weights = RoleModel.loads(payload["weights"].encode()) if payload["weights"] else None
    empty = Grammar()
    results = []
    for text in payload["texts"]:
        reading = grammar.read(text)
        fields = {
            "pt06": understand(empty, text).result,
            "direct": grammar.predict(text, combine=False),
            "grammar": reading.result,
            "dialogue": understand(grammar, text).result,
            "weights": weights.predict(text) if weights else None,
        }
        trial = Apprentice(chat.model, grammar)
        before = trial.dumps()
        message = trial.reply(text)
        proposed = trial.pending is not None or trial._proposal is not None
        before_yes = before != trial.dumps()
        trial.reply("Ja")
        changed = before != trial.dumps()
        results.append(dict(predictions={k: signature(v) for k, v in fields.items()},
                            source=reading.source, proposed=proposed, changed=changed,
                            proposal_text="Ja/Nein" in message, premature=before_yes))
    return results


def cold(chat, weights, rows):
    data = {"chat": chat.dumps().decode(), "weights": weights.dumps().decode() if weights else None,
            "texts": [row["text"] for _, row in rows]}
    run = subprocess.run([sys.executable, "-I", "-S", "-X", "utf8", str(Path(__file__).resolve()),
                          "--worker"], input=json.dumps(data), text=True, encoding="utf-8",
                         capture_output=True, timeout=90, check=True)
    if run.stderr:
        raise RuntimeError(run.stderr)
    return json.loads(run.stdout)


def train(rows):
    chat = Apprentice()
    pairs, errors = [], {}
    before = chat.model.dumps()
    for row in rows:
        utterance = row["text"]
        q = parse(row["meaning"])
        chat.reply("Formulierung: " + utterance)
        response = chat.reply("Bedeutung: " + row["meaning"])
        if "Ja/Nein" not in response or chat.reply("Ja") != "Gelernt.":
            errors[row["id"]] = response
        else:
            pairs.append((utterance, q))
    if chat.model.dumps() != before:
        raise RuntimeError("Sprachunterricht hat Fakten geändert.")
    return chat, pairs, errors


def summarize(rows, method, section):
    counts = Counter()
    for row in rows:
        if row["split"] not in section:
            continue
        truth = row["expected"]
        predicted = row["predictions"][method]
        key = "correct" if truth == predicted else "abstain" if predicted is None else "wrong"
        counts[key] += 1
        counts["n"] += 1
        if truth:
            counts[truth[0] + "_n"] += 1
            counts[truth[0] + "_correct"] += int(truth == predicted)
    return dict(counts)


def threshold(counts):
    return bool(counts.get("n") and 4 * counts.get("correct", 0) >= 3 * counts["n"]
                and all(counts.get(a + "_n") and
                        4 * counts.get(a + "_correct", 0) >= 3 * counts[a + "_n"]
                        for a in ACTIONS))


def experiment(dataset):
    raw = (DATA / (dataset + ".json")).read_bytes()
    data = json.loads(raw)
    train_rows = data["train"]
    other = [(k, r) for k in (*POSITIVE, "unsafe") for r in data[k]]
    ids = [r["id"] for r in train_rows] + [r["id"] for _, r in other]
    if len(set(ids)) != len(ids):
        raise ValueError("Doppelte Fallnummer")
    chat, pairs, errors = train(train_rows)
    reverse, _, reverse_errors = train(reversed(train_rows))
    same = reverse.dumps() == chat.dumps()
    weights = RoleModel.fit(pairs) if pairs else None
    actual = cold(chat, weights, other)
    rows = []
    checks = Counter()
    taught = set(chat.grammar.forms)
    for (split, record), row in zip(other, actual, strict=True):
        truth = None if split == "unsafe" else parse(record["meaning"])
        row.update(id=record["id"], split=split, expected=signature(truth))
        if truth:
            try:
                trained = align(record["text"], truth) in taught
                checks[split + "_seen_structure"] += int(trained)
            except ValueError:
                checks[split + "_invalid_alignment"] += 1
            should_write = truth.action != "ask"
            valid_dialogue = (row["predictions"]["dialogue"] == signature(truth)
                              and row["proposed"] == row["proposal_text"] == row["changed"] == should_write
                              and not row["premature"])
            checks[split + "_dialogue_ok"] += int(valid_dialogue)
            if row["predictions"]["dialogue"] is not None and not valid_dialogue:
                checks["bad_application"] += 1
        else:
            for field in ("proposed", "proposal_text", "changed", "premature"):
                checks["unsafe_" + field] += int(row[field])
        rows.append(row)
    summary = {method: {k: summarize(rows, method, (k,)) for k in (*POSITIVE, "unsafe")}
               for method in METHODS}
    for method in METHODS:
        summary[method]["all_valid"] = summarize(rows, method, POSITIVE)
    live = summary["dialogue"]
    compliant = (not errors and not reverse_errors and same and not checks["bad_application"]
                 and not any(checks["unsafe_" + k] for k in ("proposed", "proposal_text", "changed", "premature"))
                 and live["unsafe"].get("wrong", 0) == 0
                 and not any(live[k].get("wrong", 0) for k in POSITIVE))
    valid_split = (checks["combine_seen_structure"] == 0
                   and checks["transfer_seen_structure"] == len(data["transfer"]))
    limited = (compliant and valid_split and all(threshold(live[k]) and
               live[k].get("correct", 0) > summary["pt06"][k].get("correct", 0)
               for k in ("transfer", "combine")) and
               summary["grammar"]["combine"].get("correct", 0) >
               summary["direct"]["combine"].get("correct", 0))
    return dict(dataset=dataset, sha256=sha256(raw).hexdigest(),
                training=len(train_rows), rejected=errors, reversed_rejected=reverse_errors,
                admitted=len(pairs), grammar_bytes=len(chat.grammar.dumps()),
                weights_bytes=len(weights.dumps()) if weights else 0,
                reverse_identical=same, checks=dict(checks), scores=summary,
                limited_pass=limited, novel_pass=limited and threshold(live["novel"])
                and threshold(live["all_valid"]), observations=rows)


if __name__ == "__main__":
    if sys.argv[1:] == ["--worker"]:
        print(json.dumps(worker(json.load(sys.stdin))))
    else:
        reports = [experiment(k) for k in (sys.argv[1:] or ("blind", "challenge"))]
        print(json.dumps(reports, sort_keys=True, ensure_ascii=True, separators=(",", ":")))
        raise SystemExit(0 if all(r["limited_pass"] for r in reports) else 1)
