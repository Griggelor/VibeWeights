"""Independent follow-up to the offline run. Local questioning throughout."""
import confirm64 as b
from confirm64 import study,c,worlds64,HERE,START
from vibeweights.dream_team import improve,predict_team
from vibeweights.dream_cycle import _local


def measure(training,testing,bank,seed):
    learned = improve(training,bank,seed)
    random = improve(training,bank,seed,random_replacement=True)
    arms = [('learn',learned['proposed'],bank),('fixed',START,bank),
            ('random',random['proposed'],bank),('empty',learned['proposed'],{})]
    rows = []
    exported = []
    for i,(history,mask) in enumerate(testing):
        choices = {}
        for n in (16,24):
            choices['local'+str(n)] = _local(history.pool,history.rows[:n])
            for name,pop,prior in arms:
                choices[name+str(n)],_ = predict_team(history,prior,seed+i,pop,n)
            arm = 'fixed' if learned['released']==START else 'learn'
            choices['released'+str(n)] = choices[arm+str(n)]
        if choices['local24']!=mask:
            raise ValueError('unmatched control')
        rows.append(dict(heads=choices,queries=list(dict(history.rows))))
        exported.extend(choices.values())
    return dict(learned=learned,random=random,rows=rows),exported


def main():
    import challenge64
    training = [item for item,_ in b.archive(worlds64.cases('learn'))]
    bank = c.memories()
    data = challenge64.cases()
    testing = b.archive(data)
    plans = [measure(training,testing,bank,s) for s in study.SEEDS]
    for seed,(plan,export) in zip(study.SEEDS,plans,strict=True):
        study.save(HERE/f'team{seed}.json',b.score(plan,export,data))


if __name__=='__main__':
    main()
