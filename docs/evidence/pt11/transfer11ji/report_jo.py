"""Reconstruct changed answers and assignments. Run verify_jo.py before this report."""
import json
from pathlib import Path
import runpy
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
jo = runpy.run_path(str(HERE/'verify_jo.py'))
normalize, digest, products = (jo[k] for k in ('normalize','digest','products'))


def delta(candidate,reference,labels):
    return [int(np.count_nonzero(mask)) for mask in (
        candidate!=reference,
        (candidate==labels) & (reference!=labels),
        (candidate!=labels) & (reference==labels))]


def assignments(maps,layout):
    totals = [0]*4
    for links,original in zip(maps,layout,strict=True):
        for goal,slot in enumerate(links):
            totals[0] += slot >= 0 and original[slot]==goal
            totals[1] += slot >= 0 and original[goal]!=goal and original[slot]==goal
            totals[2] += slot >= 0 and original[goal]==goal and slot!=goal
            totals[3] += slot < 0
    return totals


def report(path):
    data = json.loads((HERE/'jo.json').read_bytes())
    groups = jo['distinct'](jo['corpus'](path))
    result = {}
    for school in data['schools']:
        seed = school['seed']
        stack,exam,labels,_ = jo['school_inputs'](groups,seed)
        sources = [normalize(stack[:,k:k+32].sum(axis=1)) for k in (0,32)]
        for stage,n in (('before',8),('after',24)):
            local = stack[:,64:64+n]
            own = normalize(local.sum(axis=1))
            linear = jo['ridge'](local)
            for case in school['cases']:
                shift = case['shift']
                group = result.setdefault(f'{shift}-{stage}',{})
                layout = [jo['rotations'](seed,j,shift) for j in (0,1)]
                offered = [rows[order] for rows,order in zip(sources,layout,strict=True)]
                heads = dict(own=own,mean=normalize(own+sum(offered)),ridge=linear)
                for method in ('stable','mutual'):
                    aligned = [jo['select'](rows,links) for rows,links in
                               zip(offered,case[stage]['assign'][method],strict=True)]
                    heads[method] = normalize(own+sum(aligned))
                predictions = {}
                for method,head in heads.items():
                    answers = products(exam,head).argmax(axis=1)
                    score = case[stage]['scores'][method]
                    if (digest(head)!=score['weights'] or digest(answers)!=score['answers']
                            or int((answers==labels).sum())!=score['hits']):
                        raise ValueError('different replayed decision')
                    predictions[method] = answers
                primary = predictions.pop('mutual')
                row = {key:delta(primary,reference,labels) for key,reference in predictions.items()}
                row['assignment'] = assignments(case[stage]['assign']['mutual'],layout)
                group[str(seed)] = row
    for group in result.values():
        group['sum'] = {key:list(map(sum,zip(*(r[key] for r in group.values()),strict=True)))
                        for key in next(iter(group.values()))}
    return dict(changes=['different','gained','lost'],
                assignment=['correct','recovered','damaged','missing'],groups=result)


if __name__ == '__main__':
    if len(sys.argv)!=2:
        raise SystemExit('usage: report_jo.py input_directory')
    print(jo['wire'](report(sys.argv[1])).decode())
