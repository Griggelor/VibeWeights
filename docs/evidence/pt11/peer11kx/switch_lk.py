"""Causal re-selection of the two detached LJ tracks. No access to exam feedback."""
from collections import deque
from hashlib import sha256
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
LJ = 'abb125fcaa6cb206e87eddc8be6b504bc9afd548f456b41f43bf81e54e28366b'
MODES = ('all', 'half', 'none')
STATIC = ('own', 'latest', 'early', 'partial', 'selected', 'shifted')
TIMERS = tuple(f'until{i}' for i in range(11))
LEARN = ('paired', 'sparse')


class Choice:
    """One local stream. Accept only resolved contrasts, never labels or source IDs."""

    def __init__(self, price, sparse):
        if type(price) is not int or price < 1 or type(sparse) is not bool:
            raise ValueError('invalid price or observation setting')
        self.price = price
        self.sparse = sparse
        self.score = 0
        self.interval = 1
        self.wait = 0

    def choose(self):
        active = self.score > 0 or (self.score == 0 and self.price == 1)
        if active:
            self.interval, self.wait = 1, 0
            return 'latest', True
        if not self.sparse:
            return 'own', True
        if self.wait:
            self.wait -= 1
            return 'own', False
        self.wait = self.interval - 1
        self.interval *= 2
        return 'own', True

    def learn(self, repairs, harms):
        if any(type(x) is not int or x < 0 for x in (repairs, harms)):
            raise ValueError('invalid feedback')
        self.score += repairs - self.price*harms


def stream(rows, policy, price, lag):
    if (type(lag) is not int or lag < 0 or policy not in STATIC+TIMERS+LEARN or
            len(rows) != 11 or [x['t'] for x in rows] != list(range(11)) or
            len({(x['mode'], x['f']) for x in rows}) != 1):
        raise ValueError('invalid stream')
    rule = Choice(price, policy == 'sparse')
    pending = deque()
    arms, paid, outcomes = [], [], []
    for t, row in enumerate(rows):
        if pending and pending[0][0] == t:
            _, good, bad = pending.popleft()
            rule.learn(good, bad)
        query = False
        if policy in LEARN:
            arm, query = rule.choose()
        elif policy in TIMERS:
            arm = 'latest' if t < int(policy[5:]) else 'own'
        else:
            arm = policy
        arms.append(arm)
        if t == 10:
            # Final exam is read once, after committing. Never probe or teach here.
            final = row[arm]['fixed']
            break
        answer = row[arm]['later']
        outcomes.append(answer)
        if query:
            other = row['own' if arm == 'latest' else 'latest']['later']
            donor, own = (answer, other) if arm == 'latest' else (other, answer)
            if donor[0]-own[0] != donor[1]-donor[2]:
                raise ValueError('unpaired effects')
            pending.append((t+1+lag, donor[1], donor[2]))
            paid.append(t)
    return dict(arms=arms, probes=paid, pending=len(pending), final=final,
                lessons=list(map(sum, zip(*outcomes, strict=True))))


def summarize(streams, price):
    result = dict(extra=12*sum(len(s['probes']) for s in streams),
                  pending=sum(s['pending'] for s in streams),
                  active=sum(sum(a!='own' for a in s['arms'][:-1]) for s in streams),
                  retained=sum(s['arms'][-1]!='own' for s in streams))
    for phase in ('lessons', 'final'):
        hits, repairs, harms = map(sum, zip(*(s[phase] for s in streams), strict=True))
        score = repairs-price*harms
        result[phase] = dict(hits=hits, repairs=repairs, harms=harms, score=score,
                             net64=64*score-(result['extra'] if phase == 'lessons' else 0))
    return result


def compare(rows, price, lag):
    by_mode = {}
    for mode in MODES:
        panels = [[x for x in rows if x['f'] == f and x['mode'] == mode] for f in range(6)]
        trials = {key:[stream(panel, key, price, lag) for panel in panels]
                  for key in STATIC+TIMERS+LEARN}
        reports = {key:summarize(series, price) for key, series in trials.items()}
        for key in LEARN:
            reports[key]['choices'] = [''.join('1' if a=='latest' else '0' for a in s['arms'])
                                       for s in trials[key]]
            reports[key]['probes'] = [s['probes'] for s in trials[key]]
            margins = {}
            for ref in ('own', 'latest'):
                for phase in ('lessons', 'final'):
                    for unit in (('score','net64') if phase=='lessons' else ('score',)):
                        diff = [summarize([a],price)[phase][unit]-summarize([b],price)[phase][unit]
                                for a,b in zip(trials[key],trials[ref],strict=True)]
                        wins = sum(d>0 for d in diff)
                        losses = sum(d<0 for d in diff)
                        rest = sum(sorted(diff)[:-2])
                        margins[f'{ref}/{phase}/{unit}'] = dict(
                            diff=diff, wins=wins, losses=losses, rest=rest,
                            passed=sum(diff)>0 and wins>losses and rest>0)
            reports[key]['margins'] = margins
            reports[key]['passed'] = all(r['passed'] for r in margins.values())
        by_mode[mode] = reports
    return dict(price=price, lag=lag, results=by_mode)


def run():
    data = (HERE/'lj.json').read_bytes()
    if sha256(data).hexdigest() != LJ:
        raise ValueError('requires the complete frozen LJ record')
    rows = json.loads(data)['rows']
    return dict(schema='vw-switch-1', published=0, lj=LJ, questions=1008,
                comparisons=[compare(rows,p,d) for p in (1,4) for d in (0,2)])


if __name__ == '__main__':
    print(json.dumps(run(), sort_keys=True, separators=(',',':')))
