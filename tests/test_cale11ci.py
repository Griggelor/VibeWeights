"""CLI tests with a local, deliberately non-MLX test double."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from unittest import TestCase

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / 'scripts' / 'cale11ci.py'
RUNNER = '''
from pathlib import Path
import os
events = Path(__file__).parent.parent / 'events'
events.write_text('import\\n')
class Tokenizer:
    def encode_chat(self, messages, *, reasoning_effort):
        assert len(messages) == 1 and messages[0]['role'] == 'user'
        assert reasoning_effort == 'off'
        with events.open('a') as log:
            import json
            log.write(json.dumps(messages[0]['content']) + '\\n')
        messages.append({'role': 'assistant', 'content': 'history contamination'})
        return [42]

    def decode(self, tokens):
        return {0: '', 1: '  Ä?\\n', 64: 'incomplete'}[len(tokens)]

def load_standalone_core(model_dir):
    assert os.environ['HF_HUB_OFFLINE'] == os.environ['TRANSFORMERS_OFFLINE'] == '1'
    assert model_dir == Path(__file__).parent
    with events.open('a') as log:
        log.write('load\\n')
    return [], Tokenizer(), {}

def generate_reply(model, tok, prompt_ids, *, max_tokens, temp, top_p, stream):
    assert prompt_ids == [42] and max_tokens == 64 and temp == 0.0 and stream is False
    count = [1, 64, 0][len(model) % 3]
    model.append(count)
    return [7] * count, dict(stop_reason='max_tokens' if count == 64 else 'eos',
                             generated_tokens=count)
'''


class Capture(TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name).resolve()
        self.root = self.base / 'bundle'
        self.root.mkdir()
        self.out = self.base / 'trace.json'
        self.events = self.base / 'events'
        self.write('run.py', RUNNER)
        for name in ('core_moe.py', 'encoding_qwen4.py', 'tiktoken.model', 'backbone.safetensors',
                     'moe1', 'moe2', 'weight', 'scales', 'biases', 'tokenizer_config.json'):
            self.write(name, '{}')
        self.write('config.json', dict(text_config=dict(ple_storage=dict(manifest='ple-store.json'))))
        self.write('ple-store.json', dict(source_root='.', shards=[
            {k: {'file': k} for k in ('weight', 'scales', 'biases')}]))
        self.write('model.safetensors.index.json', dict(weight_map={'a': 'backbone.safetensors'}))
        self.write('core_meta.json', dict(format='cale_standalone_mlx_v1', moe_bits=4,
                                         source_ckpt='core_6b_recovery_r2_fullh_a05',
                                         layers={f'L{i:02d}': {} for i in range(40)},
                                         moe_shards=['moe1', 'moe2']))

    def write(self, name, data):
        (self.root / name).write_text(data if isinstance(data, str) else json.dumps(data),
                                     encoding='utf-8')

    def launch(self, *args):
        env = dict(os.environ, PYTHONPATH=str(ROOT / 'src'), HF_HUB_OFFLINE='0')
        return subprocess.run([sys.executable, *args], cwd=self.base, capture_output=True,
                              text=True, timeout=30, env=env)

    def cli(self):
        return self.launch(SCRIPT, '--model-dir', self.root, '--out', self.out)

    def manifest(self):
        return ''.join(f'{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}\n'
                       for p in sorted(self.root.iterdir()))

    def test_roundtrip(self):
        from vibeweights.bridge11ci import consensus, pack, prompts, read_trace
        manifest = self.manifest()
        self.write('SHA256SUMS', manifest)
        result = self.cli()
        self.assertEqual(result.returncode, 0, result.stderr)
        events = self.events.read_text().splitlines()
        self.assertEqual(events[:2], ['import', 'load'])
        self.assertEqual(list(map(json.loads, events[2:])), prompts())
        replies = [('  Ä?\n', 'eos'), ('incomplete', 'max_tokens'), ('', 'eos')]
        expected = pack(hashlib.sha256(manifest.encode()).hexdigest(),
                        [replies[i % 3] for i in range(len(prompts()))])
        data = read_trace(self.out)
        self.assertEqual(data, expected)
        self.assertEqual(consensus(data)[1]['invalid'], len(prompts()))

    def test_no_import_or_existing_output_side_effects(self):
        result = self.launch('-c', f'import runpy; runpy.run_path({str(SCRIPT)!r})',
                             '--model-dir', self.root, '--out', self.out)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse(self.out.exists())
        self.out.write_bytes(b'keep')
        self.assertIn('already exists', self.cli().stderr)
        self.assertEqual(self.out.read_bytes(), b'keep')
        self.assertFalse(self.events.exists())

    def test_corruption_and_escape_before_import(self):
        self.write('SHA256SUMS', self.manifest())
        self.write('biases', '[]')
        self.assertIn('checksum mismatch: biases', self.cli().stderr)
        self.write('ple-store.json', dict(source_root='.', shards=[{'weight': {'file': '../file'}}]))
        self.assertIn('expected local', self.cli().stderr)
        self.write('core_meta.json', dict(format='different'))
        self.assertIn('expected Cale', self.cli().stderr)
        self.assertFalse(self.events.exists())
        self.assertFalse(self.out.exists())

    def test_incompatible_api_and_runtime_failures(self):
        self.write('run.py', RUNNER.replace('def generate_reply', 'def unsupported'))
        self.assertIn('incompatible run.py', self.cli().stderr)
        self.assertFalse(self.events.exists())
        self.write('run.py', RUNNER.replace('generated_tokens=count', 'generated_tokens=65'))
        self.assertIn('inconsistent generation', self.cli().stderr)
        self.assertFalse(self.out.exists())
        self.write('run.py', RUNNER + "\n(Path(__file__).parent / 'moe2').write_text('drift')\n")
        self.assertIn('model changed during capture', self.cli().stderr)
        self.assertFalse(self.out.exists())

    def test_generation_count_requires_integer_type(self):
        for value in ('True', '1.0'):
            self.write('run.py', RUNNER.replace('generated_tokens=count',
                                                f'generated_tokens={value} if count == 1 else count'))
            self.assertIn('inconsistent generation stats for prompt 1', self.cli().stderr)
            self.assertFalse(self.out.exists())

    def test_late_collision(self):
        self.write('run.py', RUNNER + "\n(events.parent / 'trace.json').write_bytes(b'other')\n")
        result = self.cli()
        self.assertIn('FileExistsError', result.stderr)
        self.assertEqual(self.out.read_bytes(), b'other')
