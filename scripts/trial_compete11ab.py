"""Common-test comparison of private competing explanations and questions."""
import json
from time import perf_counter
import numpy as np
from lineage11ab import main, protected, digest, encode, compare, require, memory_kib
from trial_factors11aa import (prepare, train, labels, sample, WORLDS, start, fit, choose,
                               tokenize, CONTEXTS, VERBS, TRAIN_FORMS, TEST_FORM)
from vibeweights.compete11ab import shortlist, dream, soft_dream, evidence_loss


def experiment(seed, base, law, mirrored=False):
    rng = np.random.default_rng([seed, 141])
    i, j = rng.permutation(4), rng.permutation(4)
    seen = [(c, w) for c in range(4) for w in range(4) if (i[c] < 2) == (j[w] < 2)]
    # The original bridge rule starts from the component containing the first edge.
    component = i[seen[0][0]] < 2
    bridge_options = [(c, w) for c in range(4) for w in range(4)
                      if (i[c] < 2) == component and (j[w] < 2) != component]
    unknown = [(c, w) for c in range(4) for w in range(4) if (c, w) not in seen]
    # A bridge candidate is placed into the pool before any answers are inspected.
    bridge = bridge_options[int(rng.integers(len(bridge_options)))]
    rest = [p for p in unknown if p != bridge]
    order = rng.permutation(len(rest))
    pool = [bridge] + [rest[k] for k in order[:3]]
    held = [p for p in unknown if p not in pool]
    require(len(set(pool)) == len(held) == 4 and not set(pool) & set(held), 'test leakage')
    vocab = ({v:k for k, v in enumerate(CONTEXTS)}, {v:k for k, v in enumerate(VERBS)})
    def tokens(pair, form=TRAIN_FORMS[0]):
        c, w = pair
        return tokenize(form.format(context=CONTEXTS[c], verb=VERBS[w]), vocab)
    def answers(pair, source):
        c, w = tokens(pair)
        x = np.asarray(sample(f'aa/bridge/{seed}/{source}', 'train', 128), float)
        p = np.clip(base.predict(x), .02, .98)
        y = labels(x, WORLDS[law[pair]])[:, 0]
        return np.column_stack((np.full(128, c), np.full(128, w), np.where(y[:,None], p, 1-p)))
    initial = np.vstack([answers(pair, k) for k, pair in enumerate(seen)])
    def columns(rows):
        return rows[:,0].astype(int), rows[:,1].astype(int), rows[:,2:]
    def learn(rows, state, steps=384):
        return fit(state, *columns(rows), steps)
    # Independently fitted hypotheses, paired with exact component-sign twins.
    inits, candidates = [], []
    for k in range(4):
        init = start('shared', 4, 4, [seed, 142, k])
        if mirrored:
            for vals, groups in zip(init['arrays'], (i, j)):
                for n in range(4):
                    if groups[n] < 2:
                        vals[n][0] *= -1
        trained = learn(initial, init)
        twin = json.loads(encode(trained))
        for vals, groups in zip(twin['arrays'], (i, j)):
            for n in range(4):
                if groups[n] < 2:
                    vals[n][0] *= -1
        inits.append(init)
        candidates.extend([trained, twin])
    models, losses = shortlist(candidates, *columns(initial))
    question, disagreements = dream(models, pool, rng.permutation(len(pool)).tolist())
    hard_ties = disagreements.count(max(disagreements))
    soft_rng = np.random.default_rng([seed, 11631])
    soft_question, variances, soft_ties = soft_dream(
        models, pool, soft_rng.permutation(len(pool)).tolist())
    random_question = pool[int(rng.integers(len(pool)))]
    repeat = seen[int(rng.integers(len(seen)))]
    questions = dict(dream=question, soft=soft_question, bridge=bridge, random=random_question, repeat=repeat)
    scores = {'before': sum(int(choose(candidates[0], *tokens(pair, TEST_FORM)) == law[pair])
                            for pair in held)}
    states, selection = {}, {}
    # The incumbent and the selected alternative depend only on available evidence.
    initial_losses = [evidence_loss(m, *columns(initial)) for m in models]
    incumbent = min(range(len(models)), key=lambda k: initial_losses[k])
    def held_score(model):
        return sum(int(choose(model, *tokens(p, TEST_FORM)) == law[p]) for p in held)
    for name, pair in questions.items():
        data = np.vstack((initial, answers(pair, 'follow')))
        next_losses = [evidence_loss(m, *columns(data)) for m in models]
        chosen = min(range(len(models)), key=lambda k: next_losses[k])
        selection[name] = dict(keep=held_score(models[incumbent]),
                               reselect=held_score(models[chosen]),
                               incumbent=incumbent, selected=chosen,
                               changed=chosen != incumbent)
        model = learn(data, inits[0])
        partial = json.loads(encode(learn(data, inits[0], 192)))
        require(learn(data, partial) == model, 'restart')
        # Removing the entire new source restores the pre-question state.
        clean_mid = json.loads(encode(learn(initial, inits[0], 192)))
        require(learn(initial, clean_mid) == candidates[0], 'withdrawal')
        scores[name] = sum(int(choose(model, *tokens(p, TEST_FORM)) == law[p]) for p in held)
        states[name] = model
    return dict(scores=scores, questions=questions, pool=pool, held=held,
                competing=len(models), candidate_losses=losses, disagreement=disagreements,
                soft_variance=variances, ties=dict(dream=hard_ties, soft=soft_ties),
                selection=selection,
                answers_per_question=128, initial_answers=len(initial),
                candidate_fits=4, training_steps=384, states=digest(states))


