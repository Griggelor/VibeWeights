import unittest
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
try:
    import numpy as np
    import PIL
except ImportError:
    np = None
else:
    from PIL import Image
    from diagram11ah import scene
    from vibeweights import diagram11ah as reader


@unittest.skipIf(np is None, 'optional numeric and media dependencies')
class DiagramTests(unittest.TestCase):
    def test_components_and_both_branches(self):
        for seed in range(101, 109):
            image, labels, links, used = scene(seed)
            graph = reader.read_graph(image)
            self.assertEqual(set(graph.get('nodes', [])), {labels[i] for i in used})
            self.assertEqual({(e['source'], e['target'], e['condition']) for e in graph.get('edges', [])},
                             {(labels[a], labels[b], c) for a, b, c in links})
            for choice in ('0', '1'):
                path = [0]
                while True:
                    options = [b for a, b, c in links if a == path[-1] and (c is None or c == choice)]
                    if not options:
                        break
                    path.append(options[0])
                out = reader.follow(image, labels[0], {labels[0]: choice})
                self.assertEqual(out.get('path'), [labels[i] for i in path])

    def test_unreadable_node_and_condition_abstain(self):
        for fault in ('node', 'condition'):
            image, labels, _, _ = scene(201, fault)
            self.assertEqual(reader.follow(image, labels[0], {labels[0]: '0'})['status'], 'abstain')

    def test_missing_arrow_and_choice_abstain(self):
        image, labels, _, _ = scene(102)
        self.assertEqual(reader.follow(image, labels[0], {})['status'], 'abstain')
        pixels = np.array(image)
        pixels[np.all(pixels == reader.ARROW, axis=2)] = (255, 255, 255)
        self.assertEqual(reader.follow(Image.fromarray(pixels), labels[0], {labels[0]: '0'})['status'], 'abstain')

    def test_unknown_start_and_bad_image(self):
        image, labels, _, _ = scene(103)
        self.assertEqual(reader.follow(image, 'Z', {labels[0]: '0'})['status'], 'abstain')
        self.assertIn('error', reader.read_graph(np.zeros((10, 10), dtype=np.uint8)))


if __name__ == '__main__':
    unittest.main()
