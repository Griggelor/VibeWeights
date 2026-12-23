"""Motion forecasting on disjoint actors, fully private continuation of AP."""
from film11aq import load
from continue11aq import SEEDS,recover,visual_cases,fingerprint,digest,require,Reflect
from study11aq import report,emit

if __name__=='__main__':
    raw = load()
    for seed in SEEDS:
        pupil,obj,_,proof = recover(seed)
        parts = visual_cases(pupil.net,raw)
        start = Reflect(seed,parts['train'][0].shape[1])
        report(seed,'video',start,parts,source=proof['seals'][-1])
        require(fingerprint(pupil)==proof['origin'] and digest(obj.save())==proof['seals'][-1],
                'changed private origin')

