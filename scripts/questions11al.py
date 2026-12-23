"""Run PT11AL with the separately supplied IXMAS archive."""
import json
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from episodes11ah import capture
from vibeweights.questions11al import run

if __name__ == '__main__':
    rows, pairs, labels = capture(sys.argv[1])
    result = run(rows, pairs, labels)
    records = [{'key': 'setup', **{k: v for k, v in result.items() if k != 'conditions'}}]
    for name, condition in result['conditions'].items():
        records.append({'key': name + '_setup', **{k: v for k, v in condition.items() if k not in ('before', 'withdrawal')}})
        withdrawal = condition['withdrawal']
        records.append({'key': name + '_withdrawal', **{k: v for k, v in withdrawal.items() if k != 'after'}})
        for phase, data in [('before', condition['before']), ('after', withdrawal['after'])]:
            for coverage, value in data.items():
                records.append({'key': f'{name}_{phase}_{coverage}', **value})
    for record in records:
        line = 'PT11AL ASK ' + json.dumps(record, sort_keys=True, separators=(',', ':'), allow_nan=False)
        if len(line.encode()) >= 7000:
            raise ValueError('PT11AL output exceeds limit')
        print(line)
