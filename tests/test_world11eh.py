"""Independent context, scoped testimony and end-to-end binding checks."""
from dataclasses import replace
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from vibeweights.attribute11ea import Open
from vibeweights.reference11dz import Extension
from vibeweights.select11eb import Gate, Selector
from vibeweights.triad11du import Head, parse
from vibeweights.world11eh import Router, School, tokens


LESSONS = (('moss moss pine', 'hill'), ('moss tree', 'hill'), ('moss green', 'hill'),
           ('foam pine', 'sea'), ('foam blue', 'sea'))


def school():
    return School('lab', Router.fit(LESSONS), ('cook', 'pilot'), ('chef', 'guide'),
                  ('alice', 'bob', 'clay'))


class ContextTest(unittest.TestCase):
    def test_document_frequency_not_occurrences_or_majority(self):
        r = Router.fit(LESSONS)
        self.assertEqual(r, Router.fit(reversed(LESSONS)))
        self.assertEqual(r.weights, (('blue', 'sea', 1), ('foam', 'sea', 2),
                                     ('green', 'hill', 1), ('moss', 'hill', 3),
                                     ('tree', 'hill', 1)))
        for text, reason in ((None, 'missing'), ('', 'missing'), ('pine', 'unknown'),
                             ('green tree tree', 'unknown'), ('ash', 'unknown'),
                             ('foam moss moss', 'conflict'), ('not foam', 'operator'),
                             ('moss or foam', 'operator')):
            with self.subTest(text=text):
                self.assertEqual(r.route(text), (None, reason))
        self.assertEqual(r.route('pine', 1), (None, 'unknown'))
        self.assertEqual(r.route('blue moss'), ('hill', 'selected'))
        self.assertEqual(r.route('blue moss', 1), (None, 'conflict'))
        self.assertEqual(r.route('foam moss', 3), ('hill', 'selected'))
        self.assertEqual(r.route('foam moss', 4), (None, 'unknown'))
        self.assertEqual(r.route('foam green'), ('sea', 'selected'))

    def test_teaching_and_context_boundaries(self):
        for row in (('pine moss', 'sea'), ('not fern', 'hill'), ('fern', True),
                    ('tall', 'bad world'), ('', 'hill'), ('Moss', 'sea')):
            with self.subTest(row=row), self.assertRaises(ValueError):
                Router.fit(LESSONS+(row,))
        for text in ('x'*65, 'x '*1024+'x', ' foo', 'foo  bar', 'é', 'a\n', 1, []):
            with self.subTest(text=text), self.assertRaises(ValueError):
                school().router.route(text)
        self.assertEqual(tokens('x '*1023+'xy'), {'x', 'xy'})
        for threshold in (True, False, 0, -1, 1., None):
            with self.assertRaises(ValueError):
                school().router.route(None, threshold)

    def test_malformed_teaching_rows_are_not_pairs(self):
        for bad in (['ab', 'cd'], [{'moss': 1, 'hill': 2}, {'foam': 1, 'sea': 2}]):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                Router.fit(bad)

    def test_router_invariants(self):
        r = school().router
        for labels in (('sea',), ('sea', 'hill'), ('hill', 'hill'), ['hill', 'sea']):
            with self.assertRaises(ValueError):
                replace(r, labels=labels)
        for weights in ((), r.weights[::-1], r.weights+r.weights[-1:], (['a', 'sea', 2],),
                        (('a', 'sky', 2),), (('a', 'sea', True),), (('a', 'sea', 2.),),
                        (('a', 'sea', 0),), (('a', 'sea', 65537),)):
            with self.assertRaises(ValueError):
                replace(r, weights=weights)


