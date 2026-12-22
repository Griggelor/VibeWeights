"""Reconstruct or verify the exact active PT11N state behind each new course."""
import json
from pathlib import Path

from trial_curriculum11n import (Pupil, advance, evidence_error, grounding, materials,
                                 parent, preserve, require, verify_old)

RECORD = Path(__file__).resolve().parents[1]/'docs/evidence/pt11/curriculum11n.json'


def lineage(seed, parents=None, records=None):
    row = json.loads(RECORD.read_text(encoding='utf-8'))['rows'][seed-1701]
    require(row['seed'] == seed, 'wrong PT11N predecessor')
    base, ancestor = parent(seed-60, parents)
    require(row['parent'] == ancestor.receipt, 'wrong PT11M predecessor')
    prior = row['arms']['active']
    stream = prior['stream']
    end = prior['phases'][-1]
    if records:
        payload = (records/f'{seed}-active-3.json').read_text(encoding='utf-8')
    else:
        p = Pupil(ancestor, stream, 'active', grounding(seed))
        plan = materials(seed)[0]['linked']
        for j in range(0, 100, 25):
            group = plan[j:j+25]
            advance(p, group, evidence_error(group, p.meanings))
            require(p.save()[1] == prior['phases'][j//25]['receipt'], 'PT11N drift')
        payload = p.save()[0]
    active = Pupil.restore(ancestor, stream, 'active', payload, end['receipt'])
    return base, ancestor, active, end
