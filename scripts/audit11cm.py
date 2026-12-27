"""Check every possible answer transcript that could lead to an accepted transfer."""
import argparse
from collections import Counter
from hashlib import sha256
from itertools import permutations, product
import json
from pathlib import Path

import numpy as np

import align11cl as trial
from vibeweights import align11cl as cl
from vibeweights.audit11cm import Auditor, catalogue


def run():
    source, kernel, _ = trial.inputs()
    auditor = Auditor(kernel, source, trial.lab.EXAMPLE)
    summaries, shifts, lengths = Counter(), Counter(), Counter()
    accepted = set()
    rows = []
    # Independent row order, including all deterministic machines, for checking the
    # accepted paths. One answer transcript per possible orientation suffices:
    # any successful response has to equal the proposal on every question.
    all_tables = np.array(list(product(range(4), repeat=8)), dtype=np.uint8).reshape(-1, 4, 2)
    for states, commands in product(permutations(range(4)), permutations(range(2))):
        truth = trial.external(states, commands)
        result = auditor.evaluate(trial.examiner(truth))
        log = result.transcript
        calls = len(log)
        ops = sum(len(cl.QUERIES[i][1]) for i, value in log)
        lengths[calls] += 1
        summaries.update(requests=calls, operations=ops)
        matches = trial.possibilities(all_tables, [(i, value, None) for i, value in log])
        row = dict(status=result.status, answers=log, operations=ops, remaining=matches[0],
                   states=states, commands=commands)
        if result.kernel is not None:
            digest = sha256(result.kernel).hexdigest()
            adopted = cl.read_kernel(result.kernel, source, digest)
            if (matches != [1, 8] or not np.array_equal(cl.observe_steps(adopted), truth)
                    or truth.astype(np.uint8).tobytes() in accepted):
                raise AssertionError('false or duplicate admission')
            accepted.add(truth.astype(np.uint8).tobytes())
            row['sha256'] = digest
            summaries.update(accepted=1, accepted_questions=calls, accepted_operations=ops)
        rows.append(row)
        for i, j in np.ndindex(4, 2):
            for shift in trial.SHIFTS:
                alternate = truth.copy()
                alternate[i, j] = (truth[i, j]+shift) % 4
                fail = auditor.evaluate(trial.examiner(alternate))
                if fail.kernel is not None:
                    raise AssertionError('outside variant admitted')
                shifts[fail.status] += 1
    if len(rows) != 48 or sum(shifts.values()) != 1152:
        raise AssertionError('partial trial')
    # Also execute the deterministic decision tree on the entire universe by
    # grouping tables with identical answers, rather than making 65,536 copies.
    seen = set()
    rejected = Counter()
    pending = [np.arange(len(all_tables))]
    while pending:
        ids = pending.pop()
        probe = all_tables[ids[0]]
        decision = auditor.evaluate(trial.examiner(probe))
        for index, value in decision.transcript:
            values = cl.endpoints(all_tables[ids], *cl.QUERIES[index])
            for different in np.unique(values):
                if different != value:
                    pending.append(ids[values == different])
            ids = ids[values == value]
        if decision.kernel is None:
            rejected[decision.status] += len(ids)
        else:
            if len(ids) != 1 or probe.tobytes() in seen:
                raise AssertionError('ambiguous import')
            seen.add(probe.tobytes())
    if seen != accepted or sum(rejected.values())+len(seen) != 65536:
        raise AssertionError('incomplete coverage')
    return dict(passed=len(accepted) >= .95*48, totals=summaries, requests=lengths,
                shifted=shifts, all_rejections=rejected, catalogue_bytes=catalogue().nbytes, rows=rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    if args.out.exists():
        parser.error('output already exists')
    data = run()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open('x') as out:
        json.dump(data, out, sort_keys=True, separators=(',', ':'), allow_nan=False)
        out.write('\n')
    print({key: value for key, value in data.items() if key != 'rows'})


if __name__ == '__main__':
    main()
