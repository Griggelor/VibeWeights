"""Retrospective probe of a known defect. Never used by the frozen trials."""
import json
import runpy
import diagnose64 as d
from vibeweights.dream_revision import review


def run():
    data = d.read(d.HERE/'diagnose64.json')
    old = data['n63']['mask']
    keys = d.read(d.OLD/'result.json')['rows'][4]['lessons']['63']
    judge = runpy.run_path(str(d.OLD/'judge63.py'))['truth']
    a,b,exam = runpy.run_path(str(d.OLD/'fresh63.py'))['split']()
    if not set(keys)<=set(a+b) or len(set(keys))!=24:
        raise ValueError('invalid N63 trace')
    rows = [(x,judge(4,x)) for x in keys[:20]]
    result = review(old,rows)
    cold = d.study.c.cold([old,result.proposal])
    hits = [sum(out[int(x,2)]==judge(4,x) for x in exam) for out in cold]
    if hits[0]!=26 or set(result.wrong)!=set(data['n63']['fit_errors']):
        raise ValueError('different defect')
    print('Historical lesson',hits,result)
    # Use the same rule on every stored initial nominee from A, B and C.
    # This is not a new independent test. In C the ensemble replaces a nominee.
    import worlds64,transfer64,challenge64
    totals = {}
    for stem,series in [('seed',worlds64.cases('test')),('offline',transfer64.cases()),
                        ('team',challenge64.cases())]:
        counts = dict(cases=0,abstain=0,extra=0,gained=0,lost=0)
        for seed in d.study.SEEDS:
            s = d.read(d.HERE/f'{stem}{seed}.json')
            masks = []
            for row,(key,_,_,_,_,truth) in zip(s['rows'],series,strict=True):
                if row['key']!=key:
                    raise ValueError('misaligned rule')
                oldmask = row['heads']['imagined' if stem=='seed' else 'learn16']
                trace = row['attempts']['learn']['queries'] if stem=='seed' else row['queries']
                proposal = review(oldmask,[(x,truth(x)) for x in trace[:16]])
                counts['cases'] += 1
                counts['abstain'] += bool(proposal.conflicts)
                counts['extra'] += len(proposal.extrapolated)
                masks.extend([oldmask,proposal.proposal])
            cold = iter(d.study.c.cold(masks))
            for _,_,_,_,xs,truth in series:
                pair = next(cold),next(cold)
                for x in xs:
                    outcome = [out[int(x,2)]==truth(x) for out in pair]
                    counts['gained'] += outcome==[False,True]
                    counts['lost'] += outcome==[True,False]
        totals[stem] = counts
        print(stem,counts)
    return dict(observed=rows,original=old,review=vars(result),hits=hits,retrospective=totals)


if __name__=='__main__':
    d.study.save(d.HERE/'gap.json',run())