def run(seed, folder):
    t = perf_counter()
    with protected(seed, folder) as (live, _, _, _, proof):
        base = train(seed, prepare(seed, live.open.model), 'binary')[1]
        before = digest(base.state())
        context = np.random.default_rng([seed, 11630]).permutation(4)
        law = (context[:,None] % 2) ^ (np.arange(4)[None,:] % 2)
        random = np.random.default_rng([seed, 131]).integers(0, 2, (4, 4))
        arms = dict(structured=experiment(seed, base, law), random=experiment(seed, base, random))
        for name, table in [('structured', law), ('random', random)]:
            twin = experiment(seed, base, table, mirrored=True)
            require(twin['pool'] == arms[name]['pool'] and twin['held'] == arms[name]['held']
                    and all(twin['scores'][m] + arms[name]['scores'][m] == 4
                            for m in ('before', 'repeat')), 'symmetry control')
            arms[name+'_mirror'] = twin
        require(before == digest(base.state()), 'prior changed')
        proof.update(restart=True, withdrawal=True)
    return dict(seed=seed, arms=arms, proof=proof), dict(seconds=perf_counter()-t, peak_kib=memory_kib())


def contrasts(rows):
    out = {f'{w}/dream-{m}': compare(rows, lambda r:
            r['arms'][w]['scores']['dream']-r['arms'][w]['scores'][m])
            for w in ('structured','random','structured_mirror','random_mirror')
            for m in ('before','bridge','random','repeat')}
    out.update({f'{w}/paired-dream-{m}': compare(rows, lambda r:
                sum(r['arms'][a]['scores']['dream']-r['arms'][a]['scores'][m]
                    for a in (w, w+'_mirror')))
                for w in ('structured', 'random')
                for m in ('before', 'bridge', 'random', 'repeat')})
    out.update({f'{w}/soft-{m}': compare(rows, lambda r:
                r['arms'][w]['scores']['soft']-r['arms'][w]['scores'][m])
                for w in ('structured','random','structured_mirror','random_mirror')
                for m in ('dream','before','bridge','random','repeat')})
    out.update({f'{w}/paired-soft-{m}': compare(rows, lambda r:
                sum(r['arms'][a]['scores']['soft']-r['arms'][a]['scores'][m]
                    for a in (w, w+'_mirror')))
                for w in ('structured','random')
                for m in ('dream','before','bridge','random','repeat')})
    return out


if __name__ == '__main__':
    main(run, contrasts)
