"""Local still/clip input for isolated visual lessons. No automatic knowledge writes."""
import hashlib
import json
from pathlib import Path
import subprocess

import numpy as np
from .vision11af import Projector, pooled_rgb

SIDE = 96
GRID = 12
VIDEO = {'.mp4': 'mov', '.mov': 'mov', '.mkv': 'matroska', '.webm': 'matroska'}
IMAGES = {'.jpg', '.jpeg', '.png', '.webp'}
VERSION = 'rgb96-grid12-phases-v1'


def decode(path, start_ms=0, duration_ms=2000):
    """Read one still or sample a bounded interval at 8 Hz on a common RGB canvas."""
    path = Path(path).resolve(strict=True)
    suffix = path.suffix.lower()
    if not path.is_file() or suffix not in IMAGES | set(VIDEO):
        raise ValueError('unsupported local media')
    if not isinstance(start_ms, int) or start_ms < 0 or not isinstance(duration_ms, int) \
            or not 125 <= duration_ms <= 8000:
        raise ValueError('invalid clip window')
    with path.open('rb') as f:
        source = hashlib.file_digest(f, 'sha256').hexdigest()
    info = dict(sha256=source, version=VERSION, start_ms=start_ms)
    if suffix in IMAGES:
        from PIL import Image, ImageOps
        if start_ms:
            raise ValueError('cannot seek into an image')
        with Image.open(path, formats=['JPEG', 'PNG', 'WEBP']) as raw:
            if getattr(raw, 'n_frames', 1) != 1:
                raise ValueError('expected a single still')
            oriented = ImageOps.exif_transpose(raw).convert('RGBA')
            rgb = Image.new('RGB', oriented.size, 'black')
            rgb.paste(oriented, mask=oriented.getchannel('A'))
            padded = ImageOps.pad(rgb, (SIDE, SIDE), color='black')
            frames = np.asarray(padded)[None]
    else:
        vf = (f'fps=8,scale={SIDE}:{SIDE}:force_original_aspect_ratio=decrease,'
              f'pad={SIDE}:{SIDE}:(ow-iw)/2:(oh-ih)/2:black')
        args = ['ffmpeg', '-v', 'error', '-nostdin', '-protocol_whitelist', 'file,pipe',
                '-ss', f'{start_ms/1000:.3f}', '-f', VIDEO[suffix], '-i', str(path),
                '-map', '0:v:0', '-an', '-sn', '-dn', '-t', f'{duration_ms/1000:.3f}',
                '-vf', vf, '-frames:v', '64', '-threads', '1', '-pix_fmt', 'rgb24',
                '-f', 'rawvideo', 'pipe:1']
        data = subprocess.run(args, timeout=60, capture_output=True, check=True).stdout
        if not data:
            raise ValueError('empty video interval')
        frames = np.frombuffer(data, np.uint8).reshape(-1, SIDE, SIDE, 3)
        info.update(duration_ms=duration_ms, sample_hz=8)
    info.update(frames=len(frames))
    return frames.astype(np.float32)/255, info


def projector():
    return Projector(encoder=lambda frames: pooled_rgb(frames, GRID), phases=True, ridge=.1)


def fit(items):
    """Build continuous targets from explicit supervision, preserving source receipts."""
    model = projector()
    items = list(items)
    receipts = []

    def examples():
        for item in items:
            frames, info = decode(item['file'], item.get('start_ms', 0), item.get('duration_ms', 2000))
            receipts.append(dict(**info, target=item['target']))
            yield frames

    model.fit(examples(), [item['target'] for item in items])
    return model, receipts


def save(path, model, receipts):
    if model.weights is None:
        raise ValueError('untrained projector')
    # Never overwrite an earlier checkpoint implicitly.
    with Path(path).open('xb') as f:
        np.savez_compressed(f, version=VERSION, weights=model.weights,
                            receipts=json.dumps(receipts, allow_nan=False, sort_keys=True))


def load(path):
    model = projector()
    with np.load(path, allow_pickle=False) as stored:
        if str(stored['version']) != VERSION:
            raise ValueError('incompatible visual representation')
        w = stored['weights']
        if w.ndim != 2 or w.shape[0] != 1+GRID*GRID*3*3 or not w.shape[1] or not np.isfinite(w).all():
            raise ValueError('invalid projector')
        model.weights = w.copy()
        receipts = json.loads(str(stored['receipts']))
    return model, receipts
