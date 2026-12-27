"""Explicit offline capture from a trusted local Cale 5.9B MLX export."""
import argparse
import ast
import hashlib
import json
import os
from pathlib import Path
import runpy
import sys
import tempfile


def inventory(root):
    """Follow all three weight indexes of the flat R2_FullH_a05 export."""
    files = {}

    def add(name):
        if not isinstance(name, str) or Path(name).name != name or '\\' in name:
            raise ValueError(f'expected local Cale filename: {name!r}')
        path = root / name
        if not path.is_file() or path.is_symlink() or not path.stat().st_size:
            raise ValueError(f'missing, empty or linked Cale file: {name}')
        files[name] = path
        return path

    def read(name):
        return json.loads(add(name).read_text(encoding='utf-8'))

    for name in ('run.py', 'core_moe.py', 'encoding_qwen4.py', 'tiktoken.model',
                 'tokenizer_config.json'):
        add(name)
    for name in ('tokenization_qwen4.py', 'generation_config.json', 'requirements.txt'):
        if (root / name).exists():
            add(name)
    meta = read('core_meta.json')
    if (meta['format'] != 'cale_standalone_mlx_v1'
            or meta['source_ckpt'] != 'core_6b_recovery_r2_fullh_a05'
            or meta['moe_bits'] != 4
            or set(meta['layers']) != {f'L{i:02d}' for i in range(40)}):
        raise ValueError('expected Cale R2_FullH_a05 4-bit MLX export')
    cfg = read('config.json')
    ple = read(cfg['text_config']['ple_storage']['manifest'])
    if ple['source_root'] != '.' or not ple['shards']:
        raise ValueError('expected local PLE shards')
    for shard in ple['shards']:
        for tensor in ('weight', 'scales', 'biases'):
            add(shard[tensor]['file'])
    weights = read('model.safetensors.index.json')['weight_map']
    if not weights or not isinstance(meta['moe_shards'], list) or not meta['moe_shards']:
        raise ValueError('empty backbone or MoE index')
    for name in set(weights.values()) | set(meta['moe_shards']):
        add(name)
    return files


def preflight(root):
    files = inventory(root)
    tree = ast.parse(files['run.py'].read_bytes())
    functions = {f.name: f.args for f in tree.body if isinstance(f, ast.FunctionDef)}
    for fn, positional, keywords in (
        ('load_standalone_core', ['model_dir'], []),
        ('generate_reply', ['model', 'tok', 'prompt_ids'], ['max_tokens', 'temp', 'top_p', 'stream']),
    ):
        args = functions.get(fn)
        if (args is None or [a.arg for a in args.posonlyargs + args.args] != positional
                or [a.arg for a in args.kwonlyargs] != keywords):
            raise ValueError(f'incompatible run.py function: {fn}')

    stamp = snapshot(files)
    digest = hashlib.sha256()
    checksums = {}
    sums = root / 'SHA256SUMS'
    if sums.exists():
        for line in sums.read_text(encoding='utf-8').splitlines():
            checksum, name = line.split('  ', 1)
            if name in checksums:
                raise ValueError(f'duplicate checksum: {name}')
            checksums[name] = checksum
    for name, path in sorted(files.items()):
        h = hashlib.sha256()
        with path.open('rb') as stream:
            for chunk in iter(lambda: stream.read(4 * 1024 * 1024), b''):
                h.update(chunk)
        if sums.exists() and checksums.get(name) != h.hexdigest():
            raise ValueError(f'checksum mismatch: {name}')
        digest.update(f'{h.hexdigest()}  {name}\n'.encode('utf-8'))
    if snapshot(files) != stamp:
        raise ValueError('model changed during preflight')
    return digest.hexdigest(), stamp


def snapshot(files):
    state = {}
    for name, path in files.items():
        s = path.stat()
        state[name] = (s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns, s.st_ctime_ns)
    return state


def collect(root, questions):
    # CLI-only. The runner and its sibling modules execute with the user's privileges.
    os.environ.update(HF_HUB_OFFLINE='1', TRANSFORMERS_OFFLINE='1')
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(root))
    runner = runpy.run_path(str(root / 'run.py'))
    model, tok, _ = runner['load_standalone_core'](root)
    replies = []
    for i, question in enumerate(questions, 1):
        ids = tok.encode_chat([{'role': 'user', 'content': question}], reasoning_effort='off')
        tokens, stats = runner['generate_reply'](
            model, tok, ids, max_tokens=64, temp=0.0, top_p=0.95, stream=False)
        reason = stats['stop_reason']
        if (reason not in ('eos', 'max_tokens') or type(stats['generated_tokens']) is not int
                or stats['generated_tokens'] != len(tokens)
                or len(tokens) > 64 or (reason == 'max_tokens') != (len(tokens) == 64)):
            raise ValueError(f'inconsistent generation stats for prompt {i}')
        replies.append((tok.decode(tokens), reason))
        print(f'{i}/{len(questions)} {reason}', file=sys.stderr, flush=True)
    return replies


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--model-dir', required=True, type=Path, help='trusted local bundle, executes run.py')
    parser.add_argument('--out', required=True, type=Path, help='new UTF-8 JSON outside the model folder')
    args = parser.parse_args()
    root = args.model_dir.resolve(strict=True)
    out = args.out.absolute()
    if not root.is_dir() or not out.parent.is_dir() or out.resolve().is_relative_to(root):
        parser.error('expected model directory and existing output directory outside it')
    if out.exists() or out.is_symlink():
        parser.error('output already exists')

    fingerprint, stamp = preflight(root)
    from vibeweights.bridge11ci import pack, prompts

    print(f'Cale bundle SHA-256 {fingerprint}', file=sys.stderr, flush=True)
    # Ignore stale compiled modules inside the supplied directory.
    with tempfile.TemporaryDirectory() as cache:
        sys.pycache_prefix = cache
        replies = collect(root, prompts())
    if snapshot(inventory(root)) != stamp:
        raise ValueError('model changed during capture')
    payload = json.dumps(pack(fingerprint, replies), ensure_ascii=False, allow_nan=False, indent=2)
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        staged = Path(tmp) / 'capture.json'
        staged.write_text(payload + '\n', encoding='utf-8')
        os.link(staged, out)  # Atomic publication, fails even on a late destination collision.


if __name__ == '__main__':
    main()