class SchoolTest(unittest.TestCase):
    def test_conflicts_and_withdrawals_are_row_local(self):
        initial = school()
        state = initial
        for cue in ('chef', 'guide'):
            state = state.record('lab', 'hill', 'alice', cue, 9, 'cook')
            state = state.record('lab', 'sea', 'alice', cue, 1, 'pilot')
        base = state
        self.assertEqual(initial.history, ())
        self.assertEqual(base.matrix('hill').data, bytes([127, 0, 127, 0]))
        for cue in ('chef', 'guide'):
            state = state.record('lab', 'hill', 'bob', cue, 1, 'pilot')
        state = state.record('lab', 'hill', 'clay', 'chef', 1, 'cook')
        self.assertEqual(state.matrix('hill').data, bytes(4))  # Even two against one.
        state = state.record('lab', 'hill', 'bob', 'chef', 2, None)
        self.assertEqual(state.matrix('hill').data, bytes([127, 0, 0, 0]))
        state = state.record('lab', 'hill', 'alice', 'guide', 10, None)
        self.assertEqual(state.matrix('hill').data, bytes([127, 0, 0, 127]))
        state = state.record('lab', 'hill', 'bob', 'guide', 2, 'cook')
        self.assertEqual(state.matrix('hill'), base.matrix('hill'))
        self.assertEqual(state.matrix('sea').data, bytes([0, 127, 0, 127]))
        self.assertEqual(state.matrix(None).data, bytes(4))
        for rev in (1, 2):
            with self.assertRaises(ValueError):
                state.record('lab', 'hill', 'bob', 'chef', rev, 'pilot')

    def test_types_scope_and_revision_limits(self):
        s = school()
        valid = ['lab', 'hill', 'alice', 'chef', 1, 'cook']
        for pos, values in enumerate((('other', None), ('sky', []), ('other', False),
                                      ('cook', 1), (False, True, 0, -1, 1., '1', 2**64),
                                      ('chef', False, []))):
            for value in values:
                args = valid.copy()
                args[pos] = value
                with self.subTest(args=args), self.assertRaises(ValueError):
                    s.record(*args)
        with self.assertRaisesRegex(ValueError, 'school'):
            s.bind(None, 'other', 'moss')
        with self.assertRaises(ValueError):
            s.matrix('sky')
        s = s.record('lab', 'hill', 'alice', 'chef', 2**64-1, 'pilot')
        with self.assertRaises(ValueError):
            s.record(*valid)
        for bad in (dict(history=list(s.history)), dict(history=s.history*2),
                    dict(sources=('alice', 'alice')), dict(cues=('cook',)), dict(router=None)):
            with self.assertRaises(ValueError):
                replace(s, **bad)

    def test_source_inventory_boundary(self):
        names = tuple(f'src{i:04}' for i in range(4097))
        self.assertEqual(len(replace(school(), sources=names[:-1]).sources), 4096)
        with self.assertRaises(ValueError):
            replace(school(), sources=names)

    def test_reload_authentication_and_canonical_form(self):
        s = school().record('lab', 'sea', 'bob', 'chef', 7, 'pilot')
        s = s.record('lab', 'sea', 'bob', 'chef', 8, None)
        raw = s.pack()
        pin = sha256(raw).hexdigest()
        with TemporaryDirectory() as root:
            path = Path(root)/'school'
            path.write_bytes(raw)
            restored = School.load(path, pin)
            self.assertEqual(restored, s)
            with self.assertRaises(ValueError):
                restored.record('lab', 'sea', 'bob', 'chef', 7, 'pilot')
            link = path.with_suffix('.link')
            link.symlink_to(path)
            with self.assertRaises(ValueError):
                School.load(link, pin)
            # Reassign just the first lesson to another authorized source.
            changed = raw.replace(b'"bob"', b'"alice"', 1)
            path.write_bytes(changed)
            self.assertEqual(School.load(path, sha256(changed).hexdigest()).matrix('sea').data,
                             bytes([0, 127, 0, 0]))
            with self.assertRaisesRegex(ValueError, 'unverified'):
                School.load(path, pin)
            for field, value in (('schema', 'vw-eh-2'), ('other', True), ('history', {}),
                                 ('weights', ['abc']), ('sources', 'alice'),
                                 ('history', [['sea', 'bob', 'chef', True, 'pilot']]),
                                 ('history', json.loads(raw)['history'][::-1])):
                data = json.loads(raw)
                data[field] = value
                path.write_bytes(json.dumps(data, sort_keys=True, separators=(',', ':')).encode())
                with self.subTest(field=field), self.assertRaises(ValueError):
                    School.load(path, sha256(path.read_bytes()).hexdigest())
            for bad in (raw+b'\n', b'{"scope":"lab",'+raw[1:]):
                path.write_bytes(bad)
                with self.assertRaises(ValueError):
                    School.load(path, sha256(bad).hexdigest())

    def test_same_report_routes_to_distinct_people_or_abstains(self):
        base = Head((('index 0', 1., 0., 0.), ('index 1', 0., 1., 0.)), .25, True)
        roles = Head((('direct post near True', 1., 0., 0.),
                      ('direct post near single', 0., 1., 0.),
                      ('direct pre near True', 0., 1., 0.),
                      ('direct pre near single', 1., 0., 0.)), .25, True)
        ext = Extension(base, roles, (('former', 'latter', 'ordinal'),), 'linked')
        parent = Selector(Open(ext, parallel=True), Gate((('bias', 1.),)))
        s = school().record('lab', 'hill', 'alice', 'chef', 1, 'cook')
        s = s.record('lab', 'sea', 'alice', 'chef', 1, 'pilot')
        names = ('Emil', 'Lara', 'Omar')
        prefix = 'With Emil as the cook and Lara as the pilot '
        for tail, reverse in (('Omar greets the chef', False), ('the chef greets Omar', True)):
            frame = parse(prefix+tail, names)
            for context, who in (('moss', 'Emil'), ('foam', 'Lara'), ('foam moss', None),
                                 ('blue', None), ('not moss', None), (None, None)):
                event = ('Omar', 'greets', who)
                expected = ((event[::-1] if reverse else event), 'alias') if who else (None, 'unresolved')
                self.assertEqual(s.bind(parent, 'lab', context).infer(frame), expected)
