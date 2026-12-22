"""File-based lessons use generated pixels and temporary local files exclusively."""
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

HAS_MEDIA = all(importlib.util.find_spec(m) is not None for m in ('PIL', 'numpy'))
if HAS_MEDIA:
    import numpy as np
    from PIL import Image
    from vibeweights.vision_media import decode, fit, save, load

CLI = Path(__file__).resolve().parents[1]/'scripts/visual_lesson.py'


@unittest.skipUnless(HAS_MEDIA, 'optional NumPy and Pillow')
class MediaTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)

    def test_jpeg_png_cli_new_source_and_reload(self):
        items = []
        for i, color in enumerate(('red', 'blue')):
            path = self.root/f'{i}.png'
            Image.new('RGB', (80, 60), color).save(path)
            items.append(dict(file=path.name, target=[1-i, i]))
        manifest = self.root/'examples.json'
        manifest.write_text(json.dumps(items))
        model = self.root/'state.npz'
        def cli(*args):
            return json.loads(subprocess.check_output([sys.executable, CLI, *args]))
        self.assertEqual(cli('train', manifest, model)['examples'], 2)
        self.assertTrue(cli('project', model, self.root/'0.png')['seen_file'])
        test = self.root/'new.jpg'
        Image.new('RGB', (60, 40), (210, 15, 25)).save(test)
        out = cli('project', model, test)
        self.assertFalse(out['seen_file'])
        self.assertGreater(out['scores'][0], out['scores'][1])
        self.assertEqual(out['observation']['frames'], 1)
        with self.assertRaises(FileExistsError):
            save(model, *load(model))
        with self.assertRaises(ValueError):
            decode(test, -1)

    @unittest.skipUnless(shutil.which('ffmpeg'), 'optional FFmpeg')
    def test_motion_in_encoded_files(self):
        def movie(name, reverse, height):
            p = self.root/name
            x = np.zeros((16, 48, 64, 3), dtype=np.uint8)
            for i, frame in enumerate(x):
                frame[height:height+10, 4+i*3:14+i*3] = 235
            if reverse:
                x = x[::-1]
            subprocess.run(['ffmpeg', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
                            '-s', '64x48', '-r', '8', '-i', 'pipe:0', '-c:v', 'mpeg4',
                            '-threads', '1', str(p)], input=x.tobytes(), check=True)
            return p
        items = [dict(file=movie(f'train{i}.mp4', i, 18), target=[1-i, i]) for i in range(2)]
        model, receipts = fit(items)
        self.assertEqual([r['frames'] for r in receipts], [16, 16])
        target = self.root/'video.npz'
        save(target, model, receipts)
        copy, records = load(target)
        self.assertEqual(records, receipts)
        for i in range(2):
            new = movie(f'unseen{i}.mp4', i, 20)
            f, info = decode(new)
            self.assertNotIn(info['sha256'], [r['sha256'] for r in records])
            self.assertEqual(copy.transform([f])[0].argmax(), i)
            np.testing.assert_array_equal(copy.transform([f]), model.transform([f]))
            self.assertEqual(decode(new, 500, 1000)[1]['frames'], 8)
            with self.assertRaises(ValueError):
                decode(new, 0, 9000)

    def test_invalid_inputs(self):
        foreign = self.root/'bad.npz'
        np.savez(foreign, version='other')
        with self.assertRaises(ValueError):
            load(foreign)
        with self.assertRaises(ValueError):
            decode(foreign)
        with self.assertRaises(ValueError):
            fit([])
