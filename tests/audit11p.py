"""Recompute the teachers and audit saved proposals independently of the selection code."""
import json
from pathlib import Path
import sys

from oracle11p import truth, validate
from vibeweights.school10 import digest, require

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'scripts'))
from tasks11p import materials, panel, WORLDS
from trial_inquiry11p import MODES


def audit(folder):
    data = ROOT/'docs/evidence/pt11'
    inquiry, back, prior = [json.loads((data/f'{name}.json').read_text(encoding='utf-8'))['rows']
                            for name in ('inquiry11p', 'return11p', 'transfer11o')]
    count = paid = 0
    require(len(prior) == len(inquiry) == len(back) == 32, 'incomplete runs')
    for row, context, old in zip(inquiry, back, prior, strict=True):
        seed = row['seed']
        require(seed == old['seed']+100 == context['seed'] and row['proof'] == context['proof']
                and row['proof']['parent'] == old['phases'][-1]['receipt'], 'lineage error')
        raw, offers = materials(seed)
        for tag in WORLDS:
            r = row['worlds'][tag]
            known = [(x, truth(x, tag)) for x in raw]
            exam = panel(seed, tag)
            validate(known[:32], exam, tag)
            require(digest(known) == r['train'] and digest(exam) == r['exam'], 'wrong labels')
            for mode in MODES:
                summary = r['arms'][mode]
                path = folder/f'{seed}-{tag}-{mode}.json'
                state = json.loads(path.read_text(encoding='utf-8'))
                key = digest(['pt11p', row['proof']['parent'], seed, mode, known, offers])
                require(state['identity'] == key and digest(state) == summary['receipt'], 'invalid record')
                events = state['events']
                require(len(events) == (0 if mode == 'skip' else 6), 'missing question')
                asked = 0
                for j, event in enumerate(events):
                    q, answer = event['proposal'], event['reply']
                    require(q['index'] == j and digest([q, answer]) == event['approval'], 'wrong approval')
                    require(all(10 <= n <= 22 for n in q['ep'][0].values()), 'exam in teaching')
                    require(q['request'] == (answer is not None), 'unrequested label')
                    if answer is not None:
                        require(truth(q['ep'], tag) == tuple(answer), 'bad teacher reply')
                        asked += 1
                require(asked == summary['paid'], 'miscounted answers')
                if mode == 'invent':
                    require([e['approval'] for e in events] == summary['approvals'], 'replaced inquiry')
                paid += asked
                count += 1
        for split in ('rotating', 'stable'):
            case = context[split]
            for arm, rec in case['arms'].items():
                require(sum(rec['segments']) == rec['joint'] and
                        all(x <= y for x, y in zip(rec['segments'], case['lengths'])),
                        'incorrect score totals')
                if arm in ('adaptive', 'context', 'random', 'sparse'):
                    require(rec['evaluations'] == sum(case['lengths'])*12, 'unmatched controls')
    print(f'Confirmed {count} private histories, {paid} answers, 96 panels and 64 hidden streams')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('reference checks need assertions')
    audit(Path(sys.argv[1]))
