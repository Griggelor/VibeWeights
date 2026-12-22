"""Private method selection and utility of one optional observation."""
import numpy as np
from vibeweights.learning11ah import Methods, Query
from vibeweights.diagram11ah import follow
from diagram11ah import scene


def routing():
    sensors = {'flower':['Foto','Blume','Bild'], 'film':['Film','Video','Bewegung'],
               'both':['Paar','Kombination','Duo']}
    actions = {'name':['benenne','erkenne','bestimme'], 'path':['folge','gehe','verfolge'],
               'forecast':['prognostiziere','schätze','erwarte']}
    demos, held = [], []
    for c, nouns in sensors.items():
        for op, verbs in actions.items():
            if op == 'forecast' and c != 'film':
                continue
            for i, noun in enumerate(nouns):
                for j, verb in enumerate(verbs):
                    # Never demonstrate the joint path operation as a full command.
                    if (c == 'both' and op == 'path') or (i+j)%3 == 0:
                        held.append((f'Kontext {noun}. Bitte {verb} jetzt.', (c, op)))
                    else:
                        demos.append((f'{verb} {noun}', (c, op)))
    reader = Methods().fit(demos)
    inputs = {'flower','film','both','plan'}
    results = dict(total=len(held), chosen=0, exact=0, absent=0, conflict=0)
    for phrase, target in held:
        results['chosen'] += reader.choose(phrase, inputs) == target
        results['exact'] += reader.exact.get(phrase) == target
        results['absent'] += reader.choose(phrase, set()) is None
        results['conflict'] += reader.choose(phrase, inputs, contradictory=True) is None
    return reader, results, held


def plans():
    bank = []
    for i in range(24):
        im, letters, links, _ = scene(740301+i)
        branches = []
        for j in ('0','1'):
            path = [0]
            while True:
                successors = [b for a,b,c in links if a == path[-1] and c in (None, j)]
                if not successors:
                    break
                path.append(successors[0])
            observed = follow(im, letters[0], {letters[0]:j}).get('path')
            branches.append((observed, [letters[k] for k in path]))
        bank.append(branches)
    return bank


def applications(reader, held, bank, outputs, truth, groups):
    available = {'flower','film','both','plan'}
    results = {}
    for channel in ('flower','film','both'):
        prompts = [s for s, target in held if target == (channel,'path')]
        n = len(truth[channel]) if channel != 'both' else len(truth['film'])
        counts = dict(total=n, correct=0, missing=0, wrong_branch=0, routing=0, oracle=0)
        for i in range(n):
            choice = reader.choose(prompts[i%len(prompts)], available)
            image = bank[i%len(bank)]
            def bit(c, source):
                if c == 'both':
                    return bit('flower',source) ^ bit('film',source)
                return int(groups[c][source[c][i % len(source[c])]])
            target = bit(channel, truth)
            counts['oracle'] += image[target][0] == image[target][1]
            if choice is None or choice[1] != 'path':
                counts['missing'] += 1
                continue
            counts['routing'] += choice[0] == channel
            branch = bit(choice[0], outputs)
            counts['wrong_branch'] += branch != target
            counts['correct'] += image[branch][0] == image[target][1]
        results[channel] = counts
    return results


def episodes(values, predict, grouping):
    # Counterfactual providers are evaluated once for every strategy.
    views, labels, widths, contrast = values
    scores = [predict(v) for v in views.transpose(1,0,2)]
    outcomes, truth, contexts, simple = [], [], [], []
    for i,label in enumerate(labels):
        direct = int(grouping[scores[0][i].argmax()])
        second = int(grouping[scores[1][i].argmax()])
        earlier = int(grouping[scores[2][i].argmax()])
        confidence = float(np.max(scores[0][i]))
        for ambiguous in (False, True):
            for target in (0,1):
                guess = 0 if ambiguous else target
                outcomes.append([direct^guess, second^guess, earlier^guess, direct^target, -1])
                truth.append(int(grouping[label])^target)
                contexts.append((ambiguous, contrast[i] < 1., confidence > .75))
                simple.append(bool(widths[i]))
    return contexts, simple, np.array(outcomes), np.array(truth)


def help_test(cal, exam, predict, grouping, seed):
    c,w,observed,teacher = episodes(cal,predict,grouping)
    learned = Query().fit(c,observed,teacher)
    width = Query().fit(w,observed,teacher)
    c,w,options,truth = episodes(exam,predict,grouping)
    arms = {name:np.full(len(c), i) for i,name in enumerate(['direct','view','earlier','ask','abstain'])}
    arms['random'] = np.random.default_rng(seed).integers(0,5,len(c))
    arms['width'] = np.array([width.choose(k) for k in w])
    arms['learned'] = np.array([learned.choose(k) for k in c])
    result = {}
    base = options[:,0] == truth
    for name, ids in arms.items():
        chosen = np.arange(len(c)), ids
        answers = options[chosen]
        correct = answers == truth
        result[name] = dict(actions=np.bincount(ids,minlength=5).tolist(), hits=int(correct.sum()),
                            losses=int((base & ~correct).sum()), gains=int((~base & correct).sum()),
                            wrong=int(((answers != -1) & ~correct).sum()),
                            utility=round(float(learned.rewards(options, truth)[chosen].mean()),6))
    return dict(total=len(c), calibration=len(teacher), arms=result)
