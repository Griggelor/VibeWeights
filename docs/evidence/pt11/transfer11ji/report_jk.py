"""Summarize paired binary actions, without learner imports."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def summarize(data):
    arms = data['arms']
    if arms[-1] != 'learned':
        raise ValueError('unexpected candidate')
    output, grouped = [], {}
    for start, mode, trials in data['panels']:
        buckets = {}
        wins = [[0]*3 for _ in arms[:-1]]
        total = [[0]*4 for _ in arms]
        for seed, words, costs, _ in trials:
            score = [0]*len(arms)
            for k, item in enumerate(costs):
                total[k] = [a+b for a, b in zip(total[k], item, strict=True)]
            for length, target, known, choices, rights in words:
                full = (1 << length)-1
                hits = [full ^ target ^ q for q in choices]
                score = [z+m.bit_count() for z, m in zip(score, hits, strict=True)]
                filters = {'all': full, 'rare' if length == 8 else 'ordinary': full,
                           'missing': full ^ known, 'world'+str(seed % 8): full}
                if mode[1]:
                    n = length-4
                    first, second = (1 << (3*n//4))-1, (1 << (n+2))-1
                    filters.update(two=first, one=second ^ first, none=full ^ second)
                for label, mask in filters.items():
                    bucket = buckets.setdefault(label, dict(n=0, known=0, clean=[0]*7, reported=[0]*7,
                                                           gained=[0]*6, lost=[0]*6))
                    bucket['n'] += mask.bit_count()
                    bucket['known'] += (mask & known).bit_count()
                    for k, hit in enumerate(hits):
                        bucket['clean'][k] += (hit & mask).bit_count()
                        bucket['reported'][k] += (rights[k] & mask).bit_count()
                        if k < 6:
                            bucket['gained'][k] += (hits[-1] & ~hit & mask).bit_count()
                            bucket['lost'][k] += (hit & ~hits[-1] & mask).bit_count()
            for k, value in enumerate(score[:-1]):
                wins[k][0 if score[-1] > value else 1 if score[-1] < value else 2] += 1
        passed = [a > b and buckets['all']['clean'][-1] > buckets['all']['clean'][k]
                  for k, (a, b, _) in enumerate(wins)]
        cheaper = all(total[-1][k] < total[1][k] for k in (1, 2))
        key = str((start >= 26944, *mode))
        grouped.setdefault(key, []).append((passed, cheaper))
        output.append(dict(start=start, mode=mode, paired=wins, work=total, slices=buckets,
                           won=passed, cheaper=cheaper))
    confirmed = {}
    for key, items in grouped.items():
        if len(items) != 2:
            raise ValueError('incomplete replication')
        confirmed[key] = dict(won=[name for k, name in enumerate(arms[:-1])
                                   if all(passed[k] for passed, _ in items)],
                              cheaper=all(item[1] for item in items))
    return dict(arms=arms, panels=output, confirmed=confirmed)


if __name__ == '__main__':
    data = json.loads((HERE/'jk.json').read_bytes())
    print(json.dumps(summarize(data), sort_keys=True, separators=(',', ':')))
