"""Preserve original lexical bits, assess the cost of a question, and replay offline."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

import assign11dc as dc
from retain11dd import groups
from vibeweights import exact11de as de, native11cr as cr
from vibeweights.tensor11cn import parse_json


PREDICTIONS = {'DC': '584488ec8ca46294cbb6362661dc782cc3b9caffca1a8a8e784b8d4ddec4a13d',
               'DD': '503ff3281672c091f24839c437d840cb6e9ae53b72641280e7ae02e73199bfe7'}
ERRORS = {'DC': ["teamwork","affection","reputation","medicine"], 'DD': ["investigation","hospitality","crime"]}


def prepare(root, dest):
    if dest.resolve().is_relative_to(root.resolve()):
        raise ValueError('keep model outside source')
    dest.mkdir(parents=True, exist_ok=False)
    with cr.donor_files([root/cr.BACKBONE]) as source:
        lex = cr.Lexicon(root/cr.TOKENIZER, source)
        digest = de.export(lex, dc.fit(), dest/'relations.safetensors')
    (dest/'pin.txt').write_text(digest, encoding='ascii')


def assess(model, topics):
    unchanged = missing = resolved = false_source = 0
    for topic in topics:
        for rules, facts, query, gold, swap in dc.challenge(topic):
            choices = de.options(model.counts, rules, facts, query)
            if None in choices:
                missing += 1
            elif choices[0] == choices[1]:
                if choices[0] != gold:
                    raise ArithmeticError('invariant answer changed')
                unchanged += 1
            else:
                resolved += int(choices[int(swap)] == gold)
                false_source += int(choices[int(not swap)] != gold)
    if missing or not unchanged == resolved == false_source == 32*len(topics):
        raise ArithmeticError('unexpected question coverage')
    return dict(invariant=unchanged, untrained=missing, resolved_with_truth=resolved,
                errors_if_deceived=false_source)


def study(dest):
    digest = (dest/'pin.txt').read_text(encoding='ascii')
    with de.Exact(dest/'relations.safetensors', digest) as model:
        results = {}
        for label, (topics, words) in groups().items():
            before = model.payload
            lex = {w: model.vector(w) for w in words}
            n = sum(len(cr.encode_words(model.ranks, w)) for w in words)
            if model.payload-before != n*2176:
                raise ArithmeticError('unexpected vocabulary payload')
            base = dc.evaluate(model.counts, dc.cosine(lex), compact=model, topics=topics)
            if (base['predictions'] != PREDICTIONS[label] or base['mismatched'] != ERRORS[label]
                    or base['ties'] or model.payload-before != n*65*2176):
                raise ArithmeticError('decision drift or unexpected reads')
            results[label] = dict(metrics=base, rows_per_sweep=n, bytes_per_sweep=n*2176,
                                  request=assess(model, topics))
        if any(m in sys.modules for m in ('torch', 'mlx', 'transformers', 'mlx_vlm')):
            raise ArithmeticError('external runtime')
        return dict(sha256=digest, verified_bytes=model.source.hashed_bytes,
                    descriptor_bytes=model.metadata, tokens=len(model.ranks),
                    studies=results, payload_including_checks=model.payload)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', required=True, type=Path)
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument('--model-dir', type=Path)
    modes.add_argument('--run', action='store_true')
    modes.add_argument('--replay', action='store_true')
    args = parser.parse_args()
    if args.model_dir:
        prepare(args.model_dir, args.out)
        return
    report = study(args.out)
    file = args.out/'report.json'
    if args.replay:
        raw = file.read_bytes()
        if parse_json(raw) != report:
            raise ArithmeticError('restart drift')
        print('VWRESULT replay', sha256(raw).hexdigest())
    else:
        body = json.dumps(report, sort_keys=True, allow_nan=False, separators=(',', ':'))
        with file.open('xb') as f:
            f.write((body+'\n').encode())
        print('VWRESULT report', body)


if __name__ == '__main__':
    main()
