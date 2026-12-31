"""Reconstruct scores using the recorded count of on-time extra rows."""
import json

import clock11in as clock

lab = clock.lab
e = lab.effort


def audit(document, source=clock.SOURCE):
    """Optional full replay of scores conditional on the recorded completion counts."""
    coef = clock.coefficients(source)
    if (document['schema'] != 'vw-clock-2' or document['budget'] != clock.BUDGET_NS
            or document['calibration'] != clock.pin(clock.wire(coef))):
        raise ValueError('different clock experiment')
    beta, router = lab.ht.lab.coefficients(), lab.hx.train()
    rows = iter(document['rows'])
    checked = 0
    for seed in clock.CLOCK:
        family = lab.FAMILIES[seed % 2]
        prep = lab.ht.prepare(seed, family)
        tasks = prep[0][-1]
        for case in lab.WORLDS:
            goal, _, lessons = lab.stream(seed, family, case, prep)
            states, _ = lab.learn(prep, lessons, beta)
            by_word = {s.word: s for s in states}
            targets = [int(clock.dot(goal[w], x) < 0) for w, x in tasks]
            replay = lab.invoice(prep, beta, router)
            available = {}
            for arm in clock.Random(f'in-{seed}-{case}').sample(lab.ARMS, len(lab.ARMS)):
                record = next(rows, None)
                if (type(record) is not list or record[:3] != [seed, case, arm]
                        or len(record) != 8 or any(type(v) is not int for v in record[3:])):
                    raise ValueError('misplaced measurement')
                cpu, tried, done = record[3:6]
                policy, limit = lab.limits(arm)
                grants = e.schedule(states, prep[0][3], coef, policy, limit, seed//2)
                eligible = [g.word for g in grants if g.route > 1]
                if (cpu <= 0 or not 0 <= done <= tried <= len(eligible) or tried-done > 1
                        or cpu < document['budget'] and done != len(eligible)):
                    raise ValueError('inconsistent clock effort')
                # A deadline aborts a suffix. Recompute the completed prefix
                # with the full learner, even for the three fixed shortcuts.
                weights = {}
                for g in grants:
                    s = by_word[g.word]
                    weights[g.word] = (s.projected, s.bank)[g.fallback]
                    if g.word in eligible[:done]:
                        if g.word not in available:
                            available[g.word] = replay(s, lambda: False).rows
                        weights[g.word] = available[g.word][g.route-2]
                hits = [int(clock.dot(weights[k], x) < 0) == v
                        for (k, x), v in zip(tasks, targets, strict=True)]
                jobs = sum(all(hits[i:i+3]) for i in range(24, 96, 3))
                if record[6:] != [jobs, sum(hits[:24])]:
                    raise ValueError('inconsistent clock scores')
                checked += 1
    if next(rows, None) is not None:
        raise ValueError('extra clock sample')
    return checked



if __name__ == '__main__':
    data = json.loads(clock.SOURCE.with_name('clock.json').read_bytes())
    print(audit(data), 'measurements checked')
