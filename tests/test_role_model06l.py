import unittest

from vibeweights.lesson_de import Lesson
from vibeweights.role_model06l import RoleModel


# Artificial, individually confirmed examples; their names carry no role signal.
EXAMPLES = [
    ('In Atlas trägt Paket Birke das Zeichen Koralle.', Lesson('teach', 'Atlas', 'sign', 'Birke', 'Koralle')),
    ('Paket Dattel trägt in Eiche das Zeichen Flieder.', Lesson('teach', 'Eiche', 'sign', 'Dattel', 'Flieder')),
    ('In Garten hat Tier Hummel das Futter Iris.', Lesson('teach', 'Garten', 'food', 'Hummel', 'Iris')),
    ('Tier Jasmin hat in Komet das Futter Linde.', Lesson('teach', 'Komet', 'food', 'Jasmin', 'Linde')),
    ('Welches Zeichen trägt Paket Mango in Nebel?', Lesson('ask', 'Nebel', 'sign', 'Mango')),
    ('In Oase: Welches Zeichen trägt Paket Palme?', Lesson('ask', 'Oase', 'sign', 'Palme')),
    ('Was frisst Tier Quitte in Riese?', Lesson('ask', 'Riese', 'food', 'Quitte')),
    ('In Sonne: Was frisst Tier Tulpe?', Lesson('ask', 'Sonne', 'food', 'Tulpe')),
]


class TestRoleModel(unittest.TestCase):
    def test_learns_and_generalizes_to_new_names_and_cold_model(self):
        model = RoleModel.fit(EXAMPLES)
        fresh = RoleModel.loads(model.dumps())
        trials = [
            ('In Ulme trägt Paket Veilchen das Zeichen Wolke.', Lesson('teach', 'Ulme', 'sign', 'Veilchen', 'Wolke')),
            ('Tier Yacht hat in Zeder das Futter Apfel.', Lesson('teach', 'Zeder', 'food', 'Yacht', 'Apfel')),
            ('Welches Zeichen trägt Paket Wolke in Ulme?', Lesson('ask', 'Ulme', 'sign', 'Wolke')),
            ('In Ulme: Was frisst Tier Apfel?', Lesson('ask', 'Ulme', 'food', 'Apfel')),
        ]
        for sentence, expected in trials:
            assert model.predict(sentence) == expected
            assert fresh.predict(sentence) == expected
        assert fresh.dumps() == model.dumps()
        assert b'Atlas' not in model.dumps()
        assert b'Birke' not in model.dumps()


    def test_training_requires_unique_occurrences_and_distinct_names(self):
        with self.assertRaises(ValueError):
            RoleModel.fit([('In Atlas trägt Paket Atlas das Zeichen Koralle.',
                            Lesson('teach', 'Atlas', 'sign', 'Atlas', 'Koralle'))])
        with self.assertRaises(ValueError):
            RoleModel.fit([('In Atlas trägt Paket Birke das Zeichen Birke.',
                            Lesson('teach', 'Atlas', 'sign', 'Birke', 'Koralle'))])
        with self.assertRaises(ValueError):
            RoleModel.fit([])


    def test_bad_input_and_not_enough_name_candidates(self):
        model = RoleModel.fit(EXAMPLES)
        assert model.predict('') is None
        assert model.predict('In Atlas nicht Paket Birke.') is None
        assert model.predict(None) is None
        with self.assertRaises(ValueError):
            RoleModel.loads(b'not json')
