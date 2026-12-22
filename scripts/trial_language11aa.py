"""PT11AA point 5: language, method choice, questioning and transfer."""
import json
import re
from time import perf_counter
import numpy as np
from lineage11aa import compare, digest, encode, main, memory_kib, protected, require
from trial_method11w import prepare, train, sample
from trial_collision11y import labels
from vibeweights.language11aa import Student, SentenceStudent, answer_with_question, question

WORLDS = ('floor', 'mirror')
LESSONS = 80


def curriculum(seed):
    rng = np.random.default_rng([seed, 11611])
    # The host alone owns meanings. Same ambiguous token reverses in paired contexts.
    contexts = list(rng.permutation(4))
    ambiguous = list(rng.permutation(['biegen', 'halten', 'wenden', 'sichern']))
    private = list(rng.permutation(['Grenze', 'Unterkante', 'Spiegel', 'Rücklauf',
                                   'Anschlag', 'Boden', 'Wand', 'Umkehr']))
    lessons = []
    for i in range(LESSONS):
        c = contexts[i % 4]
        method = (i // 4 + i % 4) % 2
        # First two tokens form a previously untrained combination at examination.
        term = private[method * 4 + c]
        # Paired contexts reverse the ambiguous token's method.
        shared = ambiguous[((method ^ (c % 2)) * 2)]
        lessons.append(dict(context=int(c), method=int(method), words=[str(shared), str(term)]))
    return lessons


def stage(seed, base, lessons, omit=None, stop=None, state=None):
    student = Student(state)
    events = []
    begin = 0 if state is None else LESSONS // 2
    for i in range(begin, len(lessons) if stop is None else stop):
        e = lessons[i]
        if i == omit:
            continue
        # Record the prediction before this lesson supplies either component.
        prior = student.choose(e['context'], e['words'])
        # Each component is confirmed separately; their combination is held out.
        for token in e['words']:
            student.observe(e['context'], [token], e['method'])
        events.append([i, prior, student.choose(e['context'], e['words'])])
    return student, events


def metrics(seed, base, student, lessons):
    rng = np.random.default_rng([seed, 11612])
    out = {k: dict(total=0, correct=0, abstain=0, wrong=0) for k in
           ('fact', 'method', 'new_combination', 'missing', 'swapped', 'single_missing', 'single_swapped', 'unknown', 'question', 'question_random')}
    qcost = 0
    for i, e in enumerate(lessons):
        c, w, method = e['context'], e['words'], e['method']
        x = np.asarray(sample(f'aa/language/{seed}/{i}', 'boundary', 48), float)
        p = base.predict(x)[:, :2] >= .5
        actual = np.column_stack([labels(x, world)[:, 0] for world in WORLDS]).astype(bool)
        pool, test = p[:16], p[16:]
        truth_pool, truth_test = actual[:16], actual[16:]
        def add(name, pred, target):
            v = out[name]; v['total'] += 1
            if pred is None: v['abstain'] += 1
            elif pred == target: v['correct'] += 1
            else: v['wrong'] += 1
        add('fact', student.choose(c, [w[1]]), method)
        choice = student.choose(c, w)
        add('method', choice, method)
        for j in range(len(test)):
            add('new_combination', None if choice is None else bool(test[j, choice]), bool(truth_test[j, method]))
        add('missing', student.choose(None, w), method)
        add('single_missing', student.choose(None, [w[0]]), method)
        add('single_swapped', student.choose((c+1) % 4, [w[0]]), method)
        # Context swap is evaluated against the ORIGINAL meaning, to expose damage;
        # it is not interpreted as a valid fact about the swapped context.
        add('swapped', student.choose((c+1) % 4, w), method)
        add('unknown', student.choose(c, ['unbekannt-'+str(i)]), method)
        q = question(pool)
        if q is not None:
            qcost += 1
            chosen, _ = answer_with_question(student, c, w, pool, truth_pool[q, method])
            random_idx = int(rng.integers(len(pool)))
            # Equal answer cost: random can be uninformative.
            candidates = np.flatnonzero(pool[random_idx] == truth_pool[random_idx, method])
            random_choice = int(candidates[0]) if len(candidates) == 1 else choice
            add('question', chosen, method)
            add('question_random', random_choice, method)
    return out, qcost



CONTEXTS = ('Werkstatt', 'Garten', 'Küche', 'Atelier')
VERBS = ('halte', 'spiegele', 'wende', 'begrenze')
TRAIN_FORMS = ('{context}. Bitte {verb}.', 'Bitte {verb}. Ort: {context}.')
TEST_FORM = 'Für {context}: bitte {verb}.'



def read_sentence(text):
    """Fixed controlled grammar: identify the named context and content words."""
    tokens = re.findall(r"[a-zäöüß]+", text.lower())
    context = next((c for c in CONTEXTS if c.lower() in tokens), None)
    grammar = {'bitte', 'im', 'sollst', 'du', 'für', 'der', 'dem', 'ort'}
    words = [t for t in tokens if t not in grammar and t not in {c.lower() for c in CONTEXTS}]
    return context, words

def sentence_course(seed, base, stop=64, start=None, omit=None):
    """The diagonal context/verb combinations never enter this course."""
    student = SentenceStudent(start)
    begin = 0 if start is None else 32
    rng = np.random.default_rng([seed, 11630])
    pairs = [(c, v) for c in range(4) for v in range(4) if c != v]
    permutation = rng.permutation(4)
    for i in range(begin, stop):
        c, v = pairs[i % len(pairs)]
        # All demonstrations of one designated source can be removed.
        if omit is not None and i == omit:
            continue
        text = TRAIN_FORMS[i % len(TRAIN_FORMS)].format(context=CONTEXTS[c], verb=VERBS[v])
        context, words = read_sentence(text)
        method = int((permutation[c] % 2) ^ (v % 2))
        x = np.asarray(sample(f'aa/sentence/{seed}/learn/{i}', 'train', 16), float)
        forecasts = base.predict(x)[:, :2]
        target = labels(x, WORLDS[method])[:, 0]
        for p, y in zip(forecasts, target):
            student.observe(context, words, p, bool(y))
    return student


def sentence_exam(seed, base, student):
    names = ('known_form', 'new_form', 'new_context_combination', 'unseen_word',
             'missing_context', 'swapped_context', 'application', 'question_targeted', 'question_random')
    results = {k: dict(total=0, correct=0, wrong=0, abstain=0) for k in names}
    rng = np.random.default_rng([seed, 11630])
    permutation = rng.permutation(4)
    random = np.random.default_rng([seed, 11631])
    questions = 0
    def add(name, choice, method):
        r = results[name]; r['total'] += 1
        if choice is None: r['abstain'] += 1
        elif choice == method: r['correct'] += 1
        else: r['wrong'] += 1
    for c in range(4):
        for v in range(4):
            context, verb = CONTEXTS[c], VERBS[v]
            method = int((permutation[c] % 2) ^ (v % 2))
            # Surface templates are rendered for audit; model receives their
            # content words, never the hidden method or a template identifier.
            known = TRAIN_FORMS[0].format(context=context, verb=verb)
            new = TEST_FORM.format(context=context, verb=verb)
            known_context, known_words = read_sentence(known)
            new_context, new_words = read_sentence(new)
            choice = student.choose(new_context, new_words)
            if c != v:
                add('known_form', student.choose(known_context, known_words), method)
                add('new_form', choice, method)
            else:
                add('new_context_combination', choice, method)
            add('unseen_word', student.choose(context, ['umlenke']), method)
            add('missing_context', student.choose(None, [verb]), method)
            swapped = CONTEXTS[(c+1) % 4]
            add('swapped_context', student.choose(swapped, [verb]), method)
            # Fresh cases test execution independently of choice accuracy.
            held = np.asarray(sample(f'aa/sentence/{seed}/exam/{c}/{v}', 'boundary', 32), float)
            forecasts = base.predict(held)[:, :2] >= .5
            correct_answers = labels(held, WORLDS[method])[:, 0].astype(bool)
            for pred, target in zip(forecasts, correct_answers):
                add('application', None if choice is None else bool(pred[choice]), bool(target))
            # Both question policies start with the same missing-context sentence,
            # which is necessarily ambiguous. The answer is withheld until selection.
            require(student.choose(None, new_words) is None, 'expected ambiguity')
            x = np.asarray(sample(f'aa/sentence/{seed}/questions/{c}/{v}', 'probe', 32), float)
            pred = base.predict(x)[:, :2] >= .5
            q = question(pred)
            if q is None:
                continue
            rand = int(random.integers(len(x)))
            answers = labels(x, WORLDS[method])[:, 0].astype(bool)
            def resolve(idx):
                matches = np.flatnonzero(pred[idx] == answers[idx])
                return int(matches[0]) if len(matches) == 1 else None
            add('question_targeted', resolve(q), method)
            add('question_random', resolve(rand), method)
            questions += 1
    return results, questions

def run(seed, folder):
    started = perf_counter()
    with protected(seed, folder) as (live, _, _, _, proof):
        base = train(seed, prepare(seed, live.open.model), 'binary')[1]
        before = digest(base.state())
        lessons = curriculum(seed)
        student, events = stage(seed, base, lessons)
        part, _ = stage(seed, base, lessons, stop=LESSONS//2)
        restored, _ = stage(seed, base, lessons, state=json.loads(encode(part.state())))
        require(restored.state() == student.state(), 'restart')
        withdrawn, ev1 = stage(seed, base, lessons, omit=0)
        clean, ev2 = stage(seed, base, lessons[1:])
        require(withdrawn.state() == clean.state(), 'withdrawal')
        require(before == digest(base.state()), 'prior changed')
        proof.update(restart=True, withdrawal=True)
        scores, questions = metrics(seed, base, student, lessons)
        sentence = sentence_course(seed, base)
        sentence_half = sentence_course(seed, base, stop=32)
        sentence_restart = sentence_course(seed, base, start=json.loads(encode(sentence_half.state())))
        require(sentence.state() == sentence_restart.state(), 'sentence restart')
        revised = sentence_course(seed, base, omit=0)
        # Independently replay the remaining source events, including all updates.
        revised_half = sentence_course(seed, base, stop=32, omit=0)
        clean = sentence_course(seed, base, start=json.loads(encode(revised_half.state())), omit=0)
        require(revised.state() == clean.state() and revised.state() != sentence.state(), 'sentence withdrawal')
        proof.update(sentence_restart=True, sentence_withdrawal=True)
        sentence_scores, sentence_questions = sentence_exam(seed, base, sentence)
        require(before == digest(base.state()), 'prior changed by sentence course')
        row = dict(seed=seed, proof=proof, scores=scores, lessons=LESSONS,
                   confirmations=LESSONS*2, questions=questions, associations=len(student.counts),
                   state_digest=digest(student.state()), events=events,
                   withdrawal_digest=digest(withdrawn.state()),
                   sentences=dict(scores=sentence_scores, questions=sentence_questions,
                                  answers=64*16, parameters=len(sentence.weights),
                                  state_digest=digest(sentence.state()),
                                  withdrawal_digest=digest(revised.state())))
    return row, dict(seconds=perf_counter()-started, peak_kib=memory_kib())


def contrasts(rows):
    results = {f'{a}-{b}': compare(rows, lambda r: r['scores'][a]['correct']-r['scores'][b]['correct'])
               for a,b in [('method','missing'), ('method','swapped'), ('question','question_random')]}
    results['sentences/question_targeted-question_random'] = compare(rows, lambda r:
        r['sentences']['scores']['question_targeted']['correct']-
        r['sentences']['scores']['question_random']['correct'])
    return results


if __name__ == '__main__':
    main(run, contrasts)
