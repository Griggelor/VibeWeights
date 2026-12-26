"""Transfer one VWH1 capsule between VWP2 populations, or run the paired lab."""
import argparse
from hashlib import sha256
from itertools import combinations
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory

from vibeweights.capsule11bo import SIZE, export_head, import_head
from vibeweights.population11bn import Population


def save(path, data):
    """Publish only a complete new file, never replace an existing path."""
    with TemporaryDirectory(dir=path.parent) as temp:
        staged = Path(temp) / "output"
        staged.write_bytes(data)
        os.link(staged, path)


def verify_rejection(receiver, data, expected):
    before = receiver.encode()
    try:
        import_head(receiver, data)
    except ValueError as exc:
        if expected not in str(exc):
            raise
    else:
        raise AssertionError("invalid transfer accepted")
    if receiver.encode() != before:
        raise AssertionError("receiver changed")


def transfer(original, keys, foreign):
    sender = Population.decode(original)
    receiver = Population.decode(original)
    for i, key in enumerate(keys):
        (receiver if i % 2 == 0 else sender).forget(key)
    joined = Population.decode(receiver.encode())
    for key in sender.keys:
        data = export_head(sender, key)
        verify_rejection(foreign, data, "different base")
        joined, actual = import_head(joined, data)
        if key != actual:
            raise AssertionError("specialist identity drift")
        verify_rejection(joined, data, "duplicate")
    if joined.encode() != original:
        raise AssertionError("reunion drift")
    restored = Population.decode(joined.encode())
    for key in sender.keys:
        restored.forget(key)
    if restored.encode() != receiver.encode():
        raise AssertionError("undo drift")
    return receiver, joined, sender.keys


def trial(data, model):
    import numpy as np
    import hearing11bo as hearing

    x, bank = hearing.bn.material(data)
    eyes = hearing.bn.Pocket.load(model)._sensors["digits"]
    lines = []
    for i, old in enumerate(combinations(range(6), 3)):
        seed = 27680 + i
        rng = np.random.default_rng(seed)
        new = rng.permutation(sorted(set(range(6))-set(old))).tolist()
        history, _, _ = hearing.fit(x, bank, eyes, old, new, seed, rng)
        keys = []
        for step, snapshots in history:
            current = Population.decode(snapshots["calibrated"])
            added = set(current.keys) - set(keys)
            if len(added) != int(step["joined"]):
                raise AssertionError("admission ledger")
            keys.extend(added)
        lines.append((seed, old, new, rng, history, keys, Population(current.base)))

    rows = []
    for i, (seed, old, new, rng, history, keys, base) in enumerate(lines):
        original = history[-1][1]["calibrated"]
        receiver, joined, sent = transfer(original, keys, lines[i-1][-1])
        a, b = hearing.samples(x, old, 40, 50), hearing.samples(x, new, 30, 50)
        order = rng.permutation(900)
        test = np.vstack((a[0], b[0]))[order]
        gold = np.r_[a[1], b[1]][order]
        before = receiver.predict(test)[0].argmax(1) == gold
        scores, choice = joined.predict(test)
        if not np.array_equal(hearing.bn.restart(joined.encode(), test), scores):
            raise AssertionError("restart drift")
        old_mask = order < 300
        after = scores.argmax(1) == gold
        rows.append(dict(seed=seed, old=old, voices=new, source_questions=[h["asked"] for h, _ in history],
                         admitted=[h["joined"] for h, _ in history], sent=len(sent),
                         retained=len(receiver.keys), activated=sum(key in sent for key in choice),
                         sha256=sha256(original).hexdigest(),
                         before=hearing.counts(before, before, old_mask),
                         after=hearing.counts(after, before, old_mask),
                         vs_base=hearing.counts(after, base.predict(test)[0].argmax(1) == gold, old_mask)))
    totals = {arm: {part: {field: sum(row[arm][part][field] for row in rows)
                           for field in ("correct", "gained", "lost")}
                    for part in ("old", "new")} for arm in ("before", "after", "vs_base")}
    return dict(rows=rows, totals=totals, capsule_bytes=SIZE, sent=sum(r["sent"] for r in rows),
                source_questions=sum(sum(r["source_questions"]) for r in rows), transfer_questions=0)


def main():
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("export", "import", "trial"):
        command = commands.add_parser(name)
        command.add_argument("--out", type=Path, required=True)
        if name == "import":
            command.add_argument("--reserve", type=Path, help="Local N x 480 feature array (.npy)")
        if name == "trial":
            command.add_argument("--data", type=Path, default=Path("data"))
            command.add_argument("--model", type=Path, default=Path("tmp/bm/pocket/model.vwp"))
        else:
            command.add_argument("model", type=Path)
            command.add_argument("head" if name == "export" else "capsule")
    args = parser.parse_args()
    if args.command == "trial":
        report = trial(args.data, args.model)
        save(args.out, (json.dumps(report, separators=(",", ":"), allow_nan=False)+"\n").encode())
        print(json.dumps(report["totals"]))
        return
    population = Population.decode(args.model.read_bytes())
    details = {}
    if args.command == "export":
        key = args.head
        body = export_head(population, key)
    else:
        with Path(args.capsule).open("rb") as source:
            capsule = source.read(SIZE+1)
        if args.reserve is None:
            joined, key = import_head(population, capsule)
        else:
            import numpy as np
            from vibeweights.protect11bo import protect
            reserve = np.lib.format.open_memmap(args.reserve, mode="r")
            if args.reserve.stat().st_size != reserve.offset + reserve.nbytes:
                raise ValueError("unexpected data after reserve")
            joined, key, count, shift = protect(population, capsule, reserve)
            details = dict(reserve_changes_before=count, reserve_changes_after=0, shift=shift)
        body = joined.encode()
    save(args.out, body)
    print(json.dumps(dict(head=key, bytes=len(body), sha256=sha256(body).hexdigest(), **details)))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as exc:
        raise SystemExit(str(exc)) from exc
