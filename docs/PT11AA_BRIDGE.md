# PT11AA · Eine fehlende Verbindung gezielt erfragen

22. Dezember 2026 · [Sprachvergleich](PT11AA_LANGUAGE.md)

Explorative lokale Anschlussprüfung nach den sieben Versuchen. Die geteilten Wort- und Kontextgewichte lösen 128 von 128 verdeckten Kombinationen in der strukturierten Welt und 65 von 128 bei unabhängigen Bedeutungen. In der bisherigen Aufgabe lassen sich alle Kontexte durch gemeinsame Wörter verbinden. Bleibt die neue Fähigkeit erhalten, wenn diese Voraussetzung entfällt?

Aus den Belegen zwei getrennte Gruppen von je zwei Kontexten und zwei Wörtern bilden. Den Schüler eine bisher fehlende Verbindung zwischen beiden Gruppen vorschlagen lassen. Die Wahl darf nur von bisher bestätigten Wort-Kontext-Paaren abhängen. Auf allen übrigen sieben unbekannten Paaren mit der Wiederholung eines bekannten Paares bei identischem Budget und dem Stand vor der Frage vergleichen. In der zufälligen Welt denselben Versuch wiederholen. Keine Übernahme in die Hauptmessung. Wiederaufnahme, Quellenentzug und Elternschutz mitprüfen.

## Auswertung und Reproduktion

[Ergebnisse je Linie](evidence/pt11/bridge11aa-local.json) · [Einordnung im Bericht](PT11AA_RESULTS.md)

Nach dem ersten Vergleich mit vielen Gleichständen wurde eine zusätzliche Kontrolle der Initialisierung ergänzt. Sie kehrt beide Vorzeichen einer Gruppe um. Das Produkt bleibt auf jedem bekannten Paar identisch. Die Vorhersagen auf unbekannten Paaren kehren sich vor neuem Unterricht um. Der erweiterte Lauf reproduzierte alle ursprünglichen Einzelwerte. Die beiden Starts je Linie gehören zusammen. Die Kombination liefert für den strukturierten Unterricht 337 von 448 richtigen Zuordnungen gegenüber 224 bei Wiederholung. Acht und neun Linien gewinnen, die übrigen liegen gleichauf. In der Zufallswelt sind es 235 gegenüber 224.

Der folgende lokale Zusatzversuch verwendet die im Hauptbericht rekonstruierten Eltern. Den Python-Block im dort erzeugten Ausgabeverzeichnis als bridge.py speichern. Die Umgebungsvariablen aus dem Hauptbericht beibehalten. Zwei unabhängige lokale Aufbauten ergaben dieselbe Datei. Der Zusatzversuch läuft getrennt vom GitHub-Workflow.

~~~bash
python "$out/bridge.py" "$out/parents" --workers 6 > "$out/bridge.json"
cmp "$out/bridge.json" docs/evidence/pt11/bridge11aa-local.json
~~~

~~~python
"""Private supplementary check. Identical tests and question costs across controls."""
from time import perf_counter
import json
import numpy as np
from lineage11aa import main, protected, digest, encode, compare, require, memory_kib
from trial_factors11aa import (prepare, train, labels, sample, WORLDS, start, fit, choose,
                               tokenize, CONTEXTS, VERBS, TRAIN_FORMS, TEST_FORM)


def ask(seen, rng):
    # Derive reachable contexts by following observed context-word edges.
    reach = set(seen[:1])
    while True:
        more = {(c, w) for c, w in seen if any(c == i or w == j for i, j in reach)}
        if more == reach:
            break
        reach = more
    possible = [(c, w) for c in sorted({i for i, _ in reach})
                for w in sorted({j for i, j in seen if (i, j) not in reach})]
    return possible[int(rng.integers(len(possible)))]


def experiment(seed, base, law, mirrored=False):
    rng = np.random.default_rng([seed, 141])
    i, j = rng.permutation(4), rng.permutation(4)
    seen = [(c, w) for c in range(4) for w in range(4) if (i[c] < 2) == (j[w] < 2)]
    vocab = ({v:k for k, v in enumerate(CONTEXTS)}, {v:k for k, v in enumerate(VERBS)})
    def tokens(pair, form):
        c, w = pair
        return tokenize(form.format(context=CONTEXTS[c], verb=VERBS[w]), vocab)
    bridge = ask([tokens(pair, TRAIN_FORMS[0]) for pair in seen], rng)
    repeat = seen[int(rng.integers(len(seen)))]
    held = [(c, w) for c in range(4) for w in range(4) if (c,w) not in seen+[bridge]]
    require(len(held) == 7, 'leaking question')
    def answers(pair, source):
        c, w = tokens(pair, TRAIN_FORMS[0])
        x = np.asarray(sample(f'aa/bridge/{seed}/{source}', 'train', 128), float)
        p = np.clip(base.predict(x), .02, .98)
        y = labels(x, WORLDS[law[c, w]])[:, 0]
        return np.column_stack((np.full(128, c), np.full(128, w), np.where(y[:,None], p, 1-p)))
    initial = np.vstack([answers(pair, k) for k, pair in enumerate(seen)])
    init = start('shared', 4, 4, [seed, 142])
    if mirrored:
        # Flip both factors of one disconnected component. Every known logit
        # stays fixed and the sign of each unobserved one is reversed.
        for vals, groups in zip(init['arrays'], (i, j)):
            for k in range(4):
                if groups[k] < 2:
                    vals[k][0] *= -1
    def learn(rows, state=init, steps=384):
        return fit(state, rows[:,0].astype(int), rows[:,1].astype(int), rows[:,2:], steps)
    models = dict(before=learn(initial))
    for mode, pair in [('bridge', bridge), ('repeat', repeat)]:
        data = np.vstack((initial, answers(pair, 'follow')))
        models[mode] = learn(data)
        mid = json.loads(encode(learn(data, steps=192)))
        require(learn(data, mid) == models[mode] and learn(data[:-128]) == models['before'],
                'recovery')
    return dict(bridge=bridge, repeat=repeat, state=digest(models),
                scores={m:sum(int(choose(model,*tokens(pair, TEST_FORM)) == law[pair])
                              for pair in held) for m, model in models.items()})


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
            twin = experiment(seed, base, table, True)
            original = arms[name]
            require(twin['bridge'] == original['bridge'] and twin['repeat'] == original['repeat']
                    and all(twin['scores'][m]+original['scores'][m] == 7 for m in ['before','repeat']),
                    'failed symmetry control')
            arms[name+'_mirror'] = twin
        require(before == digest(base.state()), 'prior changed')
        proof.update(restart=True, withdrawal=True)
    return dict(seed=seed, arms=arms, proof=proof), dict(seconds=perf_counter()-t, peak_kib=memory_kib())


def contrasts(rows):
    return {f'{w}/{m}':compare(rows, lambda r:r['arms'][w]['scores']['bridge']-
            r['arms'][w]['scores'][m]) for w in ('structured','random','structured_mirror','random_mirror') for m in ('before','repeat')}


if __name__ == '__main__':
    main(run, contrasts)
~~~
