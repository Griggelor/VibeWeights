"""Prüfung der Eingabegrenze und der zeitlichen Gegenproben."""
import sys
import unittest
from pathlib import Path
try:
    import numpy as np
except ImportError:
    np = None
else:
    from vibeweights.events11ag import Ablaufprognose, farborte, zeitmerkmale
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
    from events11ag import szene, fortsetzung, fortsetzungsbild, unterricht, pruefen


@unittest.skipIf(np is None, 'optionales NumPy fehlt')
class Ereignistests(unittest.TestCase):
    def test_gegenwelten_und_nachtraegliches_folgebild(self):
        clips, t = szene(20005, kamera=True)
        for clip in clips[1:]:
            np.testing.assert_array_equal(clips[0][0], clip[0])
            np.testing.assert_array_equal(clips[0][-1], clip[-1])
        self.assertFalse(np.array_equal(clips[1], clips[2]))
        for label, clip in enumerate(clips):
            folgebild = fortsetzungsbild(clip[-1], label)
            delta = farborte(folgebild[None])[0] - farborte(clip[-1:])[0]
            np.testing.assert_allclose(delta, fortsetzung(label), atol=1e-12)
        self.assertTrue(np.all(np.diff(t) > 0))

    def test_entwicklungsgegenproben(self):
        m = unterricht(20)
        normal = pruefen(m, 20000, 4)
        einzel = pruefen(m, 20000, 4, 'einzelbild')
        umgekehrt = pruefen(m, 20000, 4, 'umgekehrt')
        self.assertEqual(normal['richtig'], 16)
        self.assertEqual(einzel['richtig'], 4)
        self.assertEqual(umgekehrt['richtig'], 8)
        self.assertTrue(normal['gleiche_endbilder'])

    def test_zeit_encoder_und_eingabepruefung(self):
        clips, t = szene(20004)
        np.testing.assert_allclose(zeitmerkmale(clips[0], t), zeitmerkmale(clips[0], t * 7 + 4), atol=1e-12)
        self.assertFalse(np.allclose(zeitmerkmale(clips[1], t), zeitmerkmale(clips[2], t)))
        with self.assertRaises(ValueError):
            zeitmerkmale(clips[0], t[::-1])
        with self.assertRaises(ValueError):
            Ablaufprognose().vorhersagen(clips[0], t)
        with self.assertRaises(ValueError):
            farborte(np.zeros((1, 10, 10, 3)))
        # Der Bildencoder lässt sich ersetzen, ohne Szenenmetadaten zu erhalten.
        enc = lambda a: np.asarray(a).mean(axis=(1, 2))
        self.assertEqual(zeitmerkmale(clips[0], t, enc).shape, (51,))


if __name__ == '__main__':
    unittest.main()
