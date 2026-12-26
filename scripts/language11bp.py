"""Targeted correction, later independent learning and selective withdrawal."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from transfer11bo import successor, Adviser, TABLE
from vibeweights.bridge11bn import canonical
from vibeweights.sources11bo import SourceBook
from vibeweights.usage11bp import words

INPUTS = [('fr', 'Un aigle plane près du fer.'),
          ('it', 'Vedo volare una grande AQUILA.'),
          ('fr', 'Hier, cet aigle a survolé le xylophonor.'),
          ('fr', 'Je ferai fondre le fer demain.')]
WORKER = """
import json, sys
sys.path.insert(0, '.')
from context11bo import Adviser, Filter
from sources11bo import SourceBook
from strategy11bo import Rule
from bridge11bn import canonical
from usage11bp import words
g, rule, model, state, inputs = json.load(sys.stdin)
a = Adviser(g, Rule.load(bytes.fromhex(rule)), Filter.load(canonical(model)))
b = SourceBook.restore(g, canonical(state))
def probe():
    return [[a.read(b, k) for k in sorted(a.b.nodes)],
            [words(a, b, lang, text) for lang, text in inputs]]
before = probe()
b.forget('eneagle', 'A', b.revision)
sys.stdout.buffer.write(canonical([before, probe(), json.loads(b.snapshot())]))
"""


def isolated(graph, rule, model, book):
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        for name in ('bridge11bn', 'context11bo', 'strategy11bo', 'sources11bo', 'usage11bp'):
            shutil.copyfile(Path(__file__).resolve().parents[1]/'src/vibeweights'/(name+'.py'),
                            folder/(name+'.py'))
        data = canonical([graph, rule.encode().hex(), json.loads(model.encode()),
                          json.loads(book.snapshot()), INPUTS])
        proc = subprocess.run([sys.executable, '-ISB', '-c', WORKER], input=data, cwd=folder,
                              capture_output=True, check=True, timeout=30)
        return json.loads(proc.stdout)


def run():
    graphs, rule, model = successor()
    graph = graphs['100']
    adviser = Adviser(graph, rule, model)
    book = SourceBook(graph)
    keys = sorted(adviser.b.nodes)

    def read(b):
        return [adviser.read(b, k) for k in keys]

    def targets(b):
        return [adviser.read(b, k)['candidate'] for k in ('fraigle', 'itaquila', 'frfer')]

    stages = [targets(book)]
    book.teach('eneagle', 'A', 'deFalke', 0)
    stages.append(targets(book))
    book.teach('eneagle', 'A', 'deAdler', 1)
    stages.append(targets(book))
    book.teach('eniron', 'B', 'deEisen', 2)
    stages.append(targets(book))
    before, after, final = isolated(graph, rule, model, book)
    control = SourceBook(graph)
    control.teach('eniron', 'B', 'deEisen', 0)
    restored = SourceBook.restore(graph, canonical(final))
    stages.append(targets(restored))
    if (stages != [[None, None, None], ['deFalke', 'deFalke', None],
                   ['deAdler', 'deAdler', None], ['deAdler', 'deAdler', 'deEisen'],
                   [None, None, 'deEisen']] or before[0] != read(book) or after[0] != read(control)
            or final['state']['entries'] != json.loads(control.snapshot())['state']['entries']
            or restored.revision != 4):
        raise AssertionError('restart or selective withdrawal failed')
    for b, observed in ((book, before), (control, after)):
        if canonical(observed[1]) != canonical([words(adviser, b, *pair) for pair in INPUTS]):
            raise AssertionError('sentence reading mismatch')
    return dict(table=TABLE, stages=stages, inputs=INPUTS, before=before[1], after=after[1],
                paid_reports=3, keys_checked=len(keys), before_sha=sha256(canonical(before[0])).hexdigest(),
                control_sha=sha256(canonical(after[0])).hexdigest(), revision=restored.revision)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    report = run()
    with args.out.open('xb') as out:
        out.write(canonical(report)+b'\n')
